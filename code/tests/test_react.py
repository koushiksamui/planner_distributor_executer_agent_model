from pde_agents.baselines.react import parse_react_output
from pde_agents.envs.mini_tools import DEFAULT_MINI_TASKS, MiniToolEnvironment


def test_parse_react_output_basic():
    thought, action = parse_react_output(
        "Thought: I should calculate.\nAction: calculator[17*19]\n"
    )
    assert "calculate" in thought.lower()
    assert action == "calculator[17*19]"


def test_mini_calculator_env():
    env = MiniToolEnvironment()
    env.reset(DEFAULT_MINI_TASKS[0])
    step = env.step("calculator[17*19]")
    assert "323" in step.observation
    done = env.step("finish[323]")
    assert done.done and done.success
