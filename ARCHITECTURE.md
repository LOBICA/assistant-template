# assistant-template Architecture

## Purpose

`assistant-template` is a minimal starter project for creating assistants on top of `assistant_core`.
It provides a single, opinionated baseline:

- One `SingleAgent` workflow.
- Current date/time context injected before each model response.
- A Click-based CLI that supports interactive chat and one-shot prompts.

## High-Level Flow

1. Build a `BuilderContext` with `BuilderContext.create(...)` and an `agent_factory`.
2. Register builders on a `SingleAgent` director.
3. Use `DateTimeBuilder` to inject current date/time context via a pre-agent node.
4. Build and compile the workflow with checkpointing (conversation state) and a store (long-term data).
5. Invoke the compiled graph with LangGraph config:
   - `configurable.thread_id` is required for stable conversation threading.

## Components

### `assistant_template/agent.py`

- Defines `SYSTEM_PROMPT`.
- Defines `_agent_factory(model)` returning an `AgentNode`.
- Defines `build_assistant_graph(openai_api_key, checkpointer=None, store=None, agent_factory=None)`:
  - Creates context with `BuilderContext.create(...)`.
  - Uses the provided `agent_factory` when supplied, otherwise falls back to the internal default factory.
  - Configures `SingleAgent` and registers `DateTimeBuilder`.
  - Compiles the graph with optional custom `checkpointer` (defaults to `MemorySaver`) and `store` (defaults to `InMemoryStore`).
  - **Checkpointer**: Persists conversation state and message history per thread.
  - **Store**: Persists long-term data accessible across conversations (e.g., user profiles, preferences).

### `assistant_template/main.py`

- Exposes a Click command entrypoint for conversational CLI usage.
- Loads environment variables from `.env`.
- Builds the graph using `OPENAI_API_KEY`.
- Generates a random `thread_id` once per execution and reuses it for the entire run.
- Supports two execution modes:
  - Interactive chat loop with persistent thread context.
  - One-shot mode via `--message`.
- Formats model output into human-readable text before printing.

## Entrypoint Chaining Behavior

`DateTimeBuilder` sets `context.entrypoint` to a datetime node.
Because `BuilderContext` chains entrypoints in LIFO order, the request path is:

`__start__ -> date_time_node -> assistant -> tools_assistant/resolver cycle`

The datetime node contributes a system message with current weekday and ISO timestamp.

## Extensibility

To evolve this template:

1. Add new builders that append tools to `context.tools` for domain capabilities.
2. Add pre-agent builders that set `context.entrypoint` for guardrails or context injection.
3. Keep builders stateless and confine graph wiring to `build(context)`.
4. Maintain a stable thread id strategy per user/session at runtime.
5. Substitute the `checkpointer` and `store` implementations for production backends (e.g., PostgreSQL, Redis).

## Runtime Requirements

### Required

- Python 3.12+
- `OPENAI_API_KEY` configured in environment
- Dependency on `assistant_core` installed from GitHub

### Optional

- **LangSmith tracing**: Set `LANGSMITH_TRACING=true` and provide `LANGSMITH_ENDPOINT`, `LANGSMITH_API_KEY`, and `LANGSMITH_PROJECT` for observability and debugging. Disabled by default.
