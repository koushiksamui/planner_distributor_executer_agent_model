# Beginner Guide: Research Questions, Hypotheses, Papers, How to Tackle

**For:** someone new to research  
**Project:** Planner → Distributor → Executors (focus = Distributor)

---

## 1. What is a Research Question (RQ)?

An **RQ** is the *question you are trying to answer* in your thesis/paper.

Good RQs are:
- **Specific** (not “how to make multi-agent better?”)
- **Answerable** with theory, design, and/or experiments
- **Connected to a gap** in existing papers

**Example from everyday life**
- Bad: “How can students study better?”
- Good: “Does studying with spaced flashcards improve exam scores more than rereading notes for first-year CS students?”

**Your project RQs** ask about the Distributor:
- Can we formally define its decision?
- Does smarter context+routing help?
- Which signals matter?
- Can it adapt after failure?

---

## 2. What is a Hypothesis?

A **hypothesis** is a *testable guess* about the answer to an RQ.

| | Research Question | Hypothesis |
|---|-------------------|------------|
| Form | Question | Statement you can support or refute |
| Example | Does coffee improve coding speed? | “250ml coffee increases lines coded/hour by ≥10% vs water.” |
| Outcome | Guides what to study | Confirmed / rejected / mixed after experiments |

**Rule of thumb**
- RQ = *what we ask*
- Hypothesis = *what we predict*
- Experiment = *how we check the prediction*
- Paper contribution = *what we learned + why it matters*

You can have:
- **1 RQ → several hypotheses**
- or **1 main hypothesis per RQ** (simpler for beginners — recommended)

---

## 3. Your RQs in simple English

| RQ | Simple meaning |
|----|----------------|
| **RQ1** | Can we clearly define what the Distributor decides? (pick agent + pick information) |
| **RQ2** | If we do that smartly, do tasks succeed more / cost less than dumb routing? |
| **RQ3** | Which ingredients of that decision actually matter? |
| **RQ4** | If something fails, should we change the agent, the context, or both? |

---

## 4. Draft Hypotheses (H1–H4)

These are **starting hypotheses**. You can edit them after you approve RQs.

### H1 (for RQ1) — Design hypothesis
**Statement:**  
A Distributor decision can be represented as \(\delta=(a,c)\) where \(a\) is the chosen Executor and \(c\) is a structured context package (goal slice, dependencies, constraints, memory, exemplars), and this representation is sufficient to implement comparable policies and ablations.

**How we would know we’re right**
- We can implement ≥3 policies under the same \(\delta\) interface
- Ablations can turn context components on/off cleanly

**Related “problem/method” papers**
- Guo et al. 2024 open problems (context alignment gap): arXiv:2402.03578  
- D-CIPHER (planner–executor context split): arXiv:2502.10931  
- HALO (hierarchical layers): arXiv:2505.13516  

---

### H2 (for RQ2) — Main performance hypothesis
**Statement:**  
A context-aware Distributor that jointly selects executor + context package will achieve **higher task success at equal or lower token cost** than executor-only routing with a fixed context policy (full history or fixed summary).

**Prediction (example operational form)**
- On benchmark X: Success↑ by ≥Y% absolute **or** same success with ≥Z% fewer tokens vs best routing-only baseline.

**Related papers (baselines / closest methods)**
- Symphony-Coord (adaptive WHO routing): arXiv:2602.00966  
- RouteLLM (model routing): arXiv:2406.18665  
- ProgRouter (progress-guided routing): arXiv:2608.25992  
- InfiAgent (pyramid routing): arXiv:2509.22502  

---

### H3 (for RQ3) — Mechanism hypothesis
**Statement:**  
Among Distributor signals, **dependency outputs + capability match** contribute more to success than raw conversation history length; adding uncertainty/prior-failure signals mainly reduces retries/cost rather than peak accuracy.

**How we test**
- Turn features/context parts on/off (ablation)
- Measure success, tokens, retries for each ablation

**Related papers**
- Symphony-Coord feature design (match / success / reliability)  
- Guo et al. 2024 (layered context alignment)  
- Context engineering / truncation practice in agent systems (D-CIPHER truncation & fresh executor contexts)

---

### H4 (for RQ4) — Adaptivity hypothesis
**Statement:**  
After an Executor failure or incomplete result, **jointly revising both routing and context** (re-route + re-package) outperforms (a) retry same agent/same context, and (b) re-route with the same context package.

**Related papers**
- MegaAgent / ReDel (dynamic hierarchy & re-delegation)  
- HALO (iterative plan updates from history)  
- ProgRouter (online adaptation using progress signals)

---

## 5. How research actually progresses (beginner roadmap)

```
Gap in papers
    ↓
Research Questions (what we ask)
    ↓
Hypotheses (what we predict)
    ↓
Method (system + baselines + metrics)
    ↓
Experiments (confirm / reject hypotheses)
    ↓
Write paper (claim + evidence + limits)
```

For **your** project, a realistic first-paper path:

1. **Freeze architecture:** Planner / Distributor / Executors  
2. **Implement simple baselines** (random, capability match + full context, match + summary)  
3. **Implement your Distributor** (even a prompt-based version is fine first)  
4. **Run on one domain** (coding or tool-use is easiest to score)  
5. **Ablate** context parts (RQ3)  
6. **Add failure cases** (RQ4) if time  

You do **not** need a perfect theory paper before coding a prototype. For beginners in LLM systems:  
**RQ1 light formalization → RQ2 prototype experiment → RQ3 ablations**.

---

## 6. How to tackle each RQ (practical)

### Tackle RQ1 (formalization)
**What you do**
- Define context package fields in JSON schema  
- Define Distributor API: `distribute(subtask, info_state, agent_pool) -> (agent_id, context_package)`  
- Write 1–2 pages in related-work style: “we separate planning from distribution”

**Done when**
- Another student could implement a different Distributor behind the same API

**Papers to read first**
1. Guo et al., Challenges and Open Problems (2024)  
2. HALO (2025)  
3. D-CIPHER (2025)

### Tackle RQ2 (does it work?)
**What you do**
- Pick 1 benchmark (start small: HumanEval-style coding, or a tool-use subset)  
- Fix Planner + Executors  
- Compare 4 Distributor policies  
- Report success + cost

**Done when**
- You can say: “context-aware beats routing-only under these conditions” (or honestly: it does not)

**Papers to copy evaluation style from**
1. Symphony-Coord  
2. RouteLLM  
3. HALO

### Tackle RQ3 (what matters?)
**What you do**
- From your best method, remove one signal/context part at a time  
- Plot which removal hurts most

**Done when**
- You can explain *why* your method works (not only that it works)

### Tackle RQ4 (adaptivity)
**What you do**
- Inject failures (wrong tool, empty result, noisy summary)  
- Compare retry strategies

**Done when**
- You show adaptation policy differences with numbers

---

## 7. Related “problem papers” vs “method papers”

As a beginner, sort reading into two piles:

### Problem / gap papers (why your topic exists)
| Paper | Why read |
|-------|----------|
| Guo et al. 2024, *LLM Multi-Agent Systems: Challenges and Open Problems* | Directly says context alignment is open |
| Guo et al. 2024 survey; Tran et al. 2025 collaboration survey | Map of the field |
| Communication-centric MAS surveys | Why information passing matters |

### Method / baseline papers (what you compare with)
| Paper | Use as |
|-------|--------|
| HALO | Hierarchical baseline / related architecture |
| D-CIPHER | Planner–Executor baseline idea |
| Symphony-Coord | Strong WHO-routing baseline |
| RouteLLM / ProgRouter | Routing evaluation ideas (cost/quality/progress) |
| MetaGPT / AutoGen / ChatDev | Classical multi-agent baselines (often weaker for your claim) |

**Reading order for a new researcher (2 weeks)**
1. Guo open problems (understand the gap)  
2. HALO + D-CIPHER (architecture intuition)  
3. Symphony-Coord + RouteLLM (how routing papers evaluate)  
4. Then skim MetaGPT/AutoGen for background  

---

## 8. Common beginner confusions

| Confusion | Clear version |
|-----------|---------------|
| “Is my idea already done?” | Hierarchy is done; **joint WHO+WHAT Distributor** is not established as a research object |
| “Do I need a huge novel algorithm first?” | No. Start with a clear interface + strong baselines + honest ablations |
| “Hypothesis must always be correct” | No. Rejecting a hypothesis is still research progress if the test is fair |
| “RQ and hypothesis are the same” | RQ asks; hypothesis predicts |
| “I must solve all RQs at once” | First paper can be RQ1+RQ2 (+ light RQ3) |

---

## 9. Tiny example of a full chain

- **Gap:** systems pick an agent but dump full chat history.  
- **RQ2:** Does selecting a smaller, relevant context help?  
- **H2:** Yes — same/better success with fewer tokens.  
- **Experiment:** coding tasks; fix planner/executors; compare full-context vs selected-context.  
- **Result:** e.g. +4% success, −30% tokens → support H2.  
- **Or:** no gain → revise hypothesis (maybe only dependency outputs matter → feeds RQ3).

---

## 10. What you should decide next

Reply in plain words, for example:

1. “I understand; keep RQ1–RQ3 for first paper, defer RQ4.”  
2. Preferred domain: coding / tool-use / other.  
3. Any hypothesis wording you dislike.

Then we can turn **one approved RQ** into a concrete mini-experiment plan (dataset, baselines, metric table) step by step.
