"""LLM client: mock, Hugging Face local, and optional API providers."""

from __future__ import annotations

from dataclasses import dataclass
from typing import Any

from pde_agents.config import Settings, load_settings


@dataclass
class LLMResponse:
    text: str
    provider: str
    model: str
    tokens_in: int = 0
    tokens_out: int = 0


class LLMClient:
    """Shared completion client used by baselines and the PDE stack."""

    _hf_bundle: dict[str, Any] | None = None

    def __init__(self, settings: Settings | None = None):
        self.settings = settings or load_settings()

    def complete(self, prompt: str, system: str = "You are a helpful agent.") -> LLMResponse:
        provider = self.settings.llm_provider.lower()
        if provider == "mock":
            return self._mock(prompt)
        if provider in {"huggingface", "hf"}:
            return self._huggingface(prompt, system)
        if provider in {"openai", "openrouter", "groq", "local"}:
            return self._openai_compatible(prompt, system, provider)
        if provider == "anthropic":
            return self._anthropic(prompt, system)
        raise ValueError(f"Unknown LLM_PROVIDER: {provider}")

    def _mock(self, prompt: str) -> LLMResponse:
        text = f"[mock] received {len(prompt)} chars. This is a setup stub, not a real model."
        return LLMResponse(
            text=text,
            provider="mock",
            model="mock",
            tokens_in=max(1, len(prompt) // 4),
            tokens_out=max(1, len(text) // 4),
        )

    def _huggingface(self, prompt: str, system: str) -> LLMResponse:
        import torch

        tokenizer, model = self._load_hf()
        messages = [
            {"role": "system", "content": system},
            {"role": "user", "content": prompt},
        ]
        if hasattr(tokenizer, "apply_chat_template"):
            text = tokenizer.apply_chat_template(
                messages,
                tokenize=False,
                add_generation_prompt=True,
            )
        else:
            text = f"{system}\n\nUser: {prompt}\nAssistant:"

        inputs = tokenizer(text, return_tensors="pt")
        inputs = {k: v.to(model.device) for k, v in inputs.items()}
        prompt_tokens = int(inputs["input_ids"].shape[-1])

        do_sample = self.settings.temperature > 0
        gen_kwargs: dict[str, Any] = {
            "max_new_tokens": self.settings.hf_max_new_tokens,
            "do_sample": do_sample,
            "pad_token_id": tokenizer.eos_token_id,
        }
        if do_sample:
            gen_kwargs["temperature"] = max(self.settings.temperature, 1e-5)

        with torch.inference_mode():
            output_ids = model.generate(**inputs, **gen_kwargs)

        new_tokens = output_ids[0, prompt_tokens:]
        completion = tokenizer.decode(new_tokens, skip_special_tokens=True).strip()
        return LLMResponse(
            text=completion,
            provider="huggingface",
            model=self.settings.llm_model,
            tokens_in=prompt_tokens,
            tokens_out=int(new_tokens.shape[-1]),
        )

    def _load_hf(self) -> tuple[Any, Any]:
        key = (
            self.settings.llm_model,
            self.settings.hf_device,
            self.settings.hf_dtype,
            self.settings.hf_load_in_4bit,
            self.settings.hf_load_in_8bit,
            self.settings.hf_cache_dir,
        )
        cached = LLMClient._hf_bundle
        if cached is not None and cached.get("key") == key:
            return cached["tokenizer"], cached["model"]

        import torch
        from transformers import AutoModelForCausalLM, AutoTokenizer, BitsAndBytesConfig

        cache_dir = self.settings.hf_cache_dir or None
        tokenizer = AutoTokenizer.from_pretrained(
            self.settings.llm_model,
            cache_dir=cache_dir,
            trust_remote_code=self.settings.hf_trust_remote_code,
        )
        if tokenizer.pad_token is None:
            tokenizer.pad_token = tokenizer.eos_token

        # Shared institute GPUs mix V100 (Volta / sm_70) and A100 (Ampere / sm_80).
        # Prefer CUDA_VISIBLE_DEVICES=<a100_id> so the visible device is cuda:0.
        # Force a portable attention path so generation does not crash on Volta.
        torch.backends.cuda.enable_flash_sdp(False)
        torch.backends.cuda.enable_mem_efficient_sdp(False)
        torch.backends.cuda.enable_math_sdp(True)

        device = self.settings.hf_device
        if device.startswith("cuda"):
            torch.cuda.set_device(device)

        model_kwargs: dict[str, Any] = {
            "cache_dir": cache_dir,
            "trust_remote_code": self.settings.hf_trust_remote_code,
            "attn_implementation": "eager",
            # transformers 5 can try to download hub kernels; keep offline-local.
            "use_kernels": False,
        }

        dtype_map = {
            "float16": torch.float16,
            "bfloat16": torch.bfloat16,
            "float32": torch.float32,
            "auto": "auto",
        }
        dtype = dtype_map.get(self.settings.hf_dtype, torch.float16)

        if self.settings.hf_load_in_4bit or self.settings.hf_load_in_8bit:
            # float16 compute avoids bf16 kernels that fail on V100 (sm_70).
            model_kwargs["quantization_config"] = BitsAndBytesConfig(
                load_in_4bit=self.settings.hf_load_in_4bit,
                load_in_8bit=self.settings.hf_load_in_8bit and not self.settings.hf_load_in_4bit,
                bnb_4bit_compute_dtype=torch.float16,
                bnb_4bit_quant_type="nf4",
                bnb_4bit_use_double_quant=True,
            )
            model_kwargs["device_map"] = {"": device}
        else:
            # transformers>=4.56 prefers `dtype`.
            model_kwargs["dtype"] = dtype

        model = AutoModelForCausalLM.from_pretrained(self.settings.llm_model, **model_kwargs)
        if "device_map" not in model_kwargs:
            model.to(device)
        model.eval()

        LLMClient._hf_bundle = {"key": key, "tokenizer": tokenizer, "model": model}
        return tokenizer, model

    def _openai_compatible(self, prompt: str, system: str, provider: str) -> LLMResponse:
        from openai import OpenAI

        api_key, base_url = self._openai_compat_auth(provider)
        client = OpenAI(api_key=api_key, base_url=base_url)
        resp = client.chat.completions.create(
            model=self.settings.llm_model,
            temperature=self.settings.temperature,
            max_tokens=self.settings.max_tokens,
            messages=[
                {"role": "system", "content": system},
                {"role": "user", "content": prompt},
            ],
        )
        usage = resp.usage
        return LLMResponse(
            text=resp.choices[0].message.content or "",
            provider=provider,
            model=self.settings.llm_model,
            tokens_in=getattr(usage, "prompt_tokens", 0) or 0,
            tokens_out=getattr(usage, "completion_tokens", 0) or 0,
        )

    def _openai_compat_auth(self, provider: str) -> tuple[str, str | None]:
        s = self.settings
        if provider == "openai":
            if not s.openai_api_key:
                raise RuntimeError("OPENAI_API_KEY is missing in .env")
            return s.openai_api_key, s.llm_base_url
        if provider == "openrouter":
            if not s.openrouter_api_key:
                raise RuntimeError("OPENROUTER_API_KEY is missing in .env")
            return s.openrouter_api_key, s.llm_base_url or "https://openrouter.ai/api/v1"
        if provider == "groq":
            if not s.groq_api_key:
                raise RuntimeError("GROQ_API_KEY is missing in .env")
            return s.groq_api_key, s.llm_base_url or "https://api.groq.com/openai/v1"
        if provider == "local":
            return s.local_api_key or "ollama", s.llm_base_url or "http://127.0.0.1:11434/v1"
        raise ValueError(provider)

    def _anthropic(self, prompt: str, system: str) -> LLMResponse:
        import anthropic

        if not self.settings.anthropic_api_key:
            raise RuntimeError("ANTHROPIC_API_KEY is missing in .env")
        client = anthropic.Anthropic(api_key=self.settings.anthropic_api_key)
        resp = client.messages.create(
            model=self.settings.llm_model,
            max_tokens=self.settings.max_tokens,
            temperature=self.settings.temperature,
            system=system,
            messages=[{"role": "user", "content": prompt}],
        )
        text = "".join(block.text for block in resp.content if getattr(block, "text", None))
        return LLMResponse(
            text=text,
            provider="anthropic",
            model=self.settings.llm_model,
            tokens_in=getattr(resp.usage, "input_tokens", 0) or 0,
            tokens_out=getattr(resp.usage, "output_tokens", 0) or 0,
        )
