# Environment setup (beginner)

You asked to set up the initial environment. This is the checklist.

## What “environment” means here

1. A private Python install for this project (`.venv`) so packages do not collide with other work.
2. Libraries for LLM calls, tables, plots, and the Hungarian assignment oracle.
3. A mock LLM so you can run the pipeline before paying for API calls.
4. A starter Planner → Distributor → Executor skeleton.

Your GPU is optional at this stage. API models or a later local model are both fine.

## Institute Linux copy

The project was transferred to:

```text
/fab3/rs/koushik.samui/Planner_Distributer_Executer_Agents
```

On that machine:

```bash
cd ~/Planner_Distributer_Executer_Agents
source .venv/bin/activate
python scripts/smoke_test.py
```

## Commands

```powershell
cd C:\Users\samui\Planner_Distributer_Executer_Agents
.\scripts\setup.ps1
```

If PowerShell blocks activation:

```powershell
Set-ExecutionPolicy -Scope CurrentUser RemoteSigned
```

Then activate:

```powershell
.\.venv\Scripts\Activate.ps1
python scripts\smoke_test.py
```

## What success looks like

- Smoke test prints `OK: environment works in mock mode`
- `pytest -q` passes
- `.env` exists and is gitignored

## What you still need to choose

- Which LLM provider/key you will use
- First evaluation domain (coding is the easiest to score)

Until you add a key, leave `LLM_PROVIDER=mock`.

## Do not do yet

- Do not install a huge training stack (PyTorch full training) unless you later choose local model fine-tuning.
- Do not commit `.env`.
- Do not start large experiments before RQ approval and a locked metric.
