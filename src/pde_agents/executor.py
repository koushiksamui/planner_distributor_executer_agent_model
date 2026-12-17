from __future__ import annotations

import time

from pde_agents.llm import LLMClient
from pde_agents.schemas import ContextPackage, ExecutorProfile, ExecutorResult, Subtask


class Executor:
    def __init__(self, profile: ExecutorProfile, llm: LLMClient | None = None):
        self.profile = profile
        self.llm = llm or LLMClient()

    def run(self, subtask: Subtask, context: ContextPackage) -> ExecutorResult:
        prompt = (
            f"Role: {self.profile.role}\n"
            f"Subtask: {context.subtask_text or subtask.description}\n"
            f"Goal slice: {context.goal_slice}\n"
            f"Dependencies: {context.dependency_outputs}\n"
            f"Constraints: {context.constraints}\n"
        )
        t0 = time.perf_counter()
        resp = self.llm.complete(prompt, system=f"You are executor {self.profile.id}.")
        latency = time.perf_counter() - t0
        return ExecutorResult(
            executor_id=self.profile.id,
            subtask_id=subtask.id,
            success=True,
            output=resp.text,
            tokens_in=resp.tokens_in,
            tokens_out=resp.tokens_out,
            latency_s=latency,
        )
