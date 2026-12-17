from __future__ import annotations

from pde_agents.config import load_settings, load_yaml_config
from pde_agents.distributor import Distributor
from pde_agents.executor import Executor
from pde_agents.llm import LLMClient
from pde_agents.planner import Planner
from pde_agents.schemas import ExecutorProfile, ExecutorResult


def run_demo(goal: str = "Write a function that returns the nth Fibonacci number.") -> list[ExecutorResult]:
    settings = load_settings()
    cfg = load_yaml_config()
    llm = LLMClient(settings)
    planner = Planner(llm)
    executors = [ExecutorProfile(**item) for item in cfg["architecture"]["executors"]]
    distributor = Distributor(
        allocation_policy=cfg["distributor"]["allocation_policy"],
        context_policy=cfg["distributor"]["context_policy"],
        seed=settings.random_seed,
    )

    subtasks = planner.decompose(goal)
    results: list[ExecutorResult] = []
    outputs: dict[str, str] = {}
    history: list[str] = []
    worker_map = {p.id: Executor(p, llm) for p in executors}

    for task in subtasks:
        decision = distributor.distribute(
            task,
            executors,
            goal=goal,
            history=history,
            dependency_outputs=outputs,
            batch_subtasks=subtasks,
        )
        result = worker_map[decision.executor_id].run(task, decision.context)
        results.append(result)
        outputs[task.id] = result.output
        history.append(f"{task.id}:{decision.executor_id}:{result.output}")
    return results
