# My research plan

I do one step at a time, in order. I tick a box only when I did it myself and can explain it without notes.

**Current step: 1**

## Step 1. Understand the idea
- [ ] Read `research/guides/beginner_guide.md`, sections 1–3
- [ ] Look up: LLM, prompt, token, context window, agent, tool use
- [ ] Draw Planner → Distributor → Executor on paper
- [ ] Write 5 sentences in my own words: what the Distributor decides, and why it matters

**Done when:** I can explain the idea to a friend in 2 minutes.

## Step 2. Read the main papers
For each paper, write half a page: problem, method, result, weakness, link to my idea.
- [ ] ReAct (arXiv 2210.03629): a single agent
- [ ] D-CIPHER (2502.10931): planner and executors
- [ ] AppWorld (2407.18901): the benchmark
- [ ] AOrchestra (2602.03786): closest to my idea
- [ ] What Do Additional Agents Buy? (2612.28759): evidence against my idea
- [ ] What Survives Preregistered Testing in Multi-Agent Handoffs? (2612.04274): evidence against my idea

**Done when:** I can say what AOrchestra already did and what is still open.

## Step 3. Fix my research question
- [ ] Read RQ1–RQ4 in `research/plan.md`, Step 1
- [ ] Choose one main question and rewrite it in my own words
- [ ] Write one hypothesis: what I expect, and what result would prove me wrong
- [ ] **Meet my supervisor.** Show the idea, the gap, the question and the hypothesis

**Done when:** my supervisor agrees with the question.

## Step 4. Set up my computer environment
- [ ] Learn the basics: terminal, conda, git, `nvidia-smi`
- [ ] Create my own conda environment and `requirements.txt`
- [ ] Write a 5-line Python program and run it
- [ ] Make my first git commit

**Done when:** I can explain what a conda environment is and why I need one.

## Step 5. Write my first LLM program
- [ ] Load a small model and get one answer to one question
- [ ] Count input and output tokens
- [ ] Change the temperature and note what happens

**Done when:** I can explain every line of my program.

## Step 6. Write a simple ReAct agent
- [ ] Write one tool, such as a calculator
- [ ] Write the loop: thought → action → observation
- [ ] Read the action from the model's text
- [ ] Add a step limit and save each run to a file
- [ ] Write 2–3 small tests

**Done when:** my agent solves 3 easy tasks and I can explain one failure.

## Step 7. Use the AppWorld benchmark
- [ ] Follow the AppWorld part of `research/guides/environment_setup.md` and understand each command
- [ ] Solve one `train` task by hand
- [ ] Connect my agent to AppWorld and run 5 `train` tasks
- [ ] Choose a stronger model with my supervisor, then run all of `dev`
- [ ] Never look at individual test tasks

**Done when:** I have my first real score, and I trust it.

## Step 8. Write the baselines
- [ ] Planner → Executor, with task text only
- [ ] Planner → Executor, with all information
- [ ] Planner → Executor, with a summary
- [ ] Compare them with my single agent on `dev`: success and tokens

**Done when:** I have one results table. **Meet my supervisor.**

## Step 9. Check that the problem is real
- [ ] Keep the plans the same; change only the executor and the context
- [ ] Read the failures and label each cause
- [ ] Decide with my supervisor: continue, change the question, or report a negative result

**Done when:** I have evidence for the decision.

## Step 10. Build my Distributor
- [ ] Write the simplest version first
- [ ] Compare it with the baselines on `dev`
- [ ] Remove one part at a time to see what matters

**Done when:** I know if it helps, and why.

## Step 11. Final experiments
- [ ] Write down the hypotheses and measurements before opening the test sets
- [ ] Run every system with 3 seeds
- [ ] Do the statistics and report all results, good or bad

## Step 12. Write the paper
- [ ] Order: method → experiments → related work → introduction → abstract
- [ ] Check every citation in the original paper
- [ ] Ask my supervisor about the rules for disclosing AI help

## Every week
- [ ] Add one line to `research-log.md`: what I did, what I learned, what is blocked
- [ ] Commit my work
