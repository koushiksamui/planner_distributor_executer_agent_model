"""Minimal LLM client with a mock provider for first-day setup.

Real API calls start only after LLM_PROVIDER is changed from mock and a key is set.
"""

from __future__ import annotations

from dataclasses import dataclass

from pde_agents.config import Settings, load_settings


@dataclass
class LLMResponse:
    text: str
    provider: str
    model: str
    tokens_in: int = 0
    tokens_out: int = 0


class LLMClient:
    def __init__(self, settings: Settings | None = None):
        self.settings = settings or load_settings()

    def complete(self, prompt: str, system: str = "You are a helpful agent.") -> LLMResponse:
        provider = self.settings.llm_provider.lower()
        if provider == "mock":
            return self._mock(prompt)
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
