from pde_agents.distributor import Distributor
from pde_agents.schemas import ExecutorProfile, Subtask


EXECUTORS = [
    ExecutorProfile(id="exec_code", role="coding", capabilities=["python", "tests"]),
    ExecutorProfile(id="exec_reason", role="reasoning", capabilities=["math", "logic"]),
    ExecutorProfile(id="exec_write", role="writing", capabilities=["explain", "summarize"]),
]


def test_capability_aware_picks_coder():
    dist = Distributor(allocation_policy="capability_aware", context_policy="task_only")
    task = Subtask(id="t", description="write python", required_capabilities=["python"])
    decision = dist.distribute(task, EXECUTORS)
    assert decision.executor_id == "exec_code"
    assert decision.context.subtask_text == "write python"
    assert decision.context.goal_slice == ""


def test_proposed_package_keeps_needed_dependencies_only():
    dist = Distributor(allocation_policy="capability_aware", context_policy="proposed_package")
    task = Subtask(
        id="t2",
        description="use previous result",
        required_capabilities=["python"],
        depends_on=["t1"],
    )
    decision = dist.distribute(
        task,
        EXECUTORS,
        goal="solve the whole problem",
        dependency_outputs={"t1": "inputs found", "t0": "irrelevant history"},
    )
    assert decision.context.dependency_outputs == {"t1": "inputs found"}
    assert "t0" not in decision.context.dependency_outputs
