from pde_agents.baselines.react import ReActAgent, parse_react_output
from pde_agents.config import Settings
from pde_agents.envs.mini_tools import DEFAULT_MINI_TASKS, MiniToolEnvironment
from pde_agents.llm import LLMClient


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


def test_react_agent_with_mock_llm(monkeypatch):
    """Deterministic mock path: force finish with the gold answer after one tool call."""

    class ScriptedLLM(LLMClient):
        def __init__(self):
            super().__init__(Settings(llm_provider="mock"))
            self.n = 0

        def complete(self, prompt: str, system: str = "You are a helpful agent."):
            from pde_agents.llm import LLMResponse

            self.n += 1
            if self.n == 1:
                text = "Thought: compute\nAction: calculator[17*19]"
            else:
                text = "Thought: done\nAction: finish[323]"
            return LLMResponse(text=text, provider="mock", model="scripted", tokens_in=10, tokens_out=5)

    agent = ReActAgent(ScriptedLLM(), max_steps=4)
    result = agent.run(MiniToolEnvironment(), DEFAULT_MINI_TASKS[0])
    assert result.success
    assert result.steps == 2
    assert result.tokens_in == 20
