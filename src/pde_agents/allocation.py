"""WHO allocation policies for early baselines.

These do not yet implement context packaging. The Distributor combines a WHO
policy with a WHAT context policy.
"""

from __future__ import annotations

import random
from collections.abc import Sequence

import numpy as np
from scipy.optimize import linear_sum_assignment

from pde_agents.schemas import ExecutorProfile, Subtask


def capability_score(subtask: Subtask, executor: ExecutorProfile) -> float:
    need = set(c.lower() for c in subtask.required_capabilities)
    have = set(c.lower() for c in executor.capabilities)
    if not need:
        return 0.0
    return len(need & have) / len(need)


def allocate_random(subtask: Subtask, executors: Sequence[ExecutorProfile], rng: random.Random) -> str:
    if not executors:
        raise ValueError("No executors available")
    return rng.choice(list(executors)).id


def allocate_round_robin(
    executors: Sequence[ExecutorProfile],
    step: int,
) -> str:
    if not executors:
        raise ValueError("No executors available")
    return executors[step % len(executors)].id


def allocate_capability_aware(subtask: Subtask, executors: Sequence[ExecutorProfile]) -> str:
    if not executors:
        raise ValueError("No executors available")
    ranked = sorted(
        executors,
        key=lambda e: (capability_score(subtask, e), e.id),
        reverse=True,
    )
    return ranked[0].id


def allocate_hungarian(
    subtasks: Sequence[Subtask],
    executors: Sequence[ExecutorProfile],
    cost: np.ndarray | None = None,
) -> dict[str, str]:
    """Oracle assignment on small instances.

    If cost is omitted, cost_ij = 1 - capability_score(task_i, executor_j).
    If there are more tasks than executors, tasks are padded by repeating executors
    in the matrix only as a demonstration; real experiments should batch equal n
    or use a documented padding rule.
    """
    n_t = len(subtasks)
    n_e = len(executors)
    if n_t == 0 or n_e == 0:
        return {}

    if cost is None:
        cost = np.zeros((n_t, n_e), dtype=float)
        for i, task in enumerate(subtasks):
            for j, exe in enumerate(executors):
                cost[i, j] = 1.0 - capability_score(task, exe)

    # Pad to square if needed so a rectangular instance still yields a matching.
    n = max(n_t, n_e)
    padded = np.full((n, n), fill_value=1.0, dtype=float)
    padded[:n_t, :n_e] = cost
    row_ind, col_ind = linear_sum_assignment(padded)
    mapping: dict[str, str] = {}
    for r, c in zip(row_ind, col_ind):
        if r < n_t and c < n_e:
            mapping[subtasks[r].id] = executors[c].id
    # Tasks left unassigned (more tasks than executors) fall back to best capability.
    for task in subtasks:
        if task.id not in mapping:
            mapping[task.id] = allocate_capability_aware(task, executors)
    return mapping
