"""Core decision objects for the Distributor.

The research claim is that a Distributor outputs delta = (executor, context_package),
not just an executor id.
"""

from __future__ import annotations

from typing import Any

from pydantic import BaseModel, Field


class Subtask(BaseModel):
    id: str
    description: str
    required_capabilities: list[str] = Field(default_factory=list)
    depends_on: list[str] = Field(default_factory=list)


class ExecutorProfile(BaseModel):
    id: str
    role: str
    capabilities: list[str] = Field(default_factory=list)


class ContextPackage(BaseModel):
    """WHAT the selected Executor is allowed to see."""

    goal_slice: str = ""
    subtask_text: str = ""
    dependency_outputs: dict[str, str] = Field(default_factory=dict)
    constraints: list[str] = Field(default_factory=list)
    memory_slices: list[str] = Field(default_factory=list)
    extras: dict[str, Any] = Field(default_factory=dict)

    def token_proxy_chars(self) -> int:
        """Cheap size proxy before real tokenization."""
        parts = [
            self.goal_slice,
            self.subtask_text,
            *self.dependency_outputs.values(),
            *self.constraints,
            *self.memory_slices,
        ]
        return sum(len(p) for p in parts)


class DistributionDecision(BaseModel):
    """WHO + WHAT."""

    executor_id: str
    context: ContextPackage
    allocation_policy: str
    context_policy: str


class ExecutorResult(BaseModel):
    executor_id: str
    subtask_id: str
    success: bool
    output: str
    tokens_in: int = 0
    tokens_out: int = 0
    latency_s: float = 0.0
