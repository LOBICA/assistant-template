"""CLI entrypoint to run the assistant-template graph once."""

import asyncio
import os

from dotenv import load_dotenv

from .agent import build_assistant_graph


async def _run_once() -> None:
    load_dotenv()
    openai_api_key = os.getenv("OPENAI_API_KEY")
    if not openai_api_key:
        raise ValueError("OPENAI_API_KEY is required. Set it in your environment.")

    graph = build_assistant_graph(openai_api_key)
    config = {"configurable": {"thread_id": "assistant-template-thread-1"}}

    result = await graph.ainvoke(
        {
            "messages": [
                {
                    "role": "user",
                    "content": "What is the current date and time?",
                }
            ]
        },
        config=config,
    )

    print(result["messages"][-1].content)


def main() -> None:
    asyncio.run(_run_once())


if __name__ == "__main__":
    main()
