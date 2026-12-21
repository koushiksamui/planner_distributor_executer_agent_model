# Research Plan: from approved RQs to the proposed architecture

**Date:** 2026-12-21
**Status:** revised RQ wording approved 2026-12-21 (Gate 1 passed). No experiment in this plan has been run yet. This is a detailed draft; `TODO.md` is the plan I follow.

Order of work: fix RQs → cite papers → fix benchmark → run cited baselines → test whether the problem exists → build our Distributor → compare → write.
Each step has a **gate**. Do not start the next step until the gate passes.

---

## Step 1. RQ check

All four questions are worth keeping. All four need sharper wording, because of one paper missing from the earlier survey.

**AOrchestra** (Ruan et al., ICML 2026, arXiv:2602.03786) defines every sub-agent as (Instruction, Context, Tools, Model). Its orchestrator chooses the context *and* the model for each subtask. It also compares no context, full context and curated context. So this claim is no longer safe:

> "Nobody jointly chooses WHO runs a subtask and WHAT context it receives."

What its context experiment leaves open:

- It is small: 50 GAIA tasks, 96% curated vs 86% none vs 84% full. That is about 48 vs 43 tasks solved. An approximate unpaired Fisher test gives p = 0.16, so the gap could be chance.
- The context is free text written by the orchestrator. There is no item-level record of what was included or left out.
- The same LLM plans, routes and writes context, so the effect of distribution alone is not separated from planning.
- The context test keeps the sub-agent model fixed. I found no test of whether the best context *depends on* the executor.

That last point is our strongest opening.

| RQ | Verdict | Revised wording |
|----|---------|-----------------|
| RQ1 | Approve, edited. Supporting contribution, not the headline | How can a Distributor represent and score the decision (executor, typed context package) so that it can be logged, replayed and varied while the plan stays fixed? |
| RQ2 | Approve, edited. Main claim | With plan, models and tools fixed, does choosing executor and context **jointly** improve success or token cost over (a) routing with fixed context, (b) choosing the two **independently**, and (c) AOrchestra-style LLM-written context? |
| RQ3 | Approve, edited. Best novelty | Which context item types and routing signals change success, and **does the best context depend on which executor receives it?** |
| RQ4 | Approve, run last | When a subtask fails, does diagnosing the cause (missing context, wrong executor, bad plan) and changing only that beat retrying, re-routing, or changing everything? |

**Gate 1: passed 2026-12-21.** The author approved the wording.

---

## Step 2. Papers to cite, and what each is for

"Checked" means read or confirmed on arXiv on 2026-12-21. Other papers in `closest_priors.md` keep their earlier notes and were not re-read.

| Use | Paper | Role |
|-----|-------|------|
| Run | ReAct, Yao et al. 2023, 2210.03629 | S0 single-agent baseline |
| Run | AppWorld, Trivedi et al. 2024, 2407.18901 (checked) | Benchmark; also reports ReAct and PlanExec |
| Run (pattern) | D-CIPHER, Udeshi et al. 2025, 2502.10931 | S1: planner delegates task text to a fresh executor |
| Run (port) | **AOrchestra**, Ruan et al. 2026, 2602.03786 (checked) | Strongest direct competitor |
| Compare as ablation | Semantic Context Handoff, Zheng et al. 2026, 2611.24357 (abstract) | Compact state plus evidence fetched on demand |
| Compare as ablation | CADMAS-CTX, Qiao 2026, 2604.17950 (abstract) | WHO routing by past success per context bucket |
| Position against | Uno-Orchestra, Cui et al. 2026, 2605.05007 (abstract) | Learns decomposition and (model, primitive) routing together |
| Position against | BMAR, GRADE, Symphony-Coord, HALO, Competence-Aware Orchestration | See `closest_priors.md` |
| **Evidence against us** | What Do Additional Agents Buy?, Ruiz Luyten et al. 2026, 2612.28759 (abstract) | On the newest models tested, a single agent matched or beat every multi-agent system. Multi-agent won only on older or weaker models |
| **Evidence against us** | What Survives Preregistered Testing in Multi-Agent Handoffs?, Chen et al. 2026, 2612.04274 (abstract, intro) | Over 8,000 workflows: no handoff-design effect held across task sets |
| When it should work | When to Use Subagents, Yuan et al. 2026, 2609.19759 (abstract) | Subagents help when subtasks are loosely connected |

The two "against us" papers must be cited and answered. They are why every comparison below includes a single agent, a second benchmark, and hypotheses fixed before the test run.

**Gate 2:** read AOrchestra and the two "against us" papers in full. Add them to `closest_priors.md`.

---

## Step 3. Common benchmark

| Benchmark | Which papers use it | Decision |
|-----------|--------------------|----------|
| **AppWorld** | AppWorld paper (ReAct, PlanExec); Hybrid cloud/device agents (2605.30102); Yimao (2612.19732, also ReAct and CUGA) | **Primary.** Local, automatic scoring, later steps need earlier outputs |
| **FanOutQA** | Hybrid cloud/device agents, next to AppWorld | **Second.** Tests whether the context result holds elsewhere. Weak for WHO |
| GAIA | AOrchestra, CADMAS-CTX | Optional. Gated dataset; AOrchestra's code needs Jina and Serper API keys |
| HotpotQA | ReAct, ReWOO, Hybrid | Skip; short tasks |
| SWE-bench, Terminal-Bench | AOrchestra | Skip at first; heavy setup |
| CTF sets | D-CIPHER | Not used |

Published AppWorld scores, Task Goal Completion %, for orientation only:

| Method and model | Test-Normal | Test-Challenge |
|---|---|---|
| ReAct, GPT-4o (2024) | 48.8 | 30.2 |
| PlanExec, GPT-4o (2024) | 44.6 | 19.7 |
| ReAct, LLaMA3 (2024) | 20.8 | 3.4 |
| CodeAct, fine-tuned Mistral-7B (2024) | 0.0 | 0.0 |
| ReAct, GLM-5.3-Flash (Yimao paper, Dec 2026) | not reported | 81.3 |

Rules from the AppWorld authors that affect us:

- Tune and inspect errors on `train` and `dev` only. Never read individual test-task results. **RQ3 error analysis therefore uses `dev`.**
- Do not show the agent the ground truth or difficulty label.
- Do not hardcode API calls such as login.

Split sizes in the installed data (version 0.2.0): `train` 90, `dev` 57, `test_normal` 168, `test_challenge` 417. The 2024 paper had 105 and 60 for the first two; the test sets are unchanged.

**How many tasks are needed.** Simulated power of a paired McNemar test, assuming the two systems disagree on 30% of tasks:

| Tasks | True gain 8 points | 10 points | 15 points |
|---|---|---|---|
| 57 (about `dev`) | 14% | 21% | 47% |
| 168 (`test_normal`) | 43% | 62% | 95% |
| 585 (both test sets) | 94% | 99% | 100% |

`dev` is for building only and cannot prove RQ2. The final table needs **both test sets**. AppWorld tasks come in related groups (scenarios), so real power is somewhat lower; use a bootstrap clustered by scenario.

**Gate 3: passed 2026-12-21.** AppWorld 0.2.0.dev0 (commit `42b5bcf3`) installed; `appworld verify tasks` passes 147/147; split sizes above.

---

## Step 4. Fix the setup before running anything

**Model.** Replace Mistral-7B. A fine-tuned Mistral-7B solved 0% of AppWorld, and if every system scores zero, nothing can be compared.

| Role | Candidate | Download | Note |
|------|-----------|----------|------|
| Large | `QuantTrio/Qwen3.6-27B-AWQ` | 21.9 GB | Community quantization; test the load on one 40 GB A100 first |
| Small | `Qwen/Qwen3-14B-AWQ` | 10.0 GB | Official; the 14B model was already used on AppWorld (2605.30102) |

Serve them with vLLM. The two sizes also give a real WHO choice.

**Environments.** Three conda environments: `appworld` (benchmark), `vllm` (models), `pde-agents` (our code, talking to both over HTTP). The PyPI AppWorld needs `pydantic<2`; the current source accepts Pydantic 2 but breaks above 2.12, so it still needs its own environment. Manual setup commands: `research/guides/environment_setup.md`.

**Executor pool:** {small, large model} × {finder: reads and looks up APIs, operator: changes state}. Four executors.

**Gate 4:** single-agent ReAct with the large model scores above 15% and below 85% on `dev`. Outside that range, change the model.

---

## Step 5. Run the cited baselines

Same model, tools and step limit for all. Record success, tokens per role, executor context tokens, calls and time.

| ID | System | Context the executor sees | Source |
|----|--------|---------------------------|--------|
| B0 | Single ReAct agent | Full history | AppWorld's official agent, then our version |
| B1 | Planner → Executor | Task text only | D-CIPHER pattern |
| B2 | Planner → Executor | Everything | Full-dump control |
| B3 | Planner → Executor | LLM summary | Common practice |
| B4 | AOrchestra port | Written by orchestrator, which also picks the model | Their `delegate` design on AppWorld |

Order: 5 `train` tasks to debug → all of `dev` → stop. Test sets stay closed until Step 8.

These are same-model comparisons, not reproductions of published scores, because the models differ. Say this in the paper.

**Gate 5:** our B0 is within about 5 points of the official AppWorld ReAct agent on `dev`, using the same model. Otherwise our code has a bug.

---

## Step 6. Check that the problem exists (do this before building)

Save the plans from B1–B4 and **replay the same plans** while changing only executor and context.

1. **Context matters?** Compare B1, B2 and B3 on identical plans. Label failures: missing context, distracting context, wrong executor, bad plan, tool error.
2. **Executor matters?** Measure each executor's success per subtask type.
3. **Do they interact?** On about 30 `train` tasks, try all 4 executors × 4 context levels. Fit success ~ executor × context.
4. **Oracle.** The best cell per task estimates the most any Distributor could gain. Repeat runs with new seeds, because picking the best of 16 noisy cells looks better than it is.

**Gate 6, the main go / no-go decision:**

| Result | Action |
|--------|--------|
| Oracle beats the best fixed choice by 10+ points, and executor and context interact | Build the joint Distributor (Step 7) |
| Context matters, no interaction | Drop "joint". Paper becomes: item-level context selection |
| Only executor matters | Existing routers cover this. Change the benchmark or executor pool |
| Neither matters, or B0 wins on success and cost | Write it as a controlled negative study, or move to weaker models or longer tasks |

---

## Step 7. Proposed architecture

Working name: **CoDist**, coupled distribution.

```mermaid
flowchart TD
    G[Goal] --> P["Planner (frozen)"]
    P -->|subtask graph| D
    L[("Context ledger<br/>typed items: id, type, source, tokens")] --> D
    subgraph D [Distributor]
        C["1 Candidates<br/>from dependency graph"] --> S["2 Score<br/>P(success | subtask, executor, items)"]
        S --> J["3 Joint choice<br/>success - λ·tokens"]
    end
    J -->|package + list of omitted items| E["Chosen executor"]
    E -->|result| L
    E -->|failure| R["4 Diagnose"]
    R -->|missing context| D
    R -->|wrong executor| D
    R -->|bad plan| P
```

1. **Context ledger.** Every piece of information is a typed item: goal, constraint, dependency output, API doc, credential, earlier error. A package is a list of item ids, so each decision can be logged and replayed. (RQ1)
2. **Success estimator.** Predicts P(success) for a subtask, executor and set of items. Start with an LLM scorer; then train a small classifier on Step 6 `train` runs.
3. **Joint choice.** For each executor, add items while expected gain exceeds token cost λ. Then pick the best (executor, package) pair. Cost stays low: executors × items, not all subsets. (RQ2, RQ3)
4. **Diagnose and repair.** Change only the part that failed. (RQ4)

The executor also sees a one-line list of omitted items and may request one. Semantic Context Handoff already uses on-demand evidence, so we cite it and test this as an ablation, not as our contribution.

**What we claim as new:** executor-dependent context selection at item level, tested with the plan held fixed. Not hierarchy, routing, or context curation in general.

**Gate 7:** on `dev`, CoDist beats the best of B1–B4 on success, or matches it with at least 25% fewer total tokens, *including the Distributor's own tokens*.

---

## Step 8. Final experiments

Write down hypotheses, metrics and analysis code, and commit them **before** opening the test sets.

| Exp | Compare | Answers |
|-----|---------|---------|
| E1 | B0–B4 vs CoDist, both AppWorld test sets | RQ2 |
| E2 | Joint vs WHO only vs WHAT only vs both chosen independently | RQ2: is "joint" needed? |
| E3 | Remove one item type or signal at a time; swap packages between executors (`dev`) | RQ3 |
| E4 | After failure: retry / re-route / re-package / both / diagnosed repair | RQ4 |
| E5 | E1 on FanOutQA | Does it generalize? |
| E6 | Small model only, large model only, mixed | When does hierarchy help? |

- Primary metric: Task Goal Completion. Secondary: Scenario Goal Completion, total tokens, time.
- Three seeds. Paired test, scenario-clustered 95% intervals, Holm correction over the E1 comparisons.
- Give the single agent the same token budget as the multi-agent systems.
- For E4 use natural failures first; report injected failures separately.

**Gate 8:** results reported whichever way they fall.

---

## Step 9. Write the paper

Problem → AOrchestra and the gap → coupling evidence (Step 6) → CoDist → E1–E6 → when *not* to use a Distributor.
Suggested title: *Does the Right Context Depend on the Agent? Coupled Executor and Context Selection in Hierarchical LLM Systems*. Keep "Adaptive" only if E4 works.

---

## Next actions

See `TODO.md`.
