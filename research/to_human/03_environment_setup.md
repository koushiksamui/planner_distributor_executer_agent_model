# Environment setup (beginner)

You asked to set up the initial environment. This is the checklist.

## What “environment” means here

1. A private Miniconda environment for this project (`pde-agents`) so packages do not collide with other work.
2. Libraries for LLM calls, tables, plots, and the Hungarian assignment oracle.
3. A local Hugging Face model (`code/requirements-hf.txt`), so no paid API is needed.
4. A starter Planner → Distributor → Executor skeleton.

A GPU is needed for the default local model. API models are an optional alternative.

## Institute Linux copy

The project was transferred to:

```text
/fab3/rs/koushik.samui/Planner_Distributer_Executer_Agents
```

On that machine:

```bash
cd ~/Planner_Distributer_Executer_Agents
conda activate pde-agents
(cd code && pytest -q)
```

## Commands

```powershell
cd C:\Users\samui\Planner_Distributer_Executer_Agents
.\code\scripts\setup.ps1
```

If PowerShell blocks activation:

```powershell
Set-ExecutionPolicy -Scope CurrentUser RemoteSigned
```

Then activate:

```powershell
conda activate pde-agents
cd code
pytest -q
```

## What success looks like

- `pytest -q` passes
- `code/.env` exists and is gitignored

## What you still need to choose

- Which LLM provider/key you will use
- First evaluation domain (coding is the easiest to score)

The default is `LLM_PROVIDER=huggingface`, which needs no key.

## Do not do yet

- Do not install a huge training stack (PyTorch full training) unless you later choose local model fine-tuning.
- Do not commit `code/.env`.
- Do not start large experiments before RQ approval and a locked metric.
