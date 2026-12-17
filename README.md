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
conda activate pde-agents
python code/scripts/smoke_test.py
```

Or recreate the Miniconda environment:

```bash
bash code/scripts/setup.sh
```

## Quick start (Windows PowerShell)

```powershell
cd C:\Users\samui\Planner_Distributer_Executer_Agents
conda env create -f code\environment.yml
conda activate pde-agents
copy code\.env.example code\.env
python code\scripts\smoke_test.py
cd code
pytest -q
```

Or run:

```powershell
.\code\scripts\setup.ps1
```

The first smoke test uses `LLM_PROVIDER=mock`, so it works **before** you have an API key.

## After the smoke test

1. Open `code/.env`.
2. Set `LLM_PROVIDER` to one of: `openai`, `openrouter`, `groq`, `anthropic`, `local`.
3. Paste only that provider’s key.
4. Keep secrets in `code/.env`. Never commit it.

Example:

```env
LLM_PROVIDER=openrouter
LLM_MODEL=openai/gpt-4o-mini
OPENROUTER_API_KEY=sk-or-...
```

## Project layout

```text
research/                 notes, literature, and experiment records
  literature/             papers, survey, RQs, hypotheses
  experiments/            later protocol + results
  data/                   later datasets and run tables
  to_human/               beginner briefs
  paper/                  manuscript drafts
  findings.md
  research-log.md
  research-state.yaml

code/                     runnable Planner–Distributor–Executor project
  configs/                experiment defaults
  src/pde_agents/         Planner, Distributor, Executors, allocation/context policies
  scripts/                setup and smoke test
  tests/                  unit tests for Distributor decisions
  requirements.txt
  environment.yml         Miniconda environment (name: pde-agents, Python 3.12)
  pyproject.toml
```

## Architecture reminder

| Agent | Job |
|-------|-----|
| Planner | Split the goal into subtasks |
| Distributor | Choose executor + context package |
| Executors | Solve the assigned subtask |

## Research docs

- `research/literature/survey.md`
- `research/literature/problem_definition.md`
- `research/literature/candidate_RQs.md`
- `research/literature/hypotheses.md`
- `research/to_human/02_beginner_RQs_hypotheses_howto.md`
- `research/to_human/03_environment_setup.md`
