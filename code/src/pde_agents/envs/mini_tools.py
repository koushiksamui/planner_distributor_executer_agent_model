"""Small local tool environment for wiring the ReAct baseline without AppWorld.

This is the first-day experiment harness. It supports calculator, lookup, and
finish tools so S0 can be tested end-to-end with a local Hugging Face model.
AppWorld replaces this once installed (see appworld_env.py).
"""

from __future__ import annotations

import ast
import math
import operator
import re
from typing import Any

from pde_agents.envs.base import StepResult

_SAFE_OPS = {
    ast.Add: operator.add,
    ast.Sub: operator.sub,
    ast.Mult: operator.mul,
    ast.Div: operator.truediv,
    ast.Pow: operator.pow,
    ast.USub: operator.neg,
    ast.UAdd: operator.pos,
    ast.Mod: operator.mod,
}


def _safe_eval(expr: str) -> float:
    def _eval(node: ast.AST) -> float:
        if isinstance(node, ast.Expression):
            return _eval(node.body)
        if isinstance(node, ast.Constant) and isinstance(node.value, (int, float)):
            return float(node.value)
        if isinstance(node, ast.UnaryOp) and type(node.op) in _SAFE_OPS:
            return float(_SAFE_OPS[type(node.op)](_eval(node.operand)))
        if isinstance(node, ast.BinOp) and type(node.op) in _SAFE_OPS:
            return float(_SAFE_OPS[type(node.op)](_eval(node.left), _eval(node.right)))
        if isinstance(node, ast.Call) and isinstance(node.func, ast.Name):
            if node.func.id == "sqrt" and len(node.args) == 1:
                return float(math.sqrt(_eval(node.args[0])))
        raise ValueError(f"Unsafe or unsupported expression: {expr}")

    return _eval(ast.parse(expr, mode="eval"))


class MiniToolEnvironment:
    """Deterministic tool world for ReAct smoke and first baseline runs."""

    name = "mini_tools"

    def __init__(self) -> None:
        self.task: dict[str, Any] = {}
        self.steps = 0
        self.max_steps = 8
        self._kb: dict[str, str] = {}

    def reset(self, task: dict[str, Any]) -> str:
        self.task = dict(task)
        self.steps = 0
        self.max_steps = int(task.get("max_steps", 8))
        self._kb = {
            str(k).lower(): str(v)
            for k, v in (task.get("knowledge") or {}).items()
        }
        goal = task.get("goal") or task.get("instruction") or ""
        return (
            f"Task: {goal}\n"
            "Use tools via Action: tool_name[argument]. "
            "When ready, use Action: finish[final answer]."
        )

    def tool_docs(self) -> str:
        return (
            "Tools:\n"
            "- calculator[expression]: evaluate a math expression (e.g. calculator[2*(3+4)])\n"
            "- lookup[query]: look up a short fact from the local knowledge base\n"
            "- finish[answer]: submit the final answer and end the episode\n"
        )

    def step(self, action: str) -> StepResult:
        self.steps += 1
        name, arg = self._parse_action(action)
        if name is None:
            obs = (
                "Invalid action format. Use Action: tool_name[argument]. "
                f"Got: {action[:200]}"
            )
            return self._maybe_timeout(obs)

        if name == "calculator":
            try:
                value = _safe_eval(arg)
                return self._maybe_timeout(f"Calculator result: {value}")
            except Exception as exc:  # noqa: BLE001 - tool errors become observations
                return self._maybe_timeout(f"Calculator error: {exc}")

        if name == "lookup":
            key = arg.strip().lower()
            if key in self._kb:
                return self._maybe_timeout(f"Lookup result: {self._kb[key]}")
            # soft match
            for k, v in self._kb.items():
                if key in k or k in key:
                    return self._maybe_timeout(f"Lookup result: {v}")
            return self._maybe_timeout("Lookup result: unknown")

        if name == "finish":
            gold = str(self.task.get("answer", "")).strip()
            pred = arg.strip()
            success = self._answers_match(pred, gold) if gold else bool(pred)
            return StepResult(
                observation=f"Submitted answer: {pred}",
                done=True,
                success=success,
                reward=1.0 if success else 0.0,
                info={"prediction": pred, "gold": gold},
            )

        return self._maybe_timeout(f"Unknown tool: {name}")

    def _maybe_timeout(self, observation: str) -> StepResult:
        if self.steps >= self.max_steps:
            return StepResult(
                observation=observation + "\nReached max steps.",
                done=True,
                success=False,
                info={"reason": "max_steps"},
            )
        return StepResult(observation=observation, done=False)

    @staticmethod
    def _parse_action(action: str) -> tuple[str | None, str]:
        text = action.strip()
        # Accept "Action: name[arg]" or bare "name[arg]"
        m = re.search(r"(?:Action:\s*)?([a-zA-Z_][\w]*)\s*\[(.*)\]\s*$", text, re.DOTALL)
        if not m:
            # also allow finish: answer
            m2 = re.search(r"(?:Action:\s*)?finish\s*:\s*(.+)$", text, re.IGNORECASE | re.DOTALL)
            if m2:
                return "finish", m2.group(1).strip()
            return None, ""
        return m.group(1).lower(), m.group(2).strip()

    @staticmethod
    def _answers_match(pred: str, gold: str) -> bool:
        def norm(s: str) -> str:
            s = s.strip().lower()
            s = re.sub(r"\s+", " ", s)
            s = s.rstrip(".")
            return s

        p, g = norm(pred), norm(gold)
        if p == g:
            return True
        try:
            return abs(float(p) - float(g)) < 1e-6
        except ValueError:
            return g in p or p in g


DEFAULT_MINI_TASKS: list[dict[str, Any]] = [
    {
        "id": "mini_calc_1",
        "goal": "What is 17 * 19? Use the calculator tool, then finish with the number.",
        "answer": "323",
        "knowledge": {},
        "max_steps": 6,
    },
    {
        "id": "mini_lookup_1",
        "goal": (
            "Look up the capital of France, then finish with that city name."
        ),
        "answer": "Paris",
        "knowledge": {"capital of france": "Paris", "france capital": "Paris"},
        "max_steps": 6,
    },
    {
        "id": "mini_combo_1",
        "goal": (
            "The room length is stored under 'room_length_m'. Look it up, "
            "compute length squared with the calculator, then finish with that number."
        ),
        "answer": "25",
        "knowledge": {"room_length_m": "5"},
        "max_steps": 8,
    },
]
