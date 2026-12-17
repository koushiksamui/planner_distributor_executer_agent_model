from __future__ import annotations

import random
from collections.abc import Sequence

from pde_agents.allocation import (
    allocate_capability_aware,
    allocate_hungarian,
    allocate_random,
    allocate_round_robin,
)
from pde_agents.context_policies import (
    context_full_dump,
    context_proposed_package,
    context_summary,
    context_task_only,
)
from pde_agents.schemas import DistributionDecision, ExecutorProfile, Subtask


class Distributor:
    """Research focus: decide WHO runs a subtask and WHAT context they receive."""

    def __init__(
        self,
        allocation_policy: str = "capability_aware",
        context_policy: str = "task_only",
        seed: int = 42,
    ):
        self.allocation_policy = allocation_policy
        self.context_policy = context_policy
        self.rng = random.Random(seed)
        self._rr_step = 0

    def distribute(
        self,
        subtask: Subtask,
        executors: Sequence[ExecutorProfile],
        *,
        goal: str = "",
        history: list[str] | None = None,
        dependency_outputs: dict[str, str] | None = None,
        constraints: list[str] | None = None,
        batch_subtasks: Sequence[Subtask] | None = None,
    ) -> DistributionDecision:
        history = history or []
        dependency_outputs = dependency_outputs or {}

        if self.allocation_policy == "random":
            executor_id = allocate_random(subtask, executors, self.rng)
        elif self.allocation_policy == "round_robin":
            executor_id = allocate_round_robin(executors, self._rr_step)
            self._rr_step += 1
        elif self.allocation_policy == "capability_unaware":
            # Placeholder: ignore capabilities; use round-robin as a simple unaware scheduler.
            executor_id = allocate_round_robin(executors, self._rr_step)
            self._rr_step += 1
        elif self.allocation_policy == "capability_aware":
            executor_id = allocate_capability_aware(subtask, executors)
        elif self.allocation_policy == "hungarian":
            mapping = allocate_hungarian(batch_subtasks or [subtask], executors)
            executor_id = mapping[subtask.id]
        else:
            raise ValueError(f"Unknown allocation policy: {self.allocation_policy}")

        context = self._build_context(
            subtask,
            goal=goal,
            history=history,
            dependency_outputs=dependency_outputs,
            constraints=constraints,
        )
        return DistributionDecision(
            executor_id=executor_id,
            context=context,
            allocation_policy=self.allocation_policy,
            context_policy=self.context_policy,
        )

    def _build_context(
        self,
        subtask: Subtask,
        *,
        goal: str,
        history: list[str],
        dependency_outputs: dict[str, str],
        constraints: list[str] | None,
    ):
        if self.context_policy == "full_dump":
            return context_full_dump(subtask, goal, history, dependency_outputs)
        if self.context_policy == "task_only":
            return context_task_only(subtask)
        if self.context_policy == "summary":
            return context_summary(subtask, goal, dependency_outputs)
        if self.context_policy == "proposed_package":
            return context_proposed_package(subtask, goal, dependency_outputs, constraints)
        raise ValueError(f"Unknown context policy: {self.context_policy}")
