# Benchmark Choice for the First Experiment

**Date:** 2026-12-17  
**Status:** recommendation, waiting for human lock

ReAct and D-CIPHER used different benchmarks. That is normal. Those papers were answering different questions on different domains. This project needs **one shared benchmark** on which S0 ReAct, S1 Planner–Executor, and S2 Distributor can all run.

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
**First run:** AppWorld `dev` (60 tasks).  
**Later paper table:** AppWorld `test_normal` (168 tasks).

AppWorld is a simulated world of 9 apps and 457 APIs. A task is an everyday instruction, for example finding an order and acting on it. Success is checked by state-based unit tests: Task Goal Completion (TGC) and Scenario Goal Completion (SGC).

Why it fits:

- The original paper already ran **ReAct** and **PlanExec** (planner then executor). GPT-4o ReAct scored 48.8 TGC on Test-N and 30.2 on Test-C. GPT-4o PlanExec scored 44.6 and 19.7. That gives S0 and S1 a published starting point on the **same** benchmark.
- Tasks need planning, API lookup, code, and checking. That matches a Distributor choosing among specialist executors.
- Later steps need earlier outputs: login tokens, order ids, amounts, file names. Withholding those is under-provisioning. Dumping the full API catalog and full history is over-provisioning.
- The environment is local and resettable. No live web, no CTF.

Start on `dev`, not the full 750. After the pipeline works, run `test_normal`. Leave `test_challenge` for later; those tasks need unseen Amazon/Gmail APIs.

---

## Benchmarks considered

| Benchmark | Fit for this project | Use |
|-----------|----------------------|-----|
| **AppWorld** | Best shared fit: multi-step, code+tools, ReAct and PlanExec already reported, state tests | **Primary** |
| GAIA validation | Strong mixed-skill assistant tasks; 165 public questions; exact-match answers | Optional second benchmark later |
| HotpotQA | Good ReAct / ReWOO comparison; weak specialist choice | Only if the first question is token cost vs ReAct |
| HumanEval / MBPP | Easy unit tests; usually one coding step | Wiring check only |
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
| S0 | ReAct single agent, full history |
| S1 | Planner–Executor, executor sees delegated task only |
| S1-full | Planner–Executor, executor sees full dump |
| S2 | Planner–Distributor–Executor, proposed context package |

Report TGC, tokens, executor context size, and latency.

Do not compare first-run scores to the AppWorld GPT-4o leaderboard unless the same model and split are used. The papers lock the metric and the architecture. Our first model can be smaller.

---

## Decision needed

Lock AppWorld `dev` as the first benchmark?
