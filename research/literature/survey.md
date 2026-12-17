# Literature Survey

**Project working title:** Adaptive Task Decomposition and Context-Aware Distribution in Hierarchical LLM-Based Multi-Agent Systems  
**Survey focus:** Hierarchical LLM multi-agent orchestration, with emphasis on the **Distributor** (executor selection + context provisioning)  
**Date:** 2026-12-14  
**Status:** Bootstrap synthesis for gap finding and RQ approval

---

## 1. Scope and Lens

This survey is organized around a three-role hierarchical architecture:

| Role | Responsibility in this project |
|------|--------------------------------|
| **Planner** | Understand the user task; decompose into subtasks / dependency structure |
| **Distributor** | For each subtask: choose an Executor **and** decide what information it needs |
| **Executors** | Execute assigned subtasks; return results (and optionally confidence / artifacts) |

The literature is read through one primary question:

> After a plan exists, **how** do systems decide *who* runs each subtask and *what context* they receive — and how principled is that decision?

We therefore distinguish three decision problems that are often conflated:

1. **Decomposition** — *what* subtasks exist and how they depend on each other  
2. **Assignment / routing** — *who* should execute a subtask  
3. **Context provisioning** — *what information* that executor should see

**Claim for this PhD track:** (2) and especially the joint (2)+(3) decision are under-specified relative to (1).

---

## 2. Landscape Map

```
LLM Multi-Agent Systems
├── Flat / conversational collaboration
│   ├── Role-playing (CAMEL)
│   ├── Multi-party chat (AutoGen)
│   └── Debate / voting ensembles (More Agents Is All You Need)
├── Workflow / SOP hierarchies
│   ├── Fixed SOPs (MetaGPT, ChatDev)
│   └── Recursive / dynamic hierarchy (ReDel, MegaAgent, InfiAgent, HALO)
├── Planner–Executor patterns
│   ├── Planner delegates directly (D-CIPHER)
│   └── Planner + mid-level role design (HALO)
└── Routing / selection layers
    ├── Model routers (RouteLLM, Capability Instruction Tuning, ProgRouter)
    ├── Agent routers (HuggingGPT model selection, InfiAgent routing, Symphony-Coord, Competence-Aware Orchestration, CB-Orchestrator)
    ├── WHO + communication efficiency (BMAR compression; GRADE gated comms)  ← highest novelty risk
    └── Context engineering (ad-hoc truncation/summary; sparse formal methods; our target gap)
```

---

## 3. Foundational Multi-Agent LLM Systems

### 3.1 Role-playing and conversation frameworks

| Paper | Year | Core idea | Relation to Distributor |
|-------|------|-----------|-------------------------|
| **CAMEL** (Li et al.) | 2023 | Inception prompting; role-playing agent pairs | No explicit distributor; roles fixed by prompt |
| **AutoGen** (Wu et al.) | 2023 | Multi-agent conversation programming | Topology/group chat encodes routing implicitly |
| **ChatDev** (Qian et al.) | 2023 | Chat chain for software waterfall phases | Phase handoffs are static; context = chat history |
| **MetaGPT** (Hong et al.) | 2023 | SOPs + structured artifacts between roles | Strong process structure; weak adaptive assignment |
| **AgentVerse** (Chen et al.) | 2023 | Dynamic expert recruitment + collaboration | Closer to assignment; context packaging not formalized |
| **DyLAN** (Liu et al.) | 2023 | Dynamic agent network / communication structure | Topology adaptation ≠ context provisioning |

**Takeaway:** Early systems prove that specialization and structured communication help, but **distribution is either hard-coded or emergent from chat**, not a measurable decision policy.

### 3.2 Planner-driven tool/model orchestration

| Paper | Year | Core idea | Relation to Distributor |
|-------|------|-----------|-------------------------|
| **HuggingGPT** (Shen et al.) | 2023 | LLM plans tasks and selects Hugging Face models | Classic *who* selection among tools/models; inputs mostly task description + prior outputs |
| **Small LLMs Are Weak Tool Learners** | 2024 | Multi-LLM agent collaboration for tools | Heterogeneous models; still limited context policy study |

**Takeaway:** Model/tool selection is an ancestor of executor selection, but usually assumes a **default input schema**, not adaptive information packaging.

---

## 4. Hierarchical and Large-Scale Agent Systems

### 4.1 Recursive / multi-level hierarchy

| Paper | Year | Architecture | Distribution mechanism | Gap vs our Distributor |
|-------|------|--------------|------------------------|------------------------|
| **ReDel** | 2024 | Recursive parent→child delegation toolkit | Parent LLM calls Delegate tools with task instructions | Task text chosen by planner-like parent; no separate context optimizer |
| **MegaAgent** | 2024 | Boss → admin → recruited groups; no fixed SOP | Hierarchical split + recruitment | Admin roles merge planning and staffing |
| **InfiAgent** | 2025 | Pyramid DAG; agent-as-tool; routing function; self-evolution | Intelligent task–agent matching | Routing exists, but joint context packaging under-specified |
| **HALO** | 2025 | High-level planner → mid-level role-design → low-level inference (+ MCTS workflows) | Instantiates specialized agents per subtask | Closest hierarchical stack; mid-layer **creates roles** more than **selects + provisions context** among a pool |

### 4.2 Planner–Executor systems

| Paper | Year | Pattern | Notes |
|-------|------|---------|-------|
| **D-CIPHER** | 2025 | Planner delegates to heterogeneous Executors; fresh executor histories; summaries return to Planner | Excellent isolation of executor context *for focus*, but **Planner owns both plan and delegate**. Context given to Executor ≈ task details from Planner, not a dedicated Distributor policy. Domain is offensive security / CTF (methodologically relevant; evaluation domain may not be). |
| **PEAR** (benchmark) | 2025 | Planner–Executor robustness benchmark | Useful future evaluation resource for planner–executor failure modes |

**Takeaway:** Separating plan-level cognition from execute-level cognition is established. Separating **distribution** as a third, scientifically studied module is not.

---

## 5. Routing, Selection, and Orchestration (Closest Prior Art)

This section is the most important for the PhD contribution.

### 5.1 Model routing (cost/quality)

| Paper | Year | Decision | Objective | Missing for us |
|-------|------|----------|-----------|----------------|
| **RouteLLM** (Ong et al.) | 2024 | Strong vs weak LLM | Quality–cost tradeoff from preference data | No hierarchical subtask graph; no role context packages |
| **Capability Instruction Tuning** | 2025 | Dynamic LLM routing via capability instructions | Capability-aware model choice | Still primarily model routing |
| **ProgRouter** | 2026 | Online progress-guided LLM selection under budgets | Maximize progress / quality under cost-time | Routes **models** across workflow steps; does not optimize **information content** sent to agents |

### 5.2 Agent routing / adaptive coordination

| Paper | Year | Decision | Mechanism | Missing for us |
|-------|------|----------|-----------|----------------|
| **Symphony-Coord** | 2026 | Executor selection as contextual bandit | Two-stage: candidate filter + LinUCB; features include match, prior success, reliability | Strong on **WHO**; context features used for *selection*, not as *payload design* for the chosen executor |
| **Competence-Aware Orchestration** | 2026 | Role activation + communication graph conditioned on backbone competence | Two-stage competence model → adapt how much to collaborate | Strong on **WHO + topology**; does not design executor **context packages** |
| **CB-Orchestrator** | 2026 | Adaptive workflow optimization | Contextual bandits | Workflow/policy routing; no joint WHAT packaging |
| **InfiAgent routing** | 2025 | Task–agent matching in pyramid | Agent-as-tool fan-out constraints | Matching ≠ minimal sufficient context |
| Production routers (AgentFlow, AG2 patterns, agent-mesh) | 2024–26 | Rules / classifiers / confidence gates | Engineering patterns | Not research formulations of context sufficiency |

### 5.3 WHO + communication efficiency (highest novelty risk)

Connected Papers graphs around HALO/BMAR (2026-12-14) surface a cluster that jointly optimizes assignment and cheaper communication. These are the strongest direct competitors.

| Paper | Year | Decision | Mechanism | Missing for us |
|-------|------|----------|-----------|----------------|
| **BMAR** (Budgeted Multi-Agent Routing) | 2025 | Role assignment + communication rounds under budget | Adaptive roles; claim–evidence compression; budget-aware routing | Compresses peer messages; not hierarchical Planner→Distributor **context packages** or sufficiency metrics |
| **GRADE** (*Route, Communicate, and Reason*) | 2026 | Agent selection + hierarchy depth + whether to communicate + pruning | Four learned gates; CoGRPO; Expert Registry | Gates communication/depth; does not compose minimal-sufficient payloads for Planner subtasks |

**Differentiation rule:** compression / gated communication ≠ context provisioning. We optimize *what structured information* an executor receives, not only *whether peers talk* or *how short messages are*.

### 5.4 Context as a first-class concern

Surveys and system papers repeatedly note that agents must align:

1. overall task context,  
2. local subtask context,  
3. peer/agent-provided context  

(Guo et al., *LLM Multi-Agent Systems: Challenges and Open Problems*, 2024).

In deployed systems, practical responses are:

- pass the full history,
- truncate oldest turns,
- summarize prior results,
- give the executor a “fresh” context with only the delegated task string (D-CIPHER style).

**What is rare:** a Distributor that *chooses* a structured context package (goal fragment, dependencies, artifacts, constraints, exemplars, memory slices) conditioned on the selected executor’s capabilities and the subtask’s uncertainty.

Context engineering notes for code assistants (2025) discuss tooling workflows, but do not formalize distributor policies for hierarchical MAS.

---

## 6. Collaboration and Communication Surveys (Open Problems)

| Survey | Year | Useful framing | Open problems relevant here |
|--------|------|----------------|-----------------------------|
| Guo et al., *LLM-based Multi-Agents: Survey* | 2024 | Planning, memory, profiling, communication, capabilities | Coordination and evaluation gaps |
| Guo et al., *Challenges and Open Problems* | 2024 | Global planning + single-agent decomposition under multi-agent context | **Context alignment unresolved** |
| Tran et al., *Collaboration Mechanisms* | 2025 | Actors, types, structures, strategies | Need better adaptive strategies beyond static roles |
| Communication-centric survey (*Beyond Self-Talk*) | 2025–26 | System-level vs internal communication | Efficiency, scalability, benchmarking |
| Agent interoperability protocols (MCP/ACP/A2A/ANP) | 2025 | Capability discovery and invocation | Specs exist; intelligent provisioning still open |

**Key quote-level finding (paraphrased from Guo et al. 2024 open problems):**  
Aligning layered contexts with decomposed tasks during multi-agent reasoning remains unresolved. External context can be incorporated, but principled alignment of overall / peer / local contexts is still an open challenge.

This is direct motivation for a **context-aware Distributor**.

---

## 7. Comparative Matrix (Distributor Lens)

| System     | Decomposes? | Selects executor/model? | Instantiates new roles? | Adaptive over time? | Explicit context packaging? | Separate Distributor module? |
|------------|-------------|-------------------------|-------------------------|---------------------|-----------------------------|------------------------------|
| MetaGPT    | SOP-based | Fixed roles | No | Low | Structured artifacts (partial)                                                 | No |
| AutoGen    | Optional | Via chat topology | Optional | Medium | History-based                                                    | No |
| HuggingGPT | Yes | Yes (models) | No | Low | Task + deps outputs                                                                 | No |
| AgentVerse | Yes | Recruitment | Yes | Medium | Limited                                                                          | No |
| ReDel      | Recursive | Parent chooses child task | Creates children | Medium | Task instruction                                | No |
| MegaAgent  | Multi-level | Recruitment | Yes | High | Ad-hoc                                                                     | No |
| HALO       | Yes | Via role-design | **Yes** | High (MCTS) | Role prompts                                                        | Mid-layer ≠ distributor |
| InfiAgent  | Yes | Routing function | Evolving DAG | High | Implicit                                                             | Partial (router only) |
| D-CIPHER   | Yes | Planner Delegate | Fresh executors | Medium | Task details + clean history                                    | No (planner owns it) |
| RouteLLM   | N/A | Model | No | Learned offline | Full query                                                                     | Router ≠ MAS distributor |
| Symphony-Coord | Via planners | **Yes (bandit)** | No | **High** | Features for selection, not payload                           | Router-like |
| ProgRouter | Workflow steps | LLM per step | No | **High** | Progress state features                                             | Router-like |
| Competence-Aware Orch. | Via roles | **Yes (competence)** | Activates roles | **High** | Topology edges, not packages                                      | Partial |
| CB-Orchestrator | Workflow | Bandit workflow | No | **High** | Workflow policy                                                     | Router-like |
| BMAR | Implicit | **Yes (roles)** | Adaptive roles | **High** | Claim–evidence **compression**                                      | Partial (WHO+comms) |
| GRADE | Hierarchical gates | **Yes** | Expert registry | **High** | Gated communication / depth                                         | Partial (WHO+comms) |
| **This project (proposed)** | Planner | Distributor | Optional pool | Planned | **Yes (joint WHO+WHAT packages)**                    | **Yes** |

---

## 8. Synthesis: What Is Known vs Missing

### Known (do not claim as novelty)

- Hierarchical / role-specialized LLM agents improve complex tasks.
- Planner–Executor separation helps context focus and scalability.
- Learned routers can trade quality vs cost when selecting models.
- Dynamic team formation and communication topology matter.
- Truncation/summarization are practical necessities under context limits.
- Joint **WHO + cheaper communication** (BMAR compression; GRADE gates; competence-aware topology) is already active.

### Missing (candidate contribution space)

1. **First-class Distributor** with clear interface between Planner outputs and Executor inputs.  
2. **Joint decision** of executor identity and **context package composition** (not selection alone, and not only compression/gating).  
3. **Operational definition / metrics** for *minimal sufficient context* for a subtask–executor pair.  
4. **Ablation-friendly evaluation** that freezes Planner/Executor policies and varies only Distributor policy.  
5. **Adaptive redistribution** after failure/partial success that revises both routing and context, not only “try another agent with same prompt.”

### Closest competitors (must position against)

**Tier A (highest risk — from Connected Papers novelty check):**  
1. **BMAR** — adaptive roles + claim–evidence compression under budget.  
2. **GRADE** — gated agent/depth/communication in a hierarchy.  
3. **Competence-Aware Orchestration** — competence-conditioned roles + communication graph.  
4. **CB-Orchestrator** — contextual-bandit workflow optimization.

**Tier B:**  
5. **HALO** — hierarchical stack; mid-layer instantiates agents.  
6. **Symphony-Coord** — adaptive executor routing.  
7. **D-CIPHER** — planner–executor with deliberate context isolation.  
8. **ProgRouter / RouteLLM** — strong routing under budgets, but model-centric.  
9. **Guo et al. open problems** — conceptual warrant for context alignment work.

Detailed differentiation notes: `research/literature/notes/closest_priors.md`.

---

## 9. Implications for This Project

Recommended scientific positioning:

> Existing hierarchical LLM-MAS research emphasizes **how to decompose** and **whom to assign**. Adjacent work (BMAR, GRADE) further reduces communication cost via compression or gating. We study the missing middle: a **Distributor** that jointly selects an Executor and constructs a **context package** that is sufficient for execution but not wasteful, and that can adapt when execution feedback reveals mis-assignment or under/over-provisioning.

This keeps the working title honest:

- *Adaptive Task Decomposition* — present in architecture (Planner), but not the main scientific object.  
- *Context-Aware Distribution* — main scientific object (Distributor).  
- *Hierarchical LLM-Based Multi-Agent Systems* — setting.

If needed later, the title can be sharpened to emphasize distribution/context, e.g.  
“Context-Aware Task Distribution in Hierarchical LLM Multi-Agent Systems.”

---

## 10. Key References (working set)

1. Li et al., 2023. CAMEL. arXiv:2303.17760  
2. Shen et al., 2023. HuggingGPT. arXiv:2303.17580  
3. Qian et al., 2023. ChatDev. arXiv:2307.07924  
4. Hong et al., 2023. MetaGPT. arXiv:2308.00352  
5. Wu et al., 2023. AutoGen. arXiv:2308.08155  
6. Chen et al., 2023. AgentVerse. arXiv:2308.10848  
7. Liu et al., 2023. DyLAN. arXiv:2310.02170  
8. Guo et al., 2024. LLM Multi-Agent Systems: Challenges and Open Problems. arXiv:2402.03578  
9. Guo et al., 2024. LLM-based Multi-Agents: A Survey. arXiv:2402.01680  
10. Ong et al., 2024. RouteLLM. arXiv:2406.18665  
11. Zhu et al., 2024. ReDel. arXiv:2408.02248  
12. Wang et al., 2024. MegaAgent. arXiv:2408.09955  
13. Tran et al., 2025. Multi-Agent Collaboration Mechanisms. arXiv:2501.06322  
14. Ushio et al., 2025. D-CIPHER. arXiv:2502.10931  
15. Fang / Hou et al., 2025. HALO. arXiv:2505.13516  
16. InfiAgent, 2025. arXiv:2509.22502  
17. Yang et al., 2025. BMAR (Budgeted Multi-Agent Routing). DOI:10.1109/ECCST68196.2025.11441200  
18. Symphony-Coord, 2026. arXiv:2602.00966  
19. Ghosh & Chakraborty, 2026. GRADE / Route, Communicate, and Reason. arXiv:2607.10836  
20. ProgRouter, 2026. arXiv:2608.25992  
21. Wang et al., 2026. Competence-Aware Orchestration. arXiv:2610.13144  
22. Sun et al., 2026. CB-Orchestrator (contextual-bandit workflow optimization).  

Raw search dumps: `research/literature/arxiv_search_raw.json`, `research/literature/key_papers_meta.json`.  
Must-cite differentiation notes: `research/literature/notes/closest_priors.md`.
