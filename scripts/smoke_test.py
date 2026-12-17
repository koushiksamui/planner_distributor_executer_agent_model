"""Verify the initial environment without requiring a paid LLM key."""

from __future__ import annotations

import sys
from pathlib import Path

ROOT = Path(__file__).resolve().parents[1]
SRC = ROOT / "src"
if str(SRC) not in sys.path:
    sys.path.insert(0, str(SRC))


def main() -> int:
    import numpy
    import pandas
    import pydantic
    import scipy
    import yaml

    from pde_agents.allocation import allocate_capability_aware, allocate_hungarian
    from pde_agents.config import load_settings, load_yaml_config
    from pde_agents.pipeline import run_demo
    from pde_agents.schemas import ExecutorProfile, Subtask

    print("Python:", sys.version.split()[0])
    print("numpy / pandas / scipy / pydantic / yaml:", numpy.__version__, pandas.__version__, scipy.__version__, pydantic.__version__, yaml.__version__)

    settings = load_settings()
    cfg = load_yaml_config()
    print("LLM provider:", settings.llm_provider)
    print("Allocation / context:", cfg["distributor"]["allocation_policy"], "/", cfg["distributor"]["context_policy"])

    executors = [ExecutorProfile(**item) for item in cfg["architecture"]["executors"]]
    coding = Subtask(id="demo", description="write python tests", required_capabilities=["python", "tests"])
    chosen = allocate_capability_aware(coding, executors)
    print("Capability-aware choice for coding task:", chosen)
    if chosen != "exec_code":
        print("FAIL: expected exec_code")
        return 1

    mapping = allocate_hungarian(
        [
            Subtask(id="a", description="code", required_capabilities=["python"]),
            Subtask(id="b", description="math", required_capabilities=["math"]),
            Subtask(id="c", description="write", required_capabilities=["explain"]),
        ],
        executors,
    )
    print("Hungarian mapping:", mapping)

    results = run_demo()
    print("Demo pipeline results:")
    for r in results:
        print(f"  {r.subtask_id} -> {r.executor_id} | success={r.success} | tokens_in={r.tokens_in}")

    env_path = ROOT / ".env"
    if not env_path.exists():
        print("NOTE: .env not found. Copy .env.example to .env when you add an API key.")
    else:
        print(".env present")

    if settings.llm_provider == "mock":
        print("OK: environment works in mock mode. Add an API key later to call a real model.")
    else:
        print("OK: environment loaded with a real provider setting. Run a tiny API ping next.")
    return 0


if __name__ == "__main__":
    raise SystemExit(main())
