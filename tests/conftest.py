from types import SimpleNamespace
from unittest.mock import Mock, patch

import pytest
from click.testing import CliRunner

from assistant_template import agent as agent_module


@pytest.fixture
def runner():
    return CliRunner()


class DummyContext:
    pass


@pytest.fixture
def graph_mocks():
    """Bundle the standard build_assistant_graph dependency patches."""
    default_checkpointer = object()
    default_store = object()
    compiled_graph = object()
    context = DummyContext()

    with (
        patch.object(
            agent_module, "MemorySaver", return_value=default_checkpointer
        ) as mock_saver,
        patch.object(
            agent_module, "InMemoryStore", return_value=default_store
        ) as mock_store,
        patch.object(
            agent_module.BuilderContext, "create", return_value=context
        ) as mock_create,
        patch.object(agent_module, "SingleAgent") as mock_agent_cls,
    ):
        director = Mock()
        workflow = Mock()
        workflow.compile.return_value = compiled_graph
        director.make.return_value = workflow
        mock_agent_cls.return_value = director

        yield SimpleNamespace(
            checkpointer=default_checkpointer,
            store=default_store,
            compiled_graph=compiled_graph,
            context=context,
            mock_saver=mock_saver,
            mock_store=mock_store,
            mock_create=mock_create,
            mock_agent_cls=mock_agent_cls,
            director=director,
            workflow=workflow,
        )
