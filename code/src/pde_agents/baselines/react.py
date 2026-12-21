"""S0 baseline: single-agent ReAct (Yao et al., 2023).

One LLM keeps the full trajectory and interleaves Thought / Action / Observation.
This is the first experiment baseline before Planner–Executor (S1) and Distributor (S2).
"""

from __future__ import annotations

import re
from dataclasses import dataclass, field
from typing import Any

from pde_agents.envs.base import ToolEnvironment
from pde_agents.llm import LLMClient


SYSTEM_PROMPT = (
    "You are a ReAct agent. Solve the task by alternating Thought and Action.\n"
    "Format every response exactly as:\n"
    "Thought: <brief reasoning>\n"
    "Action: <tool_name>[argument]\n"
    "Do not invent observations. Wait for the environment after each Action."
)


@dataclass
class ReActTurn:
    thought: str
    action: str
    observation: str
    tokens_in: int = 0
    tokens_out: int = 0


@dataclass
class ReActEpisodeResult:
    task_id: str
    success: bool
    answer: str
    turns: list[ReActTurn] = field(default_factory=list)
    tokens_in: int = 0
    tokens_out: int = 0
    steps: int = 0
    info: dict[str, Any] = field(default_factory=dict)

    def to_dict(self) -> dict[str, Any]:
        return {
            "task_id": self.task_id,
            "success": self.success,
            "answer": self.answer,
            "steps": self.steps,
            "tokens_in": self.tokens_in,
            "tokens_out": self.tokens_out,
            "info": self.info,
            "trajectory": [
                {
                    "thought": t.thought,
                    "action": t.action,
                    "observation": t.observation,
                    "tokens_in": t.tokens_in,
                    "tokens_out": t.tokens_out,
                }
                for t in self.turns
            ],
        }


class ReActAgent:
    """Single-agent ReAct loop with a growing full history (S0)."""

    def __init__(
        self,
        llm: LLMClient | None = None,
        *,
        max_steps: int = 8,
        system_prompt: str = SYSTEM_PROMPT,
    ):
        self.llm = llm or LLMClient()
        self.max_steps = max_steps
        self.system_prompt = system_prompt

    def run(self, env: ToolEnvironment, task: dict[str, Any]) -> ReActEpisodeResult:
        task_id = str(task.get("id") or task.get("task_id") or "task")
        observation = env.reset(task)
        history: list[str] = [observation]
        turns: list[ReActTurn] = []
        total_in = 0
        total_out = 0
        answer = ""
        success = False
        info: dict[str, Any] = {}

        for step in range(self.max_steps):
            prompt = self._build_prompt(env, history)
            resp = self.llm.complete(prompt, system=self.system_prompt)
            total_in += resp.tokens_in
            total_out += resp.tokens_out
            thought, action = parse_react_output(resp.text)
            if not action:
                action = "finish[invalid_empty_action]"
            step_result = env.step(action)
            turns.append(
                ReActTurn(
                    thought=thought,
                    action=action,
                    observation=step_result.observation,
                    tokens_in=resp.tokens_in,
                    tokens_out=resp.tokens_out,
                )
            )
            history.append(f"Thought: {thought}\nAction: {action}")
            history.append(f"Observation: {step_result.observation}")
            if step_result.done:
                success = step_result.success
                answer = str(step_result.info.get("prediction") or action)
                info = dict(step_result.info)
                break
        else:
            info = {"reason": "max_steps_agent"}

        return ReActEpisodeResult(
            task_id=task_id,
            success=success,
            answer=answer,
            turns=turns,
            tokens_in=total_in,
            tokens_out=total_out,
            steps=len(turns),
            info=info,
        )

    def _build_prompt(self, env: ToolEnvironment, history: list[str]) -> str:
        return (
            f"{env.tool_docs()}\n"
            "Trajectory so far:\n"
            + "\n".join(history)
            + "\n\nContinue with the next Thought and Action."
        )


def parse_react_output(text: str) -> tuple[str, str]:
    """Extract Thought and Action from a model completion.

    Local models often emit multiple Thought/Action pairs in one completion.
    Keep only the first pair so the environment sees one action per step.
    """
    thought = ""
    action = ""
    thought_m = re.search(
        r"Thought:\s*(.*?)(?=\n\s*Action:|\Z)",
        text,
        re.IGNORECASE | re.DOTALL,
    )
    if thought_m:
        thought = thought_m.group(1).strip().splitlines()[0].strip()
    action_m = re.search(r"Action:\s*(.+)", text, re.IGNORECASE)
    if action_m:
        # First non-empty line after Action:; strip later Thought/Action dumps.
        first_line = action_m.group(1).strip().splitlines()[0].strip()
        tool_m = re.match(r"([a-zA-Z_][\w]*\s*\[[^\]]*\])", first_line)
        action = tool_m.group(1).strip() if tool_m else first_line
    if not action:
        tool_m = re.search(r"([a-zA-Z_][\w]*\s*\[[^\]]*\])", text)
        if tool_m:
            action = tool_m.group(1).strip()
    return thought, action
