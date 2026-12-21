"""Verify the experiment environment: PDE units + S0 ReAct mock path."""

from __future__ import annotations

import sys
from pathlib import Path

ROOT = Path(__file__).resolve().parents[1]
SRC = ROOT / "src"
if str(SRC) not in sys.path:
    sys.path.insert(0, str(SRC))


def main() -> int:
    import numpy
    import pydantic
    import yaml

    from pde_agents.allocation import allocate_capability_aware
    from pde_agents.baselines.react import ReActAgent
    from pde_agents.config import Settings, load_settings, load_yaml_config
    from pde_agents.envs.mini_tools import DEFAULT_MINI_TASKS, MiniToolEnvironment
    from pde_agents.llm import LLMClient, LLMResponse
    from pde_agents.schemas import ExecutorProfile, Subtask

    print("Python:", sys.version.split()[0])
    print("numpy / pydantic / yaml:", numpy.__version__, pydantic.__version__, yaml.__version__)

    settings = load_settings()
    cfg = load_yaml_config()
    print("LLM provider / model:", settings.llm_provider, "/", settings.llm_model)
    print("HF device / 4bit:", settings.hf_device, "/", settings.hf_load_in_4bit)

    executors = [ExecutorProfile(**item) for item in cfg["architecture"]["executors"]]
    coding = Subtask(id="demo", description="write python tests", required_capabilities=["python", "tests"])
    chosen = allocate_capability_aware(coding, executors)
    print("Capability-aware choice for coding task:", chosen)
    if chosen != "exec_code":
        print("FAIL: expected exec_code")
        return 1

    class ScriptedLLM(LLMClient):
        def __init__(self):
            super().__init__(Settings(llm_provider="mock"))
            self.n = 0

        def complete(self, prompt: str, system: str = "You are a helpful agent."):
            self.n += 1
            if self.n == 1:
                text = "Thought: compute product\nAction: calculator[17*19]"
            else:
                text = "Thought: submit\nAction: finish[323]"
            return LLMResponse(text=text, provider="mock", model="scripted", tokens_in=8, tokens_out=4)

    result = ReActAgent(ScriptedLLM(), max_steps=4).run(MiniToolEnvironment(), DEFAULT_MINI_TASKS[0])
    print(
        f"ReAct mock episode: success={result.success} steps={result.steps} "
        f"answer={result.answer!r}"
    )
    if not result.success:
        print("FAIL: ReAct mock episode did not succeed")
        return 1

    try:
        import torch
        import transformers

        print("torch / transformers:", torch.__version__, transformers.__version__)
        print("cuda available:", torch.cuda.is_available(), "device_count:", torch.cuda.device_count())
    except ImportError:
        print("NOTE: torch/transformers not installed yet. Run:")
        print("  pip install -r code/requirements-hf.txt")

    env_path = ROOT / ".env"
    print(".env present" if env_path.exists() else "NOTE: .env missing")
    print("OK: S0 ReAct baseline environment wiring works (mock path).")
    return 0


if __name__ == "__main__":
    raise SystemExit(main())
