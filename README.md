# Planner–Distributor–Executor Agents

Research workspace for **context-aware task distribution** in hierarchical LLM multi-agent systems.

Working title: *Adaptive Task Decomposition and Context-Aware Distribution in Hierarchical LLM-Based Multi-Agent Systems*

The main research object is the **Distributor**: it chooses **which Executor** runs a subtask **and what context** that Executor receives.

| Agent | Job |
|-------|-----|
| Planner | Split the goal into subtasks |
| Distributor | Choose an executor and a context package |
| Executors | Solve the assigned subtask and return a result |

## Architecture

A user goal enters the Planner. The Planner asks the LLM to decompose that goal into subtasks. For each subtask, the Distributor makes one joint decision: **who** runs it and **what** context that executor sees. The chosen Executor calls the same LLM with only that context package, then its result is stored for later subtasks.

```mermaid
flowchart TD
    goal["User goal"] --> planner["Planner"]
    llm["LLM<br/>mock, API, or local server"] --> planner
    llm --> executor["Selected Executor"]
    planner -->|"subtasks<br/>id, capabilities, dependencies"| distributor["Distributor"]
    profiles["Executor profiles<br/>e.g., coding, reasoning, writing"] --> distributor
    prior["Earlier results"] --> distributor
    distributor -->|"WHO: allocation policy<br/>WHAT: context package"| executor
    executor -->|"output"| prior
    executor --> results["Collected results"]
```

The Distributor decision is `executor + context package`.

| Choice | What it sets | Options in `code/configs/default.yaml` |
|--------|----------------|----------------------------------------|
| WHO | Which executor receives the subtask | `random`, `round_robin`, `capability_unaware`, `capability_aware`, `hungarian` |
| WHAT | Which slices go into the context package | `full_dump`, `task_only`, `summary`, `proposed_package` |

The starter configuration uses `capability_aware` and `task_only`. The three executor profiles are:

| Executor | Role | Capabilities |
|----------|------|----------------|
| `exec_code` | coding | python, debugging, tests |
| `exec_reason` | reasoning | math, logic, planning |
| `exec_write` | writing | summarize, explain, report |

A context package can carry a goal slice, the subtask text, outputs from dependency subtasks, constraints, and short memory slices. Each finished subtask is appended to the history so the next Distributor decision can see it.

The first run uses a mock LLM, so the pipeline and tests work before any API key is added.

## Specifications

| Requirement | Detail |
|-------------|--------|
| Operating system | Linux, macOS, or Windows |
| Git | Any current Git client |
| Miniconda | [Miniconda](https://www.anaconda.com/docs/getting-started/miniconda/install) with `conda` available in the terminal |
| Python | 3.12, installed by the `pde-agents` environment in `code/environment.yml` |
| Disk and network | Enough space for the Conda environment, plus a network connection the first time packages are installed |
| Local LLM | Hugging Face model via `LLM_PROVIDER=huggingface` (default). Install `code/requirements-hf.txt` |
| GPU | Recommended for local Hugging Face inference. Shared GPUs on this host often have ~6–8 GB free; use 4-bit loading |
| API key | Optional. Use only for comparison against OpenAI / Anthropic / etc. |

Supported providers, set in `code/.env`:

- `huggingface` — local Hugging Face model (default for experiments)
- `mock` — no GPU, scripted smoke path
- `openai` / `openrouter` / `groq` / `anthropic` — optional API comparison
- `local` — any OpenAI-compatible server (Ollama, LM Studio, vLLM)

First baseline (S0 ReAct):

```bash
conda activate pde-agents
pip install -r code/requirements-hf.txt
# Prefer an A100 on the shared host (GPUs 3–6). Then HF_DEVICE=cuda:0 is that GPU.
CUDA_VISIBLE_DEVICES=5 HF_HUB_OFFLINE=1 python code/scripts/run_react_baseline.py
```

Mock wiring without a GPU:

```bash
LLM_PROVIDER=mock python code/scripts/smoke_test.py
cd code && LLM_PROVIDER=mock pytest -q
```


## Download

Install [Git](https://git-scm.com/downloads) and [Miniconda](https://www.anaconda.com/docs/getting-started/miniconda/install). Open a new terminal so `conda` is on your `PATH`, then clone the repository:

```bash
git clone https://github.com/koushiksamui/planner_distributor_executer_agent_model.git
cd planner_distributor_executer_agent_model
```

## Set up the environment

Linux or macOS:

```bash
bash code/scripts/setup.sh
```

Windows PowerShell:

```powershell
.\code\scripts\setup.ps1
```

The script creates a Miniconda environment named `pde-agents`, installs `code/requirements.txt`, copies `code/.env.example` to `code/.env` when that file is missing, and runs the smoke test plus `pytest`.

You can do the same steps yourself:

```bash
conda env create -f code/environment.yml
conda activate pde-agents
cp code/.env.example code/.env
python code/scripts/smoke_test.py
cd code
pytest -q
```

On Windows PowerShell, copy the env file with `copy code\.env.example code\.env`.

Later sessions only need:

```bash
conda activate pde-agents
python code/scripts/smoke_test.py
```

A successful smoke test prints `OK: environment works in mock mode`. `pytest -q` should report the Distributor unit tests as passed.

## Configure a model

Edit `code/.env`. Keep that file private. It is listed in `.gitignore`.

Mock mode, the default:

```env
LLM_PROVIDER=mock
LLM_MODEL=gpt-4o-mini
```

An API provider, for example OpenRouter:

```env
LLM_PROVIDER=openrouter
LLM_MODEL=openai/gpt-4o-mini
OPENROUTER_API_KEY=sk-or-...
```

Use the matching variable for the other providers: `OPENAI_API_KEY`, `GROQ_API_KEY`, or `ANTHROPIC_API_KEY`.

A local OpenAI-compatible server:

```env
LLM_PROVIDER=local
LLM_BASE_URL=http://127.0.0.1:11434/v1
LLM_MODEL=llama3.2
LOCAL_API_KEY=ollama
```

Default experiment settings live in `code/configs/default.yaml`. The starter Distributor uses `capability_aware` executor selection and the `task_only` context policy.

## Project layout

```text
research/                 notes, literature, and experiment records
  literature/             papers, survey, research questions, hypotheses
  experiments/            protocols and results
  data/                   datasets and run tables
  to_human/               beginner briefs
  paper/                  manuscript drafts
  findings.md
  research-log.md
  research-state.yaml

code/                     runnable Planner–Distributor–Executor project
  configs/                experiment defaults
  src/pde_agents/         Planner, Distributor, Executors, allocation and context policies
  scripts/                setup and smoke test
  tests/                  unit tests for Distributor decisions
  requirements.txt        Python packages
  environment.yml         Miniconda environment (name: pde-agents, Python 3.12)
  pyproject.toml          pytest paths
```

## Research docs

- `research/literature/survey.md`
- `research/literature/problem_definition.md`
- `research/literature/candidate_RQs.md`
- `research/literature/hypotheses.md`
- `research/literature/notes/base_models.md`
- `research/literature/notes/benchmark_choice.md`
- `research/experiments/base_model_proposal.md`
- `research/experiments/s0_react_baseline.md`
- `research/to_human/02_beginner_RQs_hypotheses_howto.md`
- `research/to_human/03_environment_setup.md`
