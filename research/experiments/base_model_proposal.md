# Proposed First Experiment on the Base Models

**Date:** 2026-12-17  
**Status:** proposal, waiting for domain and RQ confirmation  
**Depends on:** `research/literature/notes/base_models.md`

This note is the experimental thought that follows from the two base papers. It does not replace RQ approval. It says how those papers should be used.

---

## 1. Claim to test first

The first experiment is **not** "our Distributor is best."

The first experiment is:

1. ReAct-style single agent (S0) can be run on our task set.
2. D-CIPHER-style Planner–Executor (S1) can be run on the same set, with the same LLM.
3. Only after those two bases are stable, insert the Distributor (S2) and change WHO and WHAT.

If S1 does not beat or usefully compress S0, a Distributor on top of S1 has nothing clear to improve.

---

## 2. Thought on the two bases

### ReAct (S0)

ReAct is the honest lower architecture. One agent holds the goal, the plan, the tool results, and the mistakes in one history. That is simple and often strong. It is also the condition our project criticizes: the worker sees everything, including noise, and token cost grows with the trajectory.

Use ReAct as:
- the quality floor / reference
- the cost ceiling for context
- the place where under- and over-provisioning do not yet exist, because there is only one context

### D-CIPHER (S1)

D-CIPHER already splits thinking from doing. Its published gain over single-agent CTF baselines is real on that domain: 19.0% vs 13.0% / 13.5% with Claude 3.5 Sonnet on NYU CTF Bench. The useful idea for us is narrower than the CTF system:

- Planner keeps the long state
- Executor gets a fresh, short context
- Executor returns a summary

That is already a **fixed context policy**, close to our C2 `task_only`. It is not a Distributor. The Planner chooses the next task and writes the task text. Nobody separately decides which specialist should run, or which dependency outputs, constraints, and memory slices that specialist needs.

Use D-CIPHER as:
- the architectural baseline with no Distributor
- the source of C2
- the proof that Planner–Executor alone is not our contribution

### ReWOO (companion numbers)

ReWOO shows why S1 is not automatically better than S0 on every metric. On HotpotQA, ReWOO accuracy is slightly higher than ReAct (42.4 vs 40.8), EM is slightly lower (30.4 vs 32.2), and tokens drop from 9795 to 1986. Hierarchy can buy efficiency without buying exact match.

That is the right expectation for our first table: report success **and** tokens. A method that only wins one of them is not yet a full result.

---

## 3. Recommended task set

**Primary benchmark: AppWorld** (Trivedi et al., ACL 2024). Full note: `research/literature/notes/benchmark_choice.md`.

ReAct used HotpotQA / FEVER / ALFWorld / WebShop. D-CIPHER used CTF benches. Those papers still supply the architectures. The experiment needs one shared set.

AppWorld is the best shared set because tasks are multi-step, need API lookup + code + checking, later steps need earlier outputs, and the original paper already reported ReAct and PlanExec on the same tasks. Score with Task Goal Completion.

| Stage | Split | Size |
|-------|-------|------|
| First run | `dev` | 60 |
| Paper table | `test_normal` | 168 |
| Later stress test | `test_challenge` | 417 |

HotpotQA stays an optional side check against ReAct/ReWOO. HumanEval is only a wiring check. GAIA can be a later second benchmark. Do not start on NYU CTF, Cybench, or HackTheBox.

---

## 4. Systems to run

Hold the LLM, temperature, tools, and task list fixed.

| Run | System | Context rule |
|-----|--------|--------------|
| B0 | S0 ReAct single agent | full growing history |
| B1 | S1 Planner–Executor, D-CIPHER-style | Executor sees delegated task only (C2); Planner sees summaries |
| B2 | S1 Planner–Executor | Executor sees full dump (C1): goal + history + all prior outputs |
| B3 | S2 + capability-aware WHO + C2 | first Distributor insertion, same thin context as B1 |
| B4 | S2 + capability-aware WHO + proposed package C4 | goal slice + needed dependency outputs + constraints |

B0–B2 are the base-model experiment. B3–B4 are the first Distributor probe, only after B0–B2 run.

Inside S1, the Planner itself chooses which Executor to call, or always uses one general Executor. Record that choice. If S1 uses one general Executor, then B3 is the first real WHO decision.

---

## 5. Hypotheses for this first table

These sit under the existing H2, but they are weaker and prior:

- **Hb1.** S1 (B1) uses fewer Executor-side tokens than S0 (B0) on the same tasks.
- **Hb2.** S1 with task-only context (B1) loses success against S1 with full dump (B2) on tasks whose later steps need earlier outputs. That failure is under-provisioning.
- **Hb3.** S1 with full dump (B2) costs more tokens than B1, and may not raise success by the same amount. That failure is over-provisioning.
- **Hb4.** If Hb2 or Hb3 holds, a Distributor that keeps dependencies and drops unrelated history (B4) is justified.

If Hb2 and Hb3 both fail, the task set is too easy or the Planner already writes complete task text. Change the tasks before building a smarter Distributor.

---

## 6. Metrics

| Metric | Why |
|--------|-----|
| Final task success | quality |
| Tokens in / out, split by Planner vs Executor | cost |
| Executor context tokens | WHAT size |
| Latency | practical cost |
| Failure type: wrong plan / missing context / wrong executor / tool error | mechanism |

Do not compare our first mock or GPT-4o-mini numbers to the papers' PaLM-540B or Claude 3.5 Sonnet scores. Those papers lock the **architecture and the metric**, not the absolute leaderboard value.

---

## 7. What to implement next

1. Add an S0 ReAct runner beside the current pipeline.
2. Add an S1 runner: Planner → Executors, no Distributor, C2 context, summary back to Planner.
3. Build a 20–30 task locked set with gold success checks.
4. Run B0, B1, B2 with one real model, small `n`, and write the first result table.
5. Only then add B3/B4.

The current mock pipeline is enough to test wiring. It cannot produce a research result.

---

## 8. Decision needed

1. Lock S0 = ReAct and S1 = D-CIPHER-style Planner–Executor as the base models?
2. First benchmark: AppWorld `dev`?
3. First model: keep mock for wiring, then which API model for the real 20–30 task run?
