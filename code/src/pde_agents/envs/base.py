from __future__ import annotations

from dataclasses import dataclass, field
from typing import Any, Protocol


@dataclass
class StepResult:
    observation: str
    done: bool = False
    success: bool = False
    reward: float = 0.0
    info: dict[str, Any] = field(default_factory=dict)


class ToolEnvironment(Protocol):
    """Minimal environment interface used by the ReAct baseline."""

    name: str

    def reset(self, task: dict[str, Any]) -> str:
        """Load a task and return the initial observation / instruction."""

    def step(self, action: str) -> StepResult:
        """Execute one agent action and return the observation."""

    def tool_docs(self) -> str:
        """Short tool description for the agent prompt."""
