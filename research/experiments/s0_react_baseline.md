# S0 ReAct Baseline Environment

**Date:** 2026-12-18  
**Status:** implemented (wiring + local HF verified)

## What was built

| Piece | Path |
|-------|------|
| ReAct agent | `code/src/pde_agents/baselines/react.py` |
| Mini tool env (first wiring) | `code/src/pde_agents/envs/mini_tools.py` |
| AppWorld adapter (optional) | `code/src/pde_agents/envs/appworld_env.py` |
| Hugging Face local LLM | `code/src/pde_agents/llm.py` (`LLM_PROVIDER=huggingface`) |
| Run script | `code/scripts/run_react_baseline.py` |
| Config | `code/configs/react_baseline.yaml` |

## Local model

- Default: `mistralai/Mistral-7B-Instruct-v0.3` with 4-bit loading
- Already cached on this host under `~/.cache/huggingface/hub`
- Shared GPUs: isolate an A100, then use `cuda:0`

```bash
conda activate pde-agents
CUDA_VISIBLE_DEVICES=5 HF_HUB_OFFLINE=1 \
  python code/scripts/run_react_baseline.py --limit 3 --env mini_tools
```

Verified on 2026-12-18: `mini_calc_1` succeeded with Mistral-7B 4-bit (3 steps, answer `323`).

## Removed / trimmed

- Dropped unused literature packages from `code/requirements.txt` (`arxiv`, `semanticscholar`, `jupyter`, `ipykernel`, plotting libs)
- Hugging Face stack lives in `code/requirements-hf.txt`
- Kept Planner/Distributor/Executor modules for S1/S2 later

## Next

1. Install AppWorld when Pydantic-compatible build is locked
2. Run S0 on AppWorld `dev`
3. Implement S1 Planner–Executor on the same tasks
