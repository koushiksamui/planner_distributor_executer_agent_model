# Phase 1 Brief: Literature Gap + RQs for Approval

**Project:** Adaptive Task Decomposition and Context-Aware Distribution in Hierarchical LLM-Based Multi-Agent Systems  
**Date:** 2026-12-14  
**Your decision needed:** Approve / edit the research questions below

---

## Verdict

The architecture (Planner → Distributor → Executors) is sound, but the **publishable gap is not hierarchy itself**. Hierarchy, planning, and even agent routing are crowded. The open niche is the Distributor’s **joint decision**:

1. **Who** should execute a subtask  
2. **What context** that executor should receive  

Most prior work optimizes (1) or folds both into the Planner. Surveys explicitly call **context alignment** across overall / local / peer contexts an open problem.

---

## What the literature already covers well

- Role/SOP multi-agent systems: MetaGPT, ChatDev, CAMEL, AutoGen  
- Dynamic teams / networks: AgentVerse, DyLAN, MegaAgent, ReDel  
- Hierarchical stacks: HALO (plan → role-design → execute), InfiAgent (pyramid routing)  
- Planner–Executor split: D-CIPHER (planner delegates; fresh executor contexts)  
- Routing for cost/quality or progress: RouteLLM, ProgRouter, Symphony-Coord  

Full survey: `research/literature/survey.md`  
Problem formalization: `research/literature/problem_definition.md`

---

## Gap (defensible one-liner)

> Hierarchical LLM-MAS research under-specifies the middle layer that jointly chooses an executor **and** the information package that executor needs.

### Closest priors you must position against

Updated after Connected Papers (HALO + BMAR graphs) + Citation Tree (MetaGPT) novelty check, 2026-12-14. Full notes: `research/literature/notes/closest_priors.md`.

| Prior                      | Close because… | Still leaves room because… |
|----------------------------|----------------|----------------------------|
| **BMAR (2025)**            | Adaptive role assignment + claim–evidence compression under budget | Compresses peer messages; not hierarchical context-*package* design |
| **GRADE (2026)**           | Gates agent selection, hierarchy depth, and when to communicate | Communication on/off + depth ≠ minimal-sufficient payload composition |
| **Competence-Aware Orchestration (2026)** | Adapts role activation + communication graph to backbone competence | Topology/WHO, not WHAT context each executor receives |
| **CB-Orchestrator (2026)** | Contextual-bandit workflow optimization | Workflow routing family; no joint context packaging |
| HALO                       | 3-level hierarchy | Mid-layer instantiates roles; not context-aware distribution over a pool |
| Symphony-Coord             | Adaptive executor routing | Optimizes WHO; context is selection feature, not payload |
| D-CIPHER                   | Planner–Executor + clean contexts | Planner owns delegation; no separate Distributor science |
| RouteLLM / ProgRouter      | Strong routing under budgets | Model-centric; fixed/assumed query payload |
| Guo et al. 2024 open problems | Names context alignment gap | Problem statement, not a solution |

**Positioning one-liner:** BMAR/GRADE improve *whom* to call and *how cheaply* agents talk; we study *what information package* a Distributor should send with each assignment.

---

## Candidate RQs (please approve)

**RQ1.** How can a Distributor formally represent and estimate the joint decision of (a) executor selection and (b) context provisioning for a given subtask?

**RQ2.** Does context-aware distribution improve task success and cost-efficiency over executor-only routing with fixed context policies?

**RQ3.** What signals (capability match, dependency graph, uncertainty, prior outcomes, token budget) most determine Distributor decision quality?

**RQ4.** How should the Distributor adaptively re-route or re-package context when Executors fail/partially succeed or the Planner revises the subtask graph?

**Recommended package for first paper/chapter:** RQ1–RQ3, plus RQ4 if you want the word “Adaptive” in the title to be empirically earned.

Details + approval checkboxes: `research/literature/candidate_RQs.md`

---

## Suggested title note

Working title is fine for now. Scientifically, the center of mass is **context-aware distribution**, not decomposition. A sharper later title could be:

> *Context-Aware Task Distribution in Hierarchical LLM Multi-Agent Systems*

---

## What I need from you

Reply with:

1. **RQ decisions** — keep / edit / drop for RQ1–RQ4  
2. **Title preference** — keep working title vs sharpen toward distribution  
3. **Preferred eval domains** — e.g. coding, tool-use, QA, web agents  
4. Optional: any domains or priors you already care about that I should weight higher

After that, Phase 2 will lock baselines, metrics, and a minimal Distributor prototype — still before heavy experiments.
