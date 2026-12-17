# Planner–Distributor–Executor Agents

Research workspace for **context-aware task distribution** in hierarchical LLM multi-agent systems.

Working title: *Adaptive Task Decomposition and Context-Aware Distribution in Hierarchical LLM-Based Multi-Agent Systems*

The main research object is the **Distributor**: it chooses **which Executor** runs a subtask **and what context** that Executor receives.

## What you have on this machine

- Windows
- Python 3.13
- NVIDIA RTX 4050 (6 GB). Useful later for small local models; first experiments can be API-only.

## Institute Linux workspace

Copied to:

```text
/fab3/rs/koushik.samui/Planner_Distributer_Executer_Agents
```

```bash
ssh koushik.samui@172.16.2.17
cd ~/Planner_Distributer_Executer_Agents
source .venv/bin/activate
python scripts/smoke_test.py
```

Or recreate the environment:

```bash
bash scripts/setup.sh
```

## Quick start (Windows PowerShell)

```powershell
cd C:\Users\samui\Planner_Distributer_Executer_Agents
python -m venv .venv
.\.venv\Scripts\Activate.ps1
python -m pip install --upgrade pip
pip install -r requirements.txt
copy .env.example .env
python scripts\smoke_test.py
pytest -q
```

Or run:

```powershell
.\scripts\setup.ps1
```

The first smoke test uses `LLM_PROVIDER=mock`, so it works **before** you have an API key.

## After the smoke test

1. Open `.env`.
2. Set `LLM_PROVIDER` to one of: `openai`, `openrouter`, `groq`, `anthropic`, `local`.
3. Paste only that provider’s key.
4. Keep secrets in `.env`. Never commit it.

Example:

```env
LLM_PROVIDER=openrouter
LLM_MODEL=openai/gpt-4o-mini
OPENROUTER_API_KEY=sk-or-...
```

## Project layout

```text
configs/          experiment defaults
src/pde_agents/   Planner, Distributor, Executors, allocation/context policies
scripts/          setup and smoke test
tests/            unit tests for Distributor decisions
literature/       papers, survey, RQs, hypotheses
experiments/      later protocol + results
data/             later datasets and run tables
to_human/         beginner briefs
```

## Architecture reminder

| Agent | Job |
|-------|-----|
| Planner | Split the goal into subtasks |
| Distributor | Choose executor + context package |
| Executors | Solve the assigned subtask |

## Research docs

- `literature/survey.md`
- `literature/problem_definition.md`
- `literature/candidate_RQs.md`
- `literature/hypotheses.md`
- `to_human/02_beginner_RQs_hypotheses_howto.md`
- `to_human/03_environment_setup.md`
