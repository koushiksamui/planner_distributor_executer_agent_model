# Experiment Design — Task Allocation Axis (WHO)

**Status:** draft (awaiting RQ approval + domain lock)  
**Date:** 2026-12-14  
**Scope:** Executor / subtask assignment policies inside Planner → Distributor → Executors  
**Important:** This axis alone studies **WHO**. For the project novelty claim (joint WHO+WHAT), cross these allocators with **fixed context policies** (see §4).

---

## 1. Architectural settings (system-level baselines)

| ID | Setting | Role |
|----|---------|------|
| S0 | Single agent | Weak baseline (no hierarchy). Proposed paper base: ReAct (Yao et al., 2023) |
| S1 | Planner → Executors (planner assigns / delegates) | Architectural baseline (no separate Distributor). Proposed paper base: D-CIPHER pattern (Ushio et al., 2025); public numbers companion: ReWOO |
| S2 | Planner → Distributor → Executors | Full proposed stack |

Paper check and first-run proposal: `research/literature/notes/base_models.md`, `research/experiments/base_model_proposal.md`.

Freeze Planner decomposition and Executor prompts/tools when comparing allocation policies inside S2.

---

## 2. Allocation policies (Distributor WHO axis)

Ordered from uninformed → informed → optimal oracle on small instances.

| ID | Policy | Definition | What it tests |
|----|--------|------------|---------------|
| A1 | **Random** | Uniform random executor per ready subtask | Chance / noise floor |
| A2 | **Round-robin** | Cycle through executors; ignore task content | Load balance without skill match |
| A3 | **Capability-unaware** | Assign using non-capability signals only (e.g. workload, idle time, FIFO, dependency order) — **no** skill/capability vector | Structural scheduling without expertise |
| A4 | **Capability-aware** | Match subtask capability needs to executor capability profile (static tags and/or empirical success rates) | Informed WHO routing |
| A5 | **Optimal (Hungarian)** | On **small controlled** bipartite instances with known cost/utility matrix \(C_{ij}\), solve min-cost / max-utility assignment | Upper bound / oracle when \(n\) small and \(C\) known |

### Notes on A3 vs A4
- **Unaware:** may still be “smart” about load/dependencies; just blind to *who is good at what*.  
- **Aware:** needs an explicit capability model (role tags, tools, historical accuracy, RouteLLM-style scores).  
- Keep A3/A4 clearly documented so reviewers cannot confuse “any heuristic” with “capability matching.”

### Notes on A5 (Hungarian)
- Use only when: equal (or padded) bipartite matching, known \(C_{ij}\), small \(n\) (e.g. ≤20) so \(O(n^3)\) is fine.  
- \(C_{ij}\) can be: negative predicted success, latency, token cost, or a weighted mix.  
- Report **regret** of A1–A4 vs A5: \(\mathrm{regret}(\pi)=\mathrm{util}(A5)-\mathrm{util}(\pi)\).  
- Do **not** claim Hungarian as a scalable online Distributor for large dynamic graphs — it is a **controlled oracle** and sanity check.

---

## 3. Papers to cite for these experiments

### Classical assignment / Hungarian oracle
| Cite for | Paper |
|----------|--------|
| Hungarian / Kuhn–Munkres algorithm | Kuhn, H. W. (1955). *The Hungarian method for the assignment problem.* Naval Research Logistics Quarterly. |
| Multirobot / distributed Hungarian lineage | Chopra et al. (2017). *A Distributed Version of the Hungarian Method for Multirobot Assignment.* IEEE TRO. DOI:10.1109/TRO.2017.2693377 |
| Decentralized Hungarian task allocation | Ismail & Sarangapani (2017). *Decentralized hungarian-based approach…* ICUAS. DOI:10.1109/ICUAS.2017.7991447 |
| MRTA taxonomy / hardness | Korsah, Stentz, Dias (2013). *A comprehensive taxonomy for multi-robot task allocation.* IJRR. (also cited in LLM allocation work) |

### LLM multi-agent allocation (directly analogous experiments)
| Cite for | Paper |
|----------|--------|
| LLM as allocator; **capability-aware vs uninformed**; planner vs orchestrator | *Self-Resource Allocation in Multi-Agent LLM Systems* (2025). arXiv:2504.02051 — shows explicit capability info improves allocation, especially with heterogeneous/suboptimal workers |
| **Random / Round-robin / skill-fixed** baselines in LLM MAS | *MetaCogAgent* (2026). arXiv:2605.17292 — table includes Single-Agent, Round-Robin, Random-Routing, Skill-Fixed |
| Capability-vector matching for dynamic task allocation | *AgentNet* (NeurIPS 2025) — capability requirement vector \(c_t\) matched to agent capability vector |
| Capability / preference-based model routing under cost | Ong et al. (2024). *RouteLLM.* arXiv:2406.18665 |
| Progress-aware online routing under budgets | ProgRouter (2026). arXiv:2608.25992 |
| Bandit executor selection (WHO) | Symphony-Coord (2026). arXiv:2602.00966 |
| Budgeted role assignment + communication compression | BMAR (2025). DOI:10.1109/ECCST68196.2025.11441200 — cite as related WHO+comms; not identical to Hungarian oracle |

### Architecture / hierarchy (system baselines S0–S2)
| Cite for | Paper |
|----------|--------|
| Planner–Executor | D-CIPHER (2025). arXiv:2502.10931 |
| Hierarchical plan → mid-layer → execute | HALO (2025). arXiv:2505.13516 |
| Conversation / implicit routing | AutoGen (2023). arXiv:2308.08155 |
| SOP / fixed roles | MetaGPT (2023). arXiv:2308.00352 |

### Context alignment warrant (needed when you add WHAT)
| Cite for | Paper |
|----------|--------|
| Open problem: context alignment | Guo et al. (2024). *LLM Multi-Agent Systems: Challenges and Open Problems.* arXiv:2402.03578 |

---

## 4. Required cross-factor: context policy (WHAT)

Without this, the study is a **task-allocation** paper, not a **context-aware Distributor** paper.

Hold context policy fixed while sweeping A1–A5 (and later sweep both):

| ID | Context policy | Description |
|----|----------------|-------------|
| C1 | Full dump | Goal + full history + all dependency outputs |
| C2 | Task-only | Planner subtask text only (D-CIPHER-like fresh context) |
| C3 | Summary | Compressed/summarized dependencies |
| C4 | Proposed package | Structured minimal-sufficient package (your method) |

**Minimum publishable grid (first paper):**  
- Allocation: A1, A2, A4, A5 (small set)  
- Context: C1, C2, C4  
- Systems: S0, S1, S2  

That yields the headline: capability-aware WHO helps, and **C4 beats C1/C2 at similar or lower tokens** under the same allocator.

---

## 5. Metrics

| Metric | Purpose |
|--------|---------|
| Task / subtask success (accuracy, pass@k, unit tests, etc.) | Quality |
| Tokens / $ / latency | Cost |
| Assignment validity (feasible matching, load balance) | Allocator correctness |
| Regret vs Hungarian (on controlled subset) | How far from oracle WHO |
| Context size (\|tokens in \(c_v\)\|) vs success | Context efficiency (WHAT) |
| Retries / reassignments | Robustness (links to RQ4) |

---

## 6. Controlled Hungarian protocol (recommended)

1. Build a small synthetic or curated set where each executor \(j\) has measurable success/cost on task type \(i\) (from held-out calibration runs).  
2. Form matrix \(C_{ij}\) (e.g. cost = \(\alpha(1-\hat{p}_{ij})+\beta\,\mathrm{latency}_{ij}+\gamma\,\mathrm{token}_{ij}\)).  
3. Run Hungarian → A5 assignment.  
4. Run A1–A4 on the **same** instance batch.  
5. Report mean utility and regret; optionally show A4 closes most of the gap to A5 when capability estimates are accurate, and collapses toward A1 when estimates are noisy (ablation).

This mirrors the spirit of Self-Resource Allocation (arXiv:2504.02051) capability-aware experiments, with a classical optimal baseline for small \(n\).

---

## 7. Verdict on this design

**Good for WHO.** Random → round-robin → capability-unaware → capability-aware → Hungarian is a clear, citeable ladder and matches practice in MetaCogAgent / Self-Resource Allocation / classical MRTA.

**Incomplete alone for your PhD novelty.** Add context-policy factor (§4) so the Distributor claim is joint WHO+WHAT, not “we rediscovered capability-aware assignment.”

---

## 8. Next locks needed from you

1. Exact definition of **capability-unaware** signals you will use  
2. How capability profiles are built (static roles vs empirical rates vs LLM judge)  
3. Eval domains / benchmarks  
4. Whether first paper includes C4 (recommended) or WHO-only pilot first  
