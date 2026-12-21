# Research Findings

## Research Question

How should a Distributor in a hierarchical LLM multi-agent system jointly decide **which Executor** should run a subtask and **what context package** that Executor should receive, so that overall task success improves under cost and robustness constraints?

## Current Understanding

*(Literature phase — pre-experiment)*

Hierarchical LLM multi-agent systems commonly separate high-level planning from low-level execution, but the middle layer that maps subtasks to agents is usually:

1. **Implicit** (conversation/handoff patterns: AutoGen, ChatDev),
2. **Entangled with planning** (Planner delegates with task text: D-CIPHER, MegaAgent, ReDel),
3. **Role instantiation** (create a new specialist: HALO),
4. **WHO-only routing** (select model/agent by capability, cost, or progress: RouteLLM, Symphony-Coord, ProgRouter, InfiAgent, Competence-Aware Orchestration), or
5. **WHO + communication efficiency** (compress or gate messages: BMAR claim–evidence compression; GRADE gated communication) — close to us, but not hierarchical context-*package* design.

Surveys (Guo et al., 2024) explicitly flag **context alignment** across (i) overall goal, (ii) agent-local task, and (iii) peer-provided information as unresolved. This supports treating the Distributor as a first-class research object whose decision is **joint**: executor identity **and** information provisioning.

**Novelty check (2026-12-14, Connected Papers + Citation Tree):** Hierarchy/routing is crowded. Defensible gap remains **joint WHO+WHAT context packaging** in a Planner→Distributor→Executor stack. Must differentiate packaging from BMAR compression and GRADE communication gates. Full notes: `research/literature/notes/closest_priors.md`.

## Key Results

None yet (experiments not started). Literature synthesis is in `research/literature/survey.md`.

**Base-model check (2026-12-17):** S0 = ReAct (Yao et al., 2023); S1 = D-CIPHER-style Planner–Executor (Ushio et al., 2025); ReWOO (Xu et al., 2023) kept as the public ReAct vs Planner–Worker number companion. Checked reported results and the first experiment proposal: `research/literature/notes/base_models.md`, `research/experiments/base_model_proposal.md`. These are paper numbers, not our replications.

**Baseline code (2026-12-18):** S0 ReAct runner lives in `code/src/pde_agents/baselines/react.py`. Local LLM provider is `LLM_PROVIDER=huggingface` (default model `mistralai/Mistral-7B-Instruct-v0.3`, 4-bit). First wiring env is `mini_tools`; AppWorld remains the target public benchmark once installed.

## Patterns and Insights

- Systems that improve hierarchy often improve **decomposition** or **team formation**, not the **information interface** between planner output and executor input.
- Context policies in practice are crude: full dump, hard truncation, or post-hoc summarization.
- Routing research matured faster for **model selection under cost** than for **role/capability selection under dependency and partial observability**.
- Closest prior art for this PhD niche:
  - **Tier A (highest risk):** BMAR (WHO + communication compression), GRADE / Route–Communicate–Reason (gated agent/depth/communication), Competence-Aware Orchestration (WHO + topology), CB-Orchestrator (bandit workflow).
  - **Tier B:** HALO (hierarchy), Symphony-Coord (adaptive executor routing), D-CIPHER (planner–executor context split), RouteLLM/ProgRouter (model routing), Guo et al. open problems (context alignment).

## Lessons and Constraints

- Do not claim novelty for “hierarchical planner + multiple executors” alone — that pattern is established.
- Do not claim novelty for “routing + cheaper communication” alone — BMAR and GRADE already occupy that.
- Novelty must center on **Distributor decision-making**, especially **context-aware packaging** (WHAT the executor sees) jointly with **executor selection** (WHO), under cost/robustness.
- Keep Planner and Executor policies controllable/fixed in ablations so Distributor effects are identifiable.
- Avoid offensive-security evaluation domains for the public research track if using D-CIPHER-like setups; prefer general reasoning / coding / tool-use benchmarks.

## Open Questions

- RQ candidates RQ1–RQ4 awaiting human approval (`research/literature/candidate_RQs.md`).
- Lock S0/S1 base models and first domain (`research/experiments/base_model_proposal.md`).
- Recommended first benchmark: AppWorld `dev` (`research/literature/notes/benchmark_choice.md`).
- What proxy metric can score context sufficiency without gold-labeled minimal contexts?
- Should the Distributor be an LLM policy, a learned bandit/classifier, or a hybrid?

## Optimization Trajectory

Not started.
