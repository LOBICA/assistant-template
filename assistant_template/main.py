"""Interactive CLI entrypoint for assistant-template."""

import asyncio
import os
from uuid import uuid4

import click
from dotenv import load_dotenv

from .agent import build_assistant_graph


def _format_response_content(content) -> str:
    """Convert LangGraph response content into a human-readable string."""
    if isinstance(content, str):
        return content

    if isinstance(content, list):
        parts: list[str] = []
        for item in content:
            if isinstance(item, str):
                parts.append(item)
            elif isinstance(item, dict):
                text = item.get("text")
                if isinstance(text, str):
                    parts.append(text)
                else:
                    parts.append(str(item))
            else:
                parts.append(str(item))
        return "\n".join(part for part in parts if part)

    return str(content)


async def _send_message(graph, thread_id: str, user_message: str) -> str:
    config = {"configurable": {"thread_id": thread_id}}
    result = await graph.ainvoke(
        {
            "messages": [
                {
                    "role": "user",
                    "content": user_message,
                }
            ]
        },
        config=config,
    )
    return _format_response_content(result["messages"][-1].content)


async def _run_chat(thread_id: str, message: str | None) -> None:
    load_dotenv()
    openai_api_key = os.getenv("OPENAI_API_KEY")
    if not openai_api_key:
        raise ValueError("OPENAI_API_KEY is required. Set it in your environment.")

    graph = build_assistant_graph(openai_api_key)

    if message:
        reply = await _send_message(graph, thread_id, message)
        click.echo(f"Assistant: {reply}")
        return

    click.echo("Starting interactive chat session.")
    click.echo(f"Thread ID: {thread_id}")
    click.echo("Type /exit or /quit to end the session.")

    while True:
        user_input = click.prompt("You", prompt_suffix=": ").strip()
        if not user_input:
            continue
        if user_input.lower() in {"/exit", "/quit"}:
            click.echo("Session ended.")
            break

        reply = await _send_message(graph, thread_id, user_input)
        click.echo(f"Assistant: {reply}")


@click.command()
@click.option(
    "--message",
    default=None,
    help="Send one message and print the response, then exit.",
)
def main(message: str | None) -> None:
    """Run assistant-template as an interactive CLI chatbot."""
    thread_id = f"assistant-template-{uuid4()}"
    asyncio.run(_run_chat(thread_id=thread_id, message=message))


if __name__ == "__main__":  # pragma: no cover
    main()
