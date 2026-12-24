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

Surveys (Han et al., 2024) explicitly flag **context alignment** across (i) overall goal, (ii) agent-local task, and (iii) peer-provided information as unresolved. This supports treating the Distributor as a first-class research object whose decision is **joint**: executor identity **and** information provisioning.

**Novelty check (2026-12-14, Connected Papers + Citation Tree), replaced by the 2026-12-24 update below:** Hierarchy/routing is crowded. At that time the gap looked like **joint WHO+WHAT context packaging** in a Planner→Distributor→Executor stack. Must differentiate packaging from BMAR compression and GRADE communication gates. Full notes: `research/literature/closest_priors.md`.

**Update (2026-12-24):**

- **The gap is smaller.** AOrchestra already picks executor and context together. DeOrch already separates worker selection from planning. A separate Distributor is not new by itself.
- **What may still be open:** whether the best context depends on the executor, and whether a separate Distributor beats a planner that makes the same choices.
- **The proposed base system is PlanExec** (AppWorld), which has public code. It loses to single-agent ReAct in 7 of 8 published comparisons, so a planner alone is not enough.
- **Planning can help a weaker executor.** In PEVR, Qwen3-32B went from 0.07 to 0.21 success on AppWorld with a GPT-4o supervisor.
- **Not every AppWorld task needs several agents.** The average is 1.5 to 2.0 apps per task.

## Key Results

None yet (experiments not started). Literature synthesis is in `research/literature/survey.md`.

**Base-model check (2026-12-17):** S0 = ReAct (Yao et al., 2023); S1 = D-CIPHER-style Planner–Executor (Udeshi et al., 2025), changed to PlanExec on 2026-12-24; ReWOO (Xu et al., 2023) kept as the public ReAct vs Planner–Worker number companion. Checked reported results and the first experiment proposal: `research/literature/base_models.md`, `research/archive/base_model_proposal.md`. These are paper numbers, not our replications.

## Patterns and Insights

- Systems that improve hierarchy often improve **decomposition** or **team formation**, not the **information interface** between planner output and executor input.
- Context policies in practice are crude: full dump, hard truncation, or post-hoc summarization.
- Routing research matured faster for **model selection under cost** than for **role/capability selection under dependency and partial observability**.
- Closest prior art for this PhD niche:
  - **Tier A (highest risk):** BMAR (WHO + communication compression), GRADE / Route–Communicate–Reason (gated agent/depth/communication), Competence-Aware Orchestration (WHO + topology), CB-Orchestrator (bandit workflow).
  - **Tier B:** HALO (hierarchy), Symphony-Coord (adaptive executor routing), D-CIPHER (planner–executor context split), RouteLLM/ProgRouter (model routing), Han et al. open problems (context alignment).

## Lessons and Constraints

- Do not claim novelty for “hierarchical planner + multiple executors” alone — that pattern is established.
- Do not claim novelty for a separate worker-selection module (DeOrch) or for picking executor and context together (AOrchestra).
- Do not claim novelty for “routing + cheaper communication” alone — BMAR and GRADE already occupy that.
- Novelty must center on what the Distributor adds: context that depends on the executor, tested item by item with the plan fixed.
- Always include a baseline where the planner does the Distributor's job.
- Keep Planner and Executor policies controllable/fixed in ablations so Distributor effects are identifiable.
- Avoid offensive-security evaluation domains for the public research track if using D-CIPHER-like setups; prefer general reasoning / coding / tool-use benchmarks.

## Open Questions

- Next steps are in `TODO.md`. RQ1–RQ4 were approved on 2026-12-21. One addition to RQ2 is waiting for approval (`plan.md`, Step 1).
- How many `train` and `dev` tasks need two or more apps?
- How should the apps be grouped into executors?
- What proxy metric can score context sufficiency without gold-labeled minimal contexts?
- Should the Distributor be an LLM policy, a learned bandit/classifier, or a hybrid?

## Optimization Trajectory

Not started.
