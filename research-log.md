# Research Log

Chronological record of research decisions and actions. Append-only.

| # | Date | Type | Summary |
|---|------|------|---------|
| 1 | 2026-12-14 | bootstrap | Scoped working title and Planner–Distributor–Executor architecture. Primary research interest locked on Distributor (executor selection + context provisioning). |
| 2 | 2026-12-14 | bootstrap | Literature search via arXiv + web: hierarchical MAS, routing/dispatch, context engineering, RouteLLM/ProgRouter/Symphony-Coord, HALO/InfiAgent/D-CIPHER/MegaAgent/ReDel, and open-problem surveys. |
| 3 | 2026-12-14 | bootstrap | Identified core gap: distribution is entangled with planning or reduced to WHO-only routing; WHAT context to send is under-theorized. Drafted RQ1–RQ4 for human approval. |
| 4 | 2026-12-14 | report | Wrote `literature/survey.md`, `literature/problem_definition.md`, `literature/candidate_RQs.md`, and `to_human/01_literature_gap_RQs.md`. |
| 5 | 2026-12-15 | bootstrap | Beginner explanation of RQ vs hypothesis. Drafted H1–H4 linked to RQ1–RQ4, mapped related problem/method papers, and wrote how-to tackle guide in `to_human/02_beginner_RQs_hypotheses_howto.md`. |
| 5 | 2026-12-14 | novelty | Checked novelty via Connected Papers (HALO, BMAR graphs) and Citation Tree (MetaGPT). Hierarchy/routing crowded; joint WHO+WHAT packaging still open. Added Tier A must-cites: BMAR, GRADE (arXiv:2607.10836), Competence-Aware Orchestration (arXiv:2610.13144), CB-Orchestrator. Updated `literature/notes/closest_priors.md`, `findings.md`, survey §5/§7/§8/§10, `research-state.yaml`, and human brief. |
| 6 | 2026-12-14 | design | Human proposed WHO allocation ladder: random, round-robin, capability-unaware, capability-aware, Hungarian oracle on small instances. Documented with citations in `literature/experiment_design_allocation.md`; flagged need to cross with context policies C1–C4. |
| 7 | 2026-12-16 | bootstrap | Initial environment: Python 3.13 venv, requirements, mock LLM, Planner/Distributor/Executor skeleton. Smoke test and 2 unit tests passed without an API key. |
| 8 | 2026-12-17 | organize | Split the repo into `research/` (literature, notes, logs, briefs) and `code/` (package, tests, configs, scripts). |
| 9 | 2026-12-17 | environment | Replaced the project venv with the Miniconda env `pde-agents` (Python 3.12). Smoke test and unit tests passed. |
| 10 | 2026-12-17 | literature | Checked base papers for the first experiment: ReAct as single-agent S0, D-CIPHER as Planner–Executor S1, ReWOO as public ReAct/Planner–Worker companion. Recorded verified reported results and a base-model experiment proposal. CTF kept out of the public eval domain. |
| 11 | 2026-12-17 | design | Recommended AppWorld as the shared first benchmark because ReAct and D-CIPHER used different original sets. First run on AppWorld `dev`; HotpotQA optional side check; CTF unused. |
| 12 | 2026-12-18 | code | Implemented S0 ReAct baseline environment with local Hugging Face LLM provider. Trimmed unused literature deps from requirements. Added mini_tools harness; AppWorld kept optional. Default model Mistral-7B-Instruct-v0.3 4-bit. |
| 13 | 2026-12-18 | experiment | Verified S0 on mini_tools with local Mistral-7B 4-bit on A100 (`CUDA_VISIBLE_DEVICES=5`). Calc task succeeded. Documented in `research/experiments/s0_react_baseline.md`. |
