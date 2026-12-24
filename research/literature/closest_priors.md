# Closest Prior Notes (Distributor Lens)

Must-cite priors for positioning the joint **WHO+WHAT** Distributor.  
Updated 2026-12-24 with DeOrch, Routed Graph Handoff and the AppWorld multi-agent setup from MAST.  
Earlier update 2026-12-14 after Connected Papers / Citation Tree novelty check (HALO + BMAR graphs).

**Novelty rule (revised 2026-12-24):**

| Claim | Safe? | Why |
|---|---|---|
| Planner + Executors | No | PlanExec, D-CIPHER, PEVR |
| A separate module that picks the executor | No | DeOrch |
| Choosing executor and context for each subtask | No | AOrchestra |
| Choosing the handoff format on AppWorld | No | Routed Graph Handoff |
| The best context **depends on** which executor gets it, tested item by item with the plan fixed | Possibly open | Found in none of the papers read so far |
| A separate Distributor against a planner that makes the same choices | Possibly open | Not found so far; check AOrchestra and DeOrch in full |

"Possibly open" means no such test was found, not that none exists.

---

## Tier A — Highest differentiation risk (must position against in every paper draft)

### AOrchestra (Ruan et al., ICML 2026) — arXiv:2602.03786 — CLOSEST COMPETITOR (added 2026-12-21)

- **Core:** Each sub-agent is a tuple (Instruction, Context, Tools, Model). The orchestrator curates context and picks tools and model per subtask. Code: https://github.com/FoundationAgents/AOrchestra
- **Evidence:** Context ablation on 50 GAIA tasks, average: curated 96, no context 86, full context 84.
- **Consequence:** "Nobody jointly selects executor and context package" is no longer a safe claim. The novelty rule and positioning sentence in this file predate this finding.
- **Gap vs us:** Context is free text from the same LLM that plans; no item-level record; sub-agent model held fixed in the context ablation, so executor-context interaction is not tested there.

### DeOrch (Wu & Lu, 2026) — arXiv:2610.07556 — added 2026-12-24

- **Core:** separates planning from worker selection. The planner writes a dependency graph without seeing the workers. A separate matcher then picks workers for each subtask, using their past behaviour on test questions and a bandit that learns online.
- **Evidence:** the abstract reports better results than earlier learned orchestrators, with fewer worker calls. Tasks include MuSiQue, TravelPlanner, LiveCodeBench and GAIA. Not AppWorld. Six worker models, about 4B to 14B.
- **Consequence:** "a separate module between Planner and Executors" is **not new**. The matcher is already a Distributor for WHO.
- **Gap vs us:** in the parts read, the matcher picks workers but not what information each worker sees. **Read the full paper to confirm this.**

### Routed Graph Handoff (Banerjee & Chadha, 2026) — arXiv:2608.25277 — added 2026-12-24

- **Core:** a small LLM router picks the format of each handoff: plain text or a typed dependency graph.
- **Evidence on AppWorld:** text 51.7%, graph 37.1%, router 51.7%, best format per task 60.3%. So the router matched plain text but did not beat it.
- **Consequence:** the closest prior on our benchmark. It shows that how work is handed over matters on AppWorld.
- **Gap vs us:** it chooses the *format*, not which items to include or which executor to use.

### BMAR — Budgeted Multi-Agent Routing (Yang et al., 2025)

- **Venue / ID:** ECCST 2025; DOI `10.1109/ECCST68196.2025.11441200`; S2 `774b50f401ceb25613f4e8ff9dbc0d1feca235a3`
- **Core:** Dynamically allocates agents and communication rounds under explicit budgets.
- **Three moves:** (1) adaptive role assignment from task characteristics + uncertainty; (2) claim–evidence compression to cut communication overhead; (3) budget-aware routing for accuracy–cost tradeoff.
- **Evidence:** Pareto gains vs single-agent / fixed multi-agent (e.g. GSM8K +8.9pp at 4× budget; ~58% fewer tokens vs fixed MAS at similar accuracy).
- **Distributor angle:** Jointly touches **WHO** (roles/agents) and **communication content reduction**.
- **Gap vs us:** Peer collaboration framing; compresses messages (claim–evidence), does **not** formalize hierarchical Planner→Distributor→Executor **context packages** (goal fragment, deps, artifacts, memory slices) conditioned on executor capability. Compression ≠ principled context provisioning / sufficiency metrics.
- **Cite as:** Closest joint WHO + information-reduction prior; differentiate packaging vs compression and hierarchy vs peer debate.

### GRADE — Route, Communicate, and Reason (Ghosh & Chakraborty, 2026)

- **ID:** arXiv:2607.10836
- **Core:** Hierarchical multi-agent system with four learned gates: agent selection, hierarchy depth, inter-agent communication, branch pruning. Trained with CoGRPO; hot-swappable Expert Registry.
- **Distributor angle:** Explicitly asks *which agents*, *how deep*, and *when communication is worth its cost* — very close to joint routing + communication control.
- **Gap vs us:** Gates **whether/when** to communicate and how deep to go; does not optimize the **structured context package payload** an executor receives for a Planner-produced subtask. Focus is efficient hierarchical ensembling/reasoning, not Distributor science between Planner outputs and Executor inputs.
- **Cite as:** Closest hierarchical gated routing + communication prior; differentiate payload design / minimal sufficiency from gate-on-communication.

### Competence-Aware Orchestration (Wang et al., 2026)

- **ID:** arXiv:2610.13144
- **Core:** Two-stage framework: model backbone competence on the current query → adapt role activation and communication graph. More collaboration is not always better.
- **Evidence:** Adjusts collaboration by competence; gains accuracy and/or reduces tokens depending on backbone strength.
- **Distributor angle:** Strong adaptive **WHO + topology** orchestration.
- **Gap vs us:** Selects roles and edges, not **what information** each activated agent receives. Competence signal ≠ context package composition.
- **Cite as:** Best recent “adapt how much to collaborate” prior; differentiate topology from context provisioning.

### CB-Orchestrator (Sun et al., 2026)

- **Core (from Connected Papers neighborhood of BMAR):** Adaptive workflow optimization for LLM agents via contextual bandits.
- **Distributor angle:** Same family as Symphony-Coord — learned orchestration under feedback.
- **Gap vs us:** Workflow/policy selection; not joint executor + context-package decision with sufficiency metrics.
- **Cite as:** Bandit orchestration sibling; group with Symphony-Coord / ProgRouter as WHO/workflow routers.

---

## Tier B — Hierarchical / Planner–Executor stack (must cite; lower direct overlap)

### HALO (Hou et al., 2025) — arXiv:2505.13516

- **Stack:** prompt refine → high-level planner → mid-level role-design → low-level inference; MCTS for workflow search.
- **Strength:** Clean hierarchical separation; strong empirical gains on HumanEval/MMLU/MATH.
- **Distributor angle:** Mid-layer *instantiates* agents/roles for a subtask rather than selecting from a fixed pool and packaging context.
- **Cite as:** Closest hierarchical orchestration; differentiate by joint WHO+WHAT over an executor pool.

### Symphony-Coord (2026) — arXiv:2602.00966

- **Core:** Executor selection as two-stage contextual bandit (filter + LinUCB).
- **Features:** match score, prior success, reliability/runtime signals; reward mixes success, agreement, optional correctness, latency.
- **Distributor angle:** Best prior for adaptive WHO.
- **Gap:** Does not optimize the content of the context package sent to the chosen executor.

### PlanExec in AppWorld (Trivedi et al., 2024) — arXiv:2407.18901 — our base system

- **Core:** one plan, then one executor for every step. Details in `base_models.md`, section 0.
- **Gap:** no choice of executor and no choice of context.

### PEVR (Rainone et al., 2026) — arXiv:2605.30102

- **Core:** strong planner and verifier with one weaker executor, tested on AppWorld.
- **Gap:** one executor per run, and no item-level context choice.

### MAST (Cemri et al., 2025) — arXiv:2503.13657

- **Core:** a study of why multi-agent systems fail. One of its test systems is AppWorld with one agent per app and a supervisor.
- **Distributor angle:** precedent for app-specialist executors. The supervisor holds the user's details and logins, and the app agents must ask for them.
- **Gap:** it studies failures; it does not propose a distribution method.

### D-CIPHER (Udeshi et al., 2025) — arXiv:2502.10931

- **Core:** Planner + heterogeneous Executors (+ Auto-prompter); Delegate creates fresh executor histories; summaries return to Planner.
- **Distributor angle:** Shows value of isolating executor context for focus.
- **Gap:** Planner owns both planning and delegation; context ≈ delegated task details; domain is CTF/offensive security.

### RouteLLM (Ong et al., 2024) — arXiv:2406.18665

- **Core:** Learn to route between strong/weak LLMs from preference data under cost threshold.
- **Distributor angle:** Mature methodology for selection under quality–cost tradeoff.
- **Gap:** Model routing with full query; no hierarchical subtask context packaging.

### ProgRouter (2026) — arXiv:2608.25992

- **Core:** Online progress-guided LLM routing under quality–cost–time budgets; multi-view progress scoring.
- **Distributor angle:** Strong online orchestration prior; progress as routing signal.
- **Gap:** Selects which LLM runs a step; not which information that agent should see.

### Han et al. open problems (2024) — arXiv:2402.03578

- **Core:** Challenges in global planning and multi-agent context alignment.
- **Use as:** Conceptual warrant — aligning overall / peer / local contexts with decomposed tasks remains unresolved.

---

## Tier C — Neighborhood watch (cite if space; do not ignore in related work)

Seen in Connected Papers graphs around HALO/BMAR; useful for related-work completeness:

| Paper | Why it appears near us | Differentiation one-liner |
|-------|------------------------|---------------------------|
| HieraMAS (2026) | Intra-node LLM mixtures + inter-node topology | Systems/topology optimization, not context packages |
| ARMOR-MAD (2026) | Adaptive routing for heterogeneous multi-agent debate | Debate routing ≠ hierarchical context provisioning |
| Learning How Much to Collaborate (2026) | Difficulty-aware topology selection | Topology intensity, not payload design |
| FRACTAL (2026) | Formal communication / depth bounds | Architecture formalism, not Distributor policy |
| LEMON / COLLATOR (2025–26) | Learned multi-agent orchestration via RL | Orchestration learning; not joint WHO+WHAT packaging |
| Response-Conditioned Parallel-to-Sequential Orchestration (2026) | Adaptive orchestration structure | Structure switching ≠ context sufficiency |
| MERMAIDS (2026) | Structured memory / evidence reuse in agentic RAG | Evidence reuse for RAG, not Distributor packages |
| DyFlow / HierFlow / EvoRL / JudgeFlow | Dynamic / searched / judged workflows | Workflow search ≠ information interface to executors |

---

## Positioning (rewrite in your own words)

The earlier paste-ready sentence was removed on 2026-12-24. It claimed the joint choice of executor and context, which AOrchestra already does.

Points your own version should cover:

1. Who already separates worker selection from planning (DeOrch).
2. Who already picks executor and context together (AOrchestra).
3. What neither one tested, after you have read both in full.
