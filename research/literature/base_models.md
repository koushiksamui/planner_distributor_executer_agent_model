# Base Models for the First Experiment

**Date:** 2026-12-17, updated 2026-12-24  
**Status:** proposal; confirm with supervisor

| Setting | Base paper | Role |
|---------|------------|------|
| Single agent | ReAct (Yao et al., ICLR 2023) | Baseline |
| **Planner → Executor** | **PlanExec, as implemented in AppWorld (Trivedi et al., ACL 2024)** | **System to extend** |
| Planner → Executor, strong + weak model | PEVR (Rainone et al., 2026) | Supporting evidence |
| Planner → Executors, fresh context | D-CIPHER (Udeshi et al., 2025) | Architecture citation only |
| Planner → Distributor → Executors | this project | Proposed |

**Changed on 2026-12-24:** the base was D-CIPHER. It is now PlanExec, because PlanExec has public code and published scores on our own benchmark. D-CIPHER's tasks are cybersecurity. See section 0.

Another paper, ReWOO (Xu et al., 2023), is included as a public-benchmark Planner–Worker companion. ReWOO is the paper whose reported numbers can sit next to ReAct on the same kind of multi-hop QA.

Numbers in section 0 were checked against the arXiv HTML on 2026-12-24, the others on 2026-12-17. They are the authors' reported results, not our replications.

---

## 0. Base system: PlanExec, supported by PEVR

### PlanExec

- **Paper:** Trivedi et al. *AppWorld.* ACL 2024. arXiv:2407.18901. See Appendix E.3. The paper credits the idea to Yang et al. (2023) and Sun et al. (2024).
- **Loop:** the planner writes the whole plan once. Then an executor does each step with a ReAct-style loop.
- **Code:** released. In the installed `appworld_agents` package:
  - `code/legacy/recoma/plan_and_execute.py`: the loop
  - `prompts/plan_execute_code_agent/`: planner and executor prompts
  - `configs/legacy_plan_execute_code_agent/`: settings
- **Note:** this is "legacy" code from 2024. Its configs are for GPT-4o, GPT-4 Turbo, LLaMA3 and DeepSeek. Running it with a local vLLM model is untested.

Scores, Task Goal Completion % (Table 3):

| Model | ReAct, Test-N | PlanExec, Test-N | ReAct, Test-C | PlanExec, Test-C |
|---|---|---|---|---|
| GPT-4o | **48.8** | 44.6 | **30.2** | 19.7 |
| GPT-4 Turbo | 26.8 | **32.7** | **17.5** | 11.0 |
| LLaMA3 | **20.8** | 8.9 | **3.4** | 2.4 |
| DeepSeek | **7.1** | 1.8 | **2.9** | 0.7 |

PlanExec loses to ReAct in 7 of these 8 comparisons. Adding a planner alone does not help here, so the single agent must stay in every table.

**What PlanExec does not decide** (read from the code):

- **WHO:** every step goes to the same executor.
- **WHAT:** every step gets the same thing: the step text plus the last 500 characters of each earlier step's summary.
- **Hidden sharing:** all steps run in one Python session, so later steps can use earlier variables. Information moves without anyone choosing it. If we keep this, a Distributor that withholds context is not really withholding it.
- **No replanning:** the plan is never revised.

### PEVR

- **Paper:** Rainone et al. (Qualcomm). *When Cloud Agents Meet Device Agents.* 2026. arXiv:2605.30102.
- **Loop:** Plan → Execute → Verify → Replan. One strong supervisor (GPT-4o) and one weaker executor (Qwen3).
- **Code:** I found no released code.

AppWorld task success (Tables 2 and 3):

| System | Success |
|---|---|
| Qwen3-32B alone | 0.07 |
| GPT-4o supervisor + Qwen3-32B executor, best setting | 0.21 |
| GPT-4o supervisor + Qwen3-14B executor, best setting | 0.19 |
| GPT-4o alone | 0.25 |

- **Use for us:** planning helps when a strong planner guides a weaker executor. This supports a pool with two model sizes.
- **Limits:** one executor per run, so nobody chooses WHO. The authors did not repeat runs with several seeds. The best setting was picked after seeing the results.

---

## 1. Single-agent base: ReAct

- **Paper:** Yao, Zhao, Yu, Du, Shafran, Narasimhan, Cao. *ReAct: Synergizing Reasoning and Acting in Language Models.* ICLR 2023. arXiv:2210.03629.
- **Model:** one frozen LLM. The same agent thinks, acts, observes, and keeps the growing history.
- **Loop:** Thought → Action → Observation, repeated until the task ends.
- **Why it is the B0 baseline:** it is the standard single-agent control. There is no Planner, no Executor pool, and no Distributor. Every later hierarchy must beat this, or match it at lower cost.

### Reported results (checked)

Main prompting table, PaLM-540B, Table 1:

| Method | HotpotQA EM | FEVER Acc |
|--------|-------------|-----------|
| Standard | 28.7 | 57.1 |
| CoT | 29.4 | 56.3 |
| Act | 25.7 | 58.9 |
| **ReAct** | **27.4** | **60.9** |
| CoT-SC → ReAct | 34.2 | 64.6 |
| ReAct → CoT-SC | **35.1** | 62.0 |

Decision-making tables, PaLM-540B:

| Benchmark | Metric | Act | ReAct |
|-----------|--------|-----|-------|
| ALFWorld (Table 3, best of 6) | success % | 45 | **71** |
| ALFWorld (Table 3, ReAct avg) | success % | — | 57 |
| WebShop (Table 4) | score / success % | 62.3 / 30.1 | **66.6 / 40.0** |

Cross-model check, Table 5 (500 HotpotQA questions; 134 ALFWorld games):

| Model | HotpotQA EM | ALFWorld success % |
|-------|-------------|--------------------|
| PaLM-540B ReAct | 29.4 | 70.9 |
| GPT-3 text-davinci-002 ReAct | 30.8 | 78.4 |

### What the paper actually shows

- ReAct beats Act-only. Reasoning helps action.
- On HotpotQA, ReAct alone is slightly below CoT (27.4 vs 29.4 EM). The best number comes from combining ReAct with CoT-SC (35.1 EM).
- Failures are informative for us: 47% of sampled HotpotQA ReAct errors were reasoning errors, including loops; 23% were empty or useless search results.
- The agent sees the **full trajectory**. Context grows with every step. That is the cost and distraction problem a Distributor is meant to control.

### What we should copy, and what we should not

Copy:
- the single-agent loop as B0
- exact match / success rate as the quality metric
- a Wikipedia or tool interface if we stay on HotpotQA

Do not copy:
- PaLM-540B as a required model
- the claim that hierarchy is unnecessary
- a full 500-question first run; start with a small locked subset

---

## 2. Architecture citation: D-CIPHER

- **Paper:** Udeshi et al. *D-CIPHER: Dynamic Collaborative Intelligent Multi-Agent System with Planner and Heterogeneous Executors for Offensive Security.* 2025. arXiv:2502.10931.
- **Model:** Planner + heterogeneous Executors + optional Auto-prompter. Each agent is a ReAct-style tool user.
- **Loop:** Auto-prompter writes a task prompt. Planner explores, plans, and calls `Delegate`. Each `Delegate` starts a **new Executor with a fresh history**. The Executor works, then returns a **summary**. The Planner revises and delegates again.
- **Why it matters:** it shows the value of giving executors a fresh context. The Planner owns both planning and delegation. There is no separate Distributor. Executor context is mainly the delegated task plus a short truncated local history.

### Reported results (checked, paper v2)

Table III, % solved:

| System | NYU CTF (200) | Cybench (40) | HackTheBox (50) |
|--------|---------------|--------------|-----------------|
| NYU CTF baseline, Claude 3.5 Sonnet | 13.0 | 15.0 | 38.0 |
| EnIGMA, Claude 3.5 Sonnet | 13.5 | 20.0 | 26.0 |
| **D-CIPHER, Claude 3.5 Sonnet** | **19.0** | **22.5** | **44.0** |
| D-CIPHER without Auto-prompter, Claude 3.5 Sonnet | **22.0** | 20.0 | 44.0 |
| D-CIPHER without Planner, Claude 3.5 Sonnet | 14.0 | — | — |
| D-CIPHER, GPT-4o | 10.5 | 12.5 | 16.0 |
| D-CIPHER without Planner, GPT-4o | 9.0 | — | — |

Other checked facts:

- Removing the Planner drops NYU CTF solve rate by 1 to 5 points (19.0 → 14.0 on Claude 3.5 Sonnet; 10.5 → 9.0 on GPT-4o).
- Planner + Executors cost about 2× a single Executor, while each agent stays more focused.
- Pairing a strong Planner with a weak Executor hurts: Claude 3.5 Sonnet + Haiku solves 13.0%, versus 19.0% with Sonnet on both sides.
- A challenge counts as solved if the Planner submits the correct flag, or if the flag appears in any agent conversation.
- Run limits: $3 cost cap, temperature 1.0, Planner 30 rounds, Executor 100 rounds, Executor history truncated to the last 5 actions/observations.

### What the paper actually shows

- Splitting Planner and Executor helps on long, messy tasks.
- Fresh executor context is treated as a feature, because full history exhausted earlier single-agent CTF systems.
- Delegation is still a Planner action. The information given to the Executor is "task details", not a chosen context package.
- Heterogeneous here mostly means a new executor instance per task, not a pool of specialists with different capability tags.

### Domain constraint

The evaluation is CTF / offensive security. Keep D-CIPHER as the **architecture citation**. Do **not** make CTF the public experiment domain. Reimplement the Planner–Executor *pattern* on a general reasoning or coding set.

### What we should copy, and what we should not

Copy:
- Planner decomposes and revises
- Executor starts with a short delegated task
- Executor returns a summary, not its full transcript
- Planner keeps the long-horizon state

Do not copy:
- CTF tools, flags, Ghidra, or Auto-prompter as the first experiment
- the claim that "fresh task text only" is already a sufficient context policy
- comparing our mock pipeline to their 19.0% CTF number

---

## 3. Optional third paper: ReWOO

- **Paper:** Xu, Peng, Lei, Mukherjee, Liu, Xu. *ReWOO: Decoupling Reasoning from Observations for Efficient Augmented Language Models.* 2023. arXiv:2305.18323.
- **Model:** Planner writes a full blueprint, Workers execute tool calls, Solver writes the answer.
- **Why it helps:** ReWOO reports ReAct on the same GPT-3.5-turbo setup and public QA tasks. That gives a checked single-agent vs Planner–Worker comparison outside cybersecurity.

### Reported results (checked, Table 2, GPT-3.5-turbo)

HotpotQA, 1000 questions:

| Method | Acc | F1 | EM | Tokens | Cost / 1k queries |
|--------|-----|----|----|--------|-------------------|
| Direct | 37.8 | 36.2 | 28.0 | 55.5 | $0.11 |
| CoT | 41.6 | 30.8 | 22.4 | 481.9 | $0.96 |
| ReAct | 40.8 | 39.6 | **32.2** | 9795.1 | $19.59 |
| **ReWOO** | **42.4** | **40.1** | 30.4 | **1986.2** | **$3.97** |

TriviaQA:

| Method | Acc | Tokens |
|--------|-----|--------|
| ReAct | 59.4 | 4212.9 |
| ReWOO | **66.6** | **1340.9** |

GSM8K: ReAct Acc 62.0 / 1874 tokens; ReWOO Acc 62.4 / 1089 tokens.

Across six public benchmarks, the paper reports ReWOO using 64% fewer tokens than ReAct, with a 4.4 point average accuracy gain.

### Reading for our project

- A Planner–Worker split can match or beat single-agent ReAct.
- The large win is often **tokens**, not exact match. On HotpotQA, ReAct still has higher EM (32.2 vs 30.4) while using about 5× more tokens.
- ReWOO Workers still receive the Planner instruction, not a Distributor-chosen package of goal, dependencies, constraints, and memory.
- This is the right public companion to D-CIPHER: D-CIPHER gives the heterogeneous Executor pattern; ReWOO gives comparable numbers against ReAct.

---

## 4. Papers considered and not chosen as the first base

| Paper | Why not the first base |
|-------|------------------------|
| HuggingGPT (Shen et al., 2023) | Planner + model selection is real, but executors are Hugging Face models, and the headline score is a 130-request human study (GPT-3.5 planning pass 91.22%, overall success 63.08%). Hard to reproduce as our LLM Executor pool. |
| Plan-and-Act (Erdogan et al., ICML 2025) | Clean Planner–Executor split, but the 57.58% WebArena-Lite result depends on fine-tuned 70B models and synthetic plan data. Too heavy for the first base. |
| Self-Resource Allocation (Amayuelas et al., 2025, arXiv:2504.02051) | Compares an orchestrator with a planner on CuisineWorld, a cooking game. Its planner writes a plan and workers choose their own actions. Context per worker is not varied. No code link found. |
| ConPAct (Li et al., 2026, arXiv:2609.38891) | Planner–actor system about the two agents disagreeing on the current state. Code is public, but its tasks are mostly games, not AppWorld. |
| HALO (2025) | Hierarchical, but the middle layer instantiates roles rather than selecting from a fixed Executor pool. |

---

## 5. Mapping onto our systems

No project code exists yet. System names below match `research/plan.md`, Step 5.

| System | What the code must do |
|---|---|
| B0 ReAct | One agent, full history, all apps |
| P0 PlanExec | The published system, unchanged, as a reference |
| B1–B3 | Planner, then executors chosen by a fixed rule, with a fixed context policy |
| B5 | The planner also chooses executor and context, in one prompt |
| CoDist | A separate Distributor chooses executor and context |

Keep the planner model, executor pool, tools, step limit and tasks the same in B1–B5 and CoDist. Otherwise a gain can come from something other than distribution.
