# Problem Definition

**Date:** 2026-12-14  
**Phase:** Literature review → gap → research questions (pending approval)

---

## 1. Motivating Setting

Complex tasks for LLM agents (software workflows, research assistance, multi-tool reasoning, enterprise processes) are increasingly solved by **multi-agent systems**. A recurring architecture is hierarchical:

1. A **Planner** decomposes a goal into subtasks.  
2. Some mechanism assigns those subtasks to specialized workers.  
3. **Executors** perform the work and return results that feed later planning.

Empirically, failures are often not “the LLM cannot solve the atomic skill,” but:

- the wrong specialist was chosen,
- the right specialist received incomplete context,
- or the specialist received so much irrelevant context that attention/noise degraded performance and cost exploded.

The second and third failure modes are especially under-studied as a **decision problem**.

---

## 2. System Model (Initial Architecture)

We study a hierarchical LLM-based multi-agent system with three roles:

### Planner Agent
- Input: user goal / environment state  
- Output: structured subtask graph \(G = (V, E)\) where nodes are subtasks and edges are dependencies / information-flow requirements  
- May revise \(G\) after feedback

### Distributor Agent *(research focus)*
For each ready subtask \(v \in V\), the Distributor outputs a distribution decision:

\[
\delta(v) = (a_v, c_v)
\]

where:

- \(a_v \in \mathcal{A}\) is the selected **Executor** from a pool (or a refusal / defer action),
- \(c_v \in \mathcal{C}\) is a **context package** drawn from available information sources.

### Executor Agents
- Input: \((v, c_v)\)  
- Output: result \(r_v\) (answer, artifact, tool traces, confidence / failure signal)

### Available information sources for \(c_v\) (illustrative)
- Global goal summary  
- Subtask specification from Planner  
- Dependency outputs \(\{r_u : (u \rightarrow v) \in E\}\)  
- Shared memory / retrieval hits  
- Constraints, schemas, evaluation rubrics  
- Few-shot exemplars / tool manuals  
- Prior failed attempts for \(v\)

The Distributor must choose not only an agent, but a **subset / transformation** of these sources.

---

## 3. Core Problem Statement

**Problem (Context-Aware Distribution):**  
Given a subtask \(v\), an executor pool \(\mathcal{A}\), and an information state \(I\), compute a distribution decision \(\delta(v)=(a_v,c_v)\) that maximizes expected downstream task utility subject to resource constraints.

Utility may include:
- final task success / quality,
- token or dollar cost,
- latency,
- robustness to executor failure,
- information leakage / oversharing (optional safety constraint).

Formally (conceptual):

\[
\max_{\delta} \; \mathbb{E}\big[U(\text{final outcome})\big]
\quad
\text{s.t.}
\quad
\mathrm{Cost}(\delta) \le B,\;
\mathrm{Latency}(\delta) \le L
\]

where \(\delta\) ranges over policies that map \((v,I,\mathcal{A})\) to \((a,c)\).

---

## 4. Why This Is Not Solved by Existing Work

| Existing approach | What it optimizes | Why insufficient |
|-------------------|-------------------|------------------|
| Fixed SOP / role pipelines (MetaGPT, ChatDev) | Process regularity | Little adaptive WHO/WHAT |
| Planner-only delegation (D-CIPHER-like) | Plan quality + task text | Planner overloaded; context policy implicit |
| Role instantiation (HALO mid-layer) | Create a specialist | Different from selecting/provisioning among known executors |
| Model routers (RouteLLM, ProgRouter) | Which LLM | Usually assumes fixed prompt/query payload |
| Agent routers (Symphony-Coord) | Which agent | Uses context as *features for selection*, not as *payload design* |
| Truncation / summarization heuristics | Fit context window | Not conditioned on executor capability or subtask uncertainty |

**Gap statement (one sentence):**  
Current hierarchical LLM-MAS research under-specifies the middle-layer decision that jointly chooses an executor and the information that executor should receive.

---

## 5. Research Tension (Why It Is Interesting)

There is a fundamental tension:

- **Over-provisioning context** → higher cost, distraction, possible contradictions, privacy leakage  
- **Under-provisioning context** → executor failure even if capability match is perfect  
- **Best executor with poor context** can lose to a weaker executor with the right context  

Therefore executor selection and context packaging are **coupled**. Studying them separately can miss the true optimum.

Secondary tension:

- **Static distribution** is cheap and simple  
- **Adaptive redistribution** (re-route / re-package after feedback) is necessary for robustness but hard to evaluate and control

---

## 6. Boundary of the Thesis Contribution

### In scope
- Distributor decision formalization (WHO + WHAT)
- Policies for context-aware distribution (LLM judge, learned router, hybrid)
- Metrics and ablations isolating Distributor quality
- Adaptive re-distribution under failure / plan revision
- Benchmarks where context sufficiency can be manipulated

### Out of scope (initially)
- Inventing a brand-new Planner paradigm as the main claim
- Training foundation LLMs from scratch
- Pure protocol design (MCP/A2A) without decision-making contribution
- Domain-specific offensive security systems as the primary evaluation story

Planner and Executors remain in the architecture because the Distributor is only meaningful **between** them, but they are treated as controlled modules in the scientific claim.

---

## 7. Evaluation Philosophy (preview; finalize after RQ approval)

To attribute gains to the Distributor:

1. **Freeze** Planner policy and Executor pool/prompts across compared methods.  
2. Vary Distributor policy along two axes (see `research/literature/experiment_design_allocation.md`):  
   - **WHO:** random → round-robin → capability-unaware → capability-aware → Hungarian oracle (small controlled)  
   - **WHAT:** full dump / task-only / summary / proposed context package  
3. Report: task success, cost (tokens/$), latency, retries, regret vs Hungarian (where applicable), and a **context efficiency** proxy (e.g., tokens in \(c_v\) vs success; ablation of context components).

---

## 8. Working Title Check

**Adaptive Task Decomposition and Context-Aware Distribution in Hierarchical LLM-Based Multi-Agent Systems**

- Accurate as a system title.  
- Scientific center of mass should be **Context-Aware Distribution**.  
- “Adaptive Task Decomposition” can remain as architectural capability / secondary RQ, or be de-emphasized in the final title after experiments.

---

## 9. Success Criteria for Phase 1

Phase 1 is complete when:

1. Literature landscape is documented (`survey.md`)  
2. Problem is crisply defined (this document)  
3. Gaps are explicit and defensible against closest priors  
4. Candidate RQs are written for human approval  
5. Human approves / revises RQs before experiment design
