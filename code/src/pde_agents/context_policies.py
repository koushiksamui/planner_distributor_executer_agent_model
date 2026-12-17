"""WHAT context packaging policies (placeholders for later experiments)."""

from __future__ import annotations

from pde_agents.schemas import ContextPackage, Subtask


def context_full_dump(
    subtask: Subtask,
    goal: str,
    history: list[str],
    dependency_outputs: dict[str, str],
) -> ContextPackage:
    return ContextPackage(
        goal_slice=goal,
        subtask_text=subtask.description,
        dependency_outputs=dependency_outputs,
        memory_slices=list(history),
    )


def context_task_only(subtask: Subtask) -> ContextPackage:
    return ContextPackage(subtask_text=subtask.description)


def context_summary(
    subtask: Subtask,
    goal: str,
    dependency_outputs: dict[str, str],
    max_chars: int = 400,
) -> ContextPackage:
    summarized = {
        k: (v if len(v) <= max_chars else v[: max_chars - 3] + "...")
        for k, v in dependency_outputs.items()
    }
    return ContextPackage(
        goal_slice=goal[:max_chars],
        subtask_text=subtask.description,
        dependency_outputs=summarized,
    )


def context_proposed_package(
    subtask: Subtask,
    goal: str,
    dependency_outputs: dict[str, str],
    constraints: list[str] | None = None,
) -> ContextPackage:
    """Starter version of C4: keep goal slice + needed dependency outputs only."""
    needed = {dep: dependency_outputs[dep] for dep in subtask.depends_on if dep in dependency_outputs}
    return ContextPackage(
        goal_slice=goal,
        subtask_text=subtask.description,
        dependency_outputs=needed,
        constraints=constraints or [],
    )
