# Candidate Research Questions

**Status:** checked 2026-12-21; all four kept with edits. Revised wording in `research/plan.md` (Step 1) approved by the author 2026-12-21. The text below is the original wording.  
**Date:** 2026-12-14  
**Focus:** Distributor decision-making in hierarchical LLM-MAS

Approve, edit, drop, or reorder these before experiment design.

---

## Primary Objective

Establish a researchable, defensible contribution around **context-aware distribution**: jointly selecting an Executor and provisioning its context in a Planner–Distributor–Executor hierarchy.

---

## Candidate RQs

### RQ1 — Formalization / Representation
**How can a Distributor formally represent and estimate the joint decision of (a) executor selection and (b) context provisioning for a given subtask?**

| Field | Content |
|-------|---------|
| Type | Conceptual + methodological |
| Why needed | Without a clear decision object \(\delta=(a,c)\), later experiments are engineering, not science |
| Expected output | Decision interface, context package schema, policy class (LLM / learned / hybrid) |
| Risk if skipped | Contribution collapses into “we built a router” |

**Approval options:** Keep / Keep-with-edits / Demote to background / Drop

---

### RQ2 — Effectiveness (Main Empirical Claim)
**Does context-aware distribution improve task success and cost-efficiency over executor-only routing with fixed context policies?**

| Field | Content |
|-------|---------|
| Type | Empirical |
| Why needed | Tests the central thesis against strongest practical baselines |
| Baselines | (i) capability routing + full context; (ii) capability routing + summary; (iii) planner-written task text only; (iv) random assignment |
| Metrics | Success/quality, tokens/cost, latency, retries |
| Risk if skipped | No headline result |

**Approval options:** Keep / Keep-with-edits / Demote / Drop

---

### RQ3 — Mechanism / Signal Importance
**What signals most determine Distributor decision quality: capability match, dependency structure, uncertainty, prior executor outcomes, and token budget?**

| Field | Content |
|-------|---------|
| Type | Ablation / mechanistic |
| Why needed | Explains *why* the method works; strengthens paper vs pure leaderboard gain |
| Method | Feature / context-component ablations; error analysis of mis-routes vs under/over-provisioning |
| Risk if skipped | Reviewers ask “what actually mattered?” |

**Approval options:** Keep / Keep-with-edits / Merge into RQ2 / Drop

---

### RQ4 — Adaptivity / Robustness
**How should the Distributor adaptively re-route or re-package context when Executors fail, return incomplete results, or when the Planner revises the subtask graph?**

| Field | Content |
|-------|---------|
| Type | Empirical + systems |
| Why needed | Static one-shot assignment is too weak for real hierarchical MAS; adaptivity is a natural “adaptive” claim in the title |
| Method | Failure-injection / partial-success scenarios; compare sticky vs re-route vs re-package vs joint revise |
| Risk if skipped | Title’s “Adaptive” is only weakly supported |

**Approval options:** Keep / Keep-with-edits / Defer to later chapter / Drop

---

## Optional Secondary RQs (not proposed for Phase-1 approval unless you want them)

### RQ-S1 (Planner coupling)
When should the Distributor request Planner re-decomposition instead of redistributing under a bad subtask graph?

### RQ-S2 (Theory-lite)
Can we define a practical proxy for *minimal sufficient context* that correlates with executor success without requiring human-labeled gold contexts?

### RQ-S3 (Heterogeneous models)
Does joint WHO+WHAT distribution remain beneficial when Executors are heterogeneous LLMs (strong/weak) rather than only heterogeneous roles/tools?

---

## Recommended RQ Package for a PhD Chapter / First Paper

**Recommended keep set:** RQ1 + RQ2 + RQ3  
**Recommended include if title keeps “Adaptive”:** RQ4  
**Defer:** RQ-S1–S3 unless bandwidth allows

### Two-sentence pitch (Framework 10 test)
Hierarchical LLM multi-agent systems currently struggle with assigning subtasks because they optimize *who* runs a step while treating *what information* that agent receives as an afterthought, which wastes tokens and causes preventable failures. We introduce a Distributor that jointly selects an Executor and constructs a context package, and we evaluate whether this context-aware distribution improves success and cost over routing-only baselines.

---

## Mapping RQs → Closest Priors (differentiation)

| RQ | Must outperform / differentiate from |
|----|--------------------------------------|
| RQ1 | Implicit delegation in D-CIPHER / ReDel; role instantiation in HALO |
| RQ2 | Symphony-Coord / InfiAgent routing; RouteLLM/ProgRouter-style selection with fixed payloads |
| RQ3 | Feature stories in bandit routers (match/success/reliability) — extend to **payload components** |
| RQ4 | Sticky assignment + retry-same-prompt; naive re-route with identical context |

---

## Approval Checklist (for you)

- [ ] RQ1 approved?
- [ ] RQ2 approved?
- [ ] RQ3 approved?
- [ ] RQ4 approved?
- [ ] Any wording edits?
- [ ] Should the working title stay, or shift toward “Context-Aware Distribution…”?
- [ ] Preferred first evaluation domains (coding / QA / tool-use / web agents / other)?

After approval, next phase is: lock evaluation protocol, baselines, proxy metrics, and a minimal Distributor prototype.
