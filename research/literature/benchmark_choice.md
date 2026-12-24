# Benchmark Choice for the First Experiment

**Date:** 2026-12-17, updated 2026-12-24  
**Status:** AppWorld was chosen on 2026-12-21. The multi-app rules below are proposed; confirm with supervisor

ReAct and D-CIPHER used different benchmarks. That is normal. Those papers were answering different questions on different domains. This project needs **one shared benchmark** on which the single agent, the Planner–Executor and the Distributor can all run.

Copy the **architectures**. Do not copy HotpotQA as the main set, and do not copy NYU CTF / Cybench / HackTheBox.

---

## What this experiment needs from a benchmark

The Distributor decides WHO runs a subtask and WHAT context that executor sees. A useful benchmark therefore needs:

1. Multi-step tasks with dependencies
2. Mixed skills: look up information, reason, write/run code, check the result
3. Intermediate outputs that later steps actually need
4. A cost of dumping too much context (API docs, history, files)
5. Automatic success scoring
6. A closed, repeatable environment
7. Public citation

---

## Recommendation

**Primary benchmark: AppWorld** (Trivedi et al., ACL 2024).  
**First run:** AppWorld `dev` (57 tasks in the version we use; 60 in the paper).  
**Paper table:** both test sets, `test_normal` (168) and `test_challenge` (417). `dev` is too small to prove a result; see `research/plan.md`, Step 3.

AppWorld is a simulated world of 9 apps and 457 APIs. A task is an everyday instruction, for example finding an order and acting on it. Success is checked by state-based unit tests: Task Goal Completion (TGC) and Scenario Goal Completion (SGC).

Why it fits:

- The original paper already ran **ReAct** and **PlanExec** (planner then executor). GPT-4o ReAct scored 48.8 TGC on Test-N and 30.2 on Test-C. GPT-4o PlanExec scored 44.6 and 19.7. That gives both baselines a published starting point on the **same** benchmark.
- Tasks need planning, API lookup, code, and checking. That matches a Distributor choosing among specialist executors.
- Later steps need earlier outputs: login tokens, order ids, amounts, file names. Withholding those is under-provisioning. Dumping the full API catalog and full history is over-provisioning.
- The environment is local and resettable. No live web, no CTF.

Start on `dev`, not the full 750. Keep both test sets closed until the final run.

---

## Does AppWorld really need a Distributor? (added 2026-12-24)

Not every task does. The paper reports these averages:

| Split | Apps per task, average | Maximum |
|---|---|---|
| train + dev + test_normal | 1.5 | 3 |
| test_challenge | 2.0 | 6 |

Many tasks use one app, and one agent can do those. So the experiment needs three rules.

**1. Report two results.** All tasks, and multi-app tasks (two or more apps, not counting `api_docs` and `supervisor`). Fix this rule before opening the test sets. AppWorld stores the needed apps with the answers, so use them only to group results *after* a run. Never show them to an agent. First count the multi-app tasks in `train` and `dev`: if there are too few, the result will be unclear.

**2. Give executors real differences.** Each executor knows some apps and has its own Python session. Then information moves only when it is sent. MAST (Cemri et al., 2025, arXiv:2503.13657) already built AppWorld agents that each handle one app, under a supervisor, so app specialists are not our invention.

**3. Do not make WHO too easy.** If each app belongs to exactly one executor, choosing WHO is a lookup: "send a Venmo payment" → Venmo executor. A simple rule would do that perfectly, and a Distributor could only win on WHAT. Two model sizes per app group make WHO a real choice, because the small model is cheaper but fails more.

A reviewer may say we split the apps to create the need for a Distributor. The answer is the single-agent baseline: it has all apps and must be in the table. If it wins, we report that.

---

## Benchmarks considered

| Benchmark | Fit for this project | Use |
|-----------|----------------------|-----|
| **AppWorld** | Best shared fit: multi-step, code+tools, ReAct and PlanExec already reported, state tests | **Primary** |
| GAIA validation | Strong mixed-skill assistant tasks; 165 public questions; exact-match answers | Optional second benchmark later |
| HotpotQA | Good ReAct / ReWOO comparison; weak specialist choice | Only if the first question is token cost vs ReAct |
| HumanEval / MBPP | Easy unit tests; usually one coding step | Wiring check only |
| MAC-Bench (2026, arXiv:2611.01728) | Built to need collaboration, 48 test tasks. But no system solved more than 6.25%, and AOrchestra solved 0% in the reported tables | Too hard now; cite it |
| CuisineWorld (used in arXiv:2504.02051) | Good for assigning work to workers. It is a cooking game with little context to select | Not used |
| OrchBench (2026, arXiv:2607.25656) | Simulates plans instead of running agents | Not used |
| SWE-bench Lite | Real repo bugs; heavy Docker; Lite is mostly single-file fixes | Later coding scale-up, not first run |
| PEAR | Planner–executor **safety/robustness** suite | Not the utility benchmark |
| NYU CTF / Cybench | D-CIPHER's domain | Architecture citation only |

GAIA is the right second benchmark if a reviewer asks for general tool-use beyond apps. It needs web search, files, and sometimes images/audio, so it is a heavier first setup than AppWorld.

HotpotQA remains useful as a small side check against ReAct/ReWOO numbers. It is a weak main set for WHO, because the workers are mostly search and answer, not different specialists.

---

## How to run the first table

Same LLM, same AppWorld `dev` tasks, same tools:

| System | What it is |
|--------|------------|
| B0 | ReAct single agent, full history, all apps |
| B1 | Planner → Executors, fixed rule picks the executor, task text only |
| B5 | Planner also picks executor and context, in one prompt |
| CoDist | Planner → **separate** Distributor → Executors |

**B5 against CoDist is the key comparison.** It asks if a *separate* Distributor is needed. The full list of systems is in `research/plan.md`, Step 5.

Report TGC, tokens, executor context size, and latency.

Do not compare first-run scores to the AppWorld GPT-4o leaderboard unless the same model and split are used. The papers lock the metric and the architecture. Our first model can be smaller.

---

## Related AppWorld results to cite

Routed Graph Handoff (arXiv:2608.25277) tested how a plan is passed to a separate executor on AppWorld, with 152 paired trials. Plain text scored 51.7% and a graph format scored 37.1%. So a strict structured handoff can hurt. Our context package should keep the subtask in plain language.
