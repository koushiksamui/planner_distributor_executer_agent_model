from __future__ import annotations

from pde_agents.llm import LLMClient
from pde_agents.schemas import Subtask


class Planner:
    """Decomposes a user goal into subtasks.

    First version is a deterministic stub so environment setup does not depend
    on a paid API. Replace `decompose` with an LLM planner after the smoke test.
    """

    def __init__(self, llm: LLMClient | None = None):
        self.llm = llm or LLMClient()

    def decompose(self, goal: str) -> list[Subtask]:
        _ = self.llm.complete(f"Decompose this task: {goal}", system="You are a Planner.")
        return [
            Subtask(
                id="t1",
                description="Identify required inputs and constraints",
                required_capabilities=["logic", "planning"],
            ),
            Subtask(
                id="t2",
                description="Implement or compute the core solution",
                required_capabilities=["python"],
                depends_on=["t1"],
            ),
            Subtask(
                id="t3",
                description="Write a short explanation of the result",
                required_capabilities=["explain", "summarize"],
                depends_on=["t2"],
            ),
        ]
