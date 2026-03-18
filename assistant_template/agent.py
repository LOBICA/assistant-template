"""SingleAgent graph builder for assistant-template."""

from typing import Callable

from assistant_core.builder import BuilderContext, SingleAgent
from assistant_core.builder.datetime import DateTimeBuilder
from assistant_core.nodes import AgentNode
from langgraph.checkpoint.memory import MemorySaver
from langgraph.store.memory import InMemoryStore

SYSTEM_PROMPT = (
    "You are a concise assistant. "
    "Use the internal time context to answer date and time related requests."
)


def _agent_factory(model):
    return AgentNode(
        name="assistant",
        model=model,
        prompts=[SYSTEM_PROMPT],
    )


def build_assistant_graph(
    openai_api_key: str,
    checkpointer=None,
    store=None,
    agent_factory: Callable | None = None,
):
    """Build and compile a SingleAgent graph with date/time context injection.

    Args:
        openai_api_key: OpenAI API key for the model.
        checkpointer: Optional custom checkpointer. Defaults to MemorySaver.
        store: Optional custom store. Defaults to InMemoryStore.
        agent_factory: Optional custom agent factory. Defaults to internal factory.

    Returns:
        Compiled LangGraph workflow.
    """
    if checkpointer is None:
        checkpointer = MemorySaver()
    if store is None:
        store = InMemoryStore()
    if agent_factory is None:
        agent_factory = _agent_factory

    context = BuilderContext.create(
        {"OPENAI_API_KEY": openai_api_key},
        agent_factory=agent_factory,
    )

    director = SingleAgent()
    director.add_builder(DateTimeBuilder())

    workflow = director.make(context)
    return workflow.compile(
        checkpointer=checkpointer,
        store=store,
    )
