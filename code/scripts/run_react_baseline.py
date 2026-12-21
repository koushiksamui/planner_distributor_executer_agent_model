#!/usr/bin/env python3
"""Run the S0 ReAct baseline (first experiment baseline).

Examples:
  # Mock wiring (no GPU / no HF download)
  LLM_PROVIDER=mock python code/scripts/run_react_baseline.py

  # Local Hugging Face model on mini_tools
  python code/scripts/run_react_baseline.py --config code/configs/react_baseline.yaml

  # Smoke with the tiny cached Qwen model
  LLM_MODEL=Qwen/Qwen2.5-0.5B-Instruct HF_LOAD_IN_4BIT=false HF_DEVICE=cuda:0 \\
    python code/scripts/run_react_baseline.py --limit 1
"""

from __future__ import annotations

import argparse
import json
import os
import sys
from datetime import datetime, timezone
from pathlib import Path

ROOT = Path(__file__).resolve().parents[1]
SRC = ROOT / "src"
if str(SRC) not in sys.path:
    sys.path.insert(0, str(SRC))


def _apply_config_to_env(cfg: dict) -> None:
    llm = cfg.get("llm") or {}
    hf = llm.get("huggingface") or {}
    mapping = {
        "LLM_PROVIDER": llm.get("provider"),
        "LLM_MODEL": llm.get("model"),
        "TEMPERATURE": llm.get("temperature"),
        "HF_DEVICE": hf.get("device"),
        "HF_DTYPE": hf.get("dtype"),
        "HF_LOAD_IN_4BIT": hf.get("load_in_4bit"),
        "HF_MAX_NEW_TOKENS": hf.get("max_new_tokens"),
    }
    for key, value in mapping.items():
        if value is None:
            continue
        # Do not override explicit shell exports.
        if key not in os.environ:
            os.environ[key] = str(value).lower() if isinstance(value, bool) else str(value)


def main() -> int:
    parser = argparse.ArgumentParser(description="Run S0 ReAct baseline")
    parser.add_argument(
        "--config",
        type=Path,
        default=ROOT / "configs" / "react_baseline.yaml",
        help="YAML config path",
    )
    parser.add_argument("--limit", type=int, default=None, help="Max tasks to run")
    parser.add_argument(
        "--env",
        choices=["mini_tools", "appworld"],
        default=None,
        help="Override environment name",
    )
    parser.add_argument(
        "--output-dir",
        type=Path,
        default=None,
        help="Directory for JSONL results",
    )
    args = parser.parse_args()

    from pde_agents.baselines.react import ReActAgent
    from pde_agents.config import load_settings, load_yaml_config
    from pde_agents.envs.mini_tools import DEFAULT_MINI_TASKS, MiniToolEnvironment
    from pde_agents.llm import LLMClient

    cfg = load_yaml_config(args.config)
    _apply_config_to_env(cfg)
    settings = load_settings()

    env_name = args.env or (cfg.get("environment") or {}).get("name") or "mini_tools"
    max_steps = int((cfg.get("environment") or {}).get("max_steps") or 8)
    limit = args.limit
    if limit is None:
        limit = int((cfg.get("run") or {}).get("limit") or len(DEFAULT_MINI_TASKS))

    out_dir = args.output_dir
    if out_dir is None:
        raw = (cfg.get("run") or {}).get("output_dir") or "../research/data/runs/react_s0"
        out_dir = (ROOT / raw).resolve()
    out_dir.mkdir(parents=True, exist_ok=True)

    print("S0 ReAct baseline")
    print("  provider:", settings.llm_provider)
    print("  model:", settings.llm_model)
    print("  env:", env_name)
    print("  device:", settings.hf_device)
    print("  4bit:", settings.hf_load_in_4bit)

    llm = LLMClient(settings)
    agent = ReActAgent(llm, max_steps=max_steps)

    if env_name == "mini_tools":
        env = MiniToolEnvironment()
        tasks = DEFAULT_MINI_TASKS[:limit]
    elif env_name == "appworld":
        from pde_agents.envs.appworld_env import AppWorldEnvironment

        env = AppWorldEnvironment()
        split = (cfg.get("environment") or {}).get("appworld_split") or "dev"
        try:
            from appworld import load_task_ids  # type: ignore

            task_ids = list(load_task_ids(split))[:limit]
        except Exception as exc:  # noqa: BLE001
            print("FAIL: could not load AppWorld task ids:", exc)
            return 1
        tasks = [{"id": tid, "task_id": tid, "max_steps": max_steps} for tid in task_ids]
    else:
        print(f"FAIL: unknown env {env_name}")
        return 1

    stamp = datetime.now(timezone.utc).strftime("%Y%m%dT%H%M%SZ")
    out_path = out_dir / f"react_s0_{env_name}_{stamp}.jsonl"
    successes = 0

    with out_path.open("w", encoding="utf-8") as fh:
        for task in tasks:
            result = agent.run(env, task)
            successes += int(result.success)
            record = result.to_dict()
            record["provider"] = settings.llm_provider
            record["model"] = settings.llm_model
            fh.write(json.dumps(record) + "\n")
            print(
                f"  {result.task_id}: success={result.success} "
                f"steps={result.steps} tokens_in={result.tokens_in} "
                f"answer={result.answer!r}"
            )

    n = len(tasks)
    print(f"Done: {successes}/{n} success. Wrote {out_path}")
    return 0


if __name__ == "__main__":
    raise SystemExit(main())
