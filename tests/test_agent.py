from unittest.mock import Mock, patch

from assistant_core.nodes import AgentNode
from langchain_core.messages import SystemMessage

from assistant_template import agent as agent_module

# ---------------------------------------------------------------------------
# _agent_factory
# ---------------------------------------------------------------------------


def test_default_agent_factory_returns_agent_node_with_correct_config():
    mock_model = Mock()
    node = agent_module._agent_factory(mock_model)

    assert isinstance(node, AgentNode)
    assert node.name == "assistant"
    assert SystemMessage(content=agent_module.SYSTEM_PROMPT) in node.prompts


# ---------------------------------------------------------------------------
# build_assistant_graph
# ---------------------------------------------------------------------------


def test_build_assistant_graph_uses_default_dependencies_and_factory(graph_mocks):
    m = graph_mocks

    with patch.object(agent_module, "DateTimeBuilder", return_value="dt_builder") as dt:
        result = agent_module.build_assistant_graph("test-key")

    assert result is m.compiled_graph
    m.mock_create.assert_called_once()
    assert m.mock_create.call_args.args[0] == {"OPENAI_API_KEY": "test-key"}
    assert (
        m.mock_create.call_args.kwargs["agent_factory"] is agent_module._agent_factory
    )
    dt.assert_called_once_with()
    m.director.add_builder.assert_called_once_with("dt_builder")
    m.director.make.assert_called_once_with(m.context)
    m.workflow.compile.assert_called_once_with(
        checkpointer=m.checkpointer,
        store=m.store,
    )


def test_build_assistant_graph_passes_custom_dependencies_and_factory(graph_mocks):
    m = graph_mocks
    custom_checkpointer = object()
    custom_store = object()

    def custom_agent_factory(model):
        return model

    result = agent_module.build_assistant_graph(
        "test-key",
        checkpointer=custom_checkpointer,
        store=custom_store,
        agent_factory=custom_agent_factory,
    )

    assert result is m.compiled_graph
    m.mock_create.assert_called_once()
    assert m.mock_create.call_args.kwargs["agent_factory"] is custom_agent_factory
    m.mock_saver.assert_not_called()
    m.mock_store.assert_not_called()
    m.workflow.compile.assert_called_once_with(
        checkpointer=custom_checkpointer,
        store=custom_store,
    )


def test_build_assistant_graph_custom_checkpointer_uses_default_store(graph_mocks):
    """Only checkpointer provided; store should still default to InMemoryStore."""
    m = graph_mocks
    custom_checkpointer = object()

    agent_module.build_assistant_graph("test-key", checkpointer=custom_checkpointer)

    m.mock_saver.assert_not_called()
    m.workflow.compile.assert_called_once_with(
        checkpointer=custom_checkpointer,
        store=m.store,
    )


def test_build_assistant_graph_custom_store_uses_default_checkpointer(graph_mocks):
    """Only store provided; checkpointer should still default to MemorySaver."""
    m = graph_mocks
    custom_store = object()

    agent_module.build_assistant_graph("test-key", store=custom_store)

    m.mock_store.assert_not_called()
    m.workflow.compile.assert_called_once_with(
        checkpointer=m.checkpointer,
        store=custom_store,
    )
