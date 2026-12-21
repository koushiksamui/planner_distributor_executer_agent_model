"""Optional AppWorld adapter for the shared experiment benchmark.

Install separately when ready:

    pip install appworld
    appworld install
    appworld download data

Older PyPI pins can conflict with Pydantic v2. Prefer a recent AppWorld build
compatible with this environment before enabling the adapter in configs.
"""

from __future__ import annotations

from typing import Any

from pde_agents.envs.base import StepResult


class AppWorldEnvironment:
    """Thin wrapper around AppWorld's World.execute code interface."""

    name = "appworld"

    def __init__(self, experiment_name: str = "pde_react_s0") -> None:
        try:
            from appworld import AppWorld  # type: ignore
        except ImportError as exc:  # pragma: no cover - optional dependency
            raise ImportError(
                "AppWorld is not installed. Use env=mini_tools for the first "
                "baseline, or install AppWorld when the dependency set is ready."
            ) from exc
        self._AppWorld = AppWorld
        self.experiment_name = experiment_name
        self.world = None
        self.task_id: str | None = None
        self.steps = 0
        self.max_steps = 40

    def reset(self, task: dict[str, Any]) -> str:
        task_id = task.get("task_id") or task.get("id")
        if not task_id:
            raise ValueError("AppWorld task requires task_id")
        self.task_id = str(task_id)
        self.max_steps = int(task.get("max_steps", 40))
        self.steps = 0
        if self.world is not None:
            self.world.close()
        self.world = self._AppWorld(
            task_id=self.task_id,
            experiment_name=self.experiment_name,
        )
        instruction = getattr(self.world, "task", None)
        text = getattr(instruction, "instruction", None) or str(task.get("goal", self.task_id))
        return (
            f"Task: {text}\n"
            "Generate Python code that uses AppWorld APIs. "
            "The environment will execute your code and return the observation."
        )

    def tool_docs(self) -> str:
        return (
            "Environment: AppWorld.\n"
            "Respond with a Thought and then an Action that is a Python code block "
            "calling AppWorld APIs. Call apis.supervisor.complete_task(...) when done.\n"
        )

    def step(self, action: str) -> StepResult:
        if self.world is None:
            raise RuntimeError("Call reset() before step()")
        self.steps += 1
        code = self._extract_code(action)
        observation = self.world.execute(code)
        done = False
        success = False
        info: dict[str, Any] = {}
        # AppWorld marks completion via complete_task; expose best-effort flags.
        if hasattr(self.world, "task_completed"):
            done = bool(self.world.task_completed())
        if hasattr(self.world, "evaluate"):
            try:
                tracker = self.world.evaluate()
                success = bool(getattr(tracker, "success", False) or getattr(tracker, "passes", False))
                info["eval"] = str(tracker)
                done = done or success
            except Exception as exc:  # noqa: BLE001
                info["eval_error"] = str(exc)
        if self.steps >= self.max_steps and not done:
            done = True
            info["reason"] = "max_steps"
        return StepResult(
            observation=str(observation),
            done=done,
            success=success,
            reward=1.0 if success else 0.0,
            info=info,
        )

    @staticmethod
    def _extract_code(action: str) -> str:
        text = action.strip()
        if "```" in text:
            parts = text.split("```")
            for part in parts[1::2]:
                body = part.strip()
                if body.startswith("python"):
                    body = body[len("python") :].lstrip()
                return body
        # fall back to whole action after Action:
        if "Action:" in text:
            return text.split("Action:", 1)[1].strip()
        return text

    def close(self) -> None:
        if self.world is not None:
            self.world.close()
            self.world = None
