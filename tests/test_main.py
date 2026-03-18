import asyncio
from types import SimpleNamespace
from unittest.mock import AsyncMock, Mock, patch

import pytest

from assistant_template import main as main_module

# ---------------------------------------------------------------------------
# Fixtures
# ---------------------------------------------------------------------------


@pytest.fixture
def fake_graph():
    return object()


@pytest.fixture
def mock_chat_env(fake_graph):
    """Patches load_dotenv, os.getenv, and build_assistant_graph for _run_chat tests."""
    with (
        patch.object(main_module, "load_dotenv"),
        patch.object(main_module.os, "getenv", return_value="api-key"),
        patch.object(main_module, "build_assistant_graph", return_value=fake_graph),
    ):
        yield fake_graph


@pytest.fixture
def mock_send_message():
    with patch.object(main_module, "_send_message", new_callable=AsyncMock) as m:
        m.return_value = "response"
        yield m


@pytest.fixture
def mock_echo():
    with patch.object(main_module.click, "echo") as m:
        yield m


@pytest.fixture
def mock_prompt():
    with patch.object(main_module.click, "prompt") as m:
        yield m


@pytest.fixture
def mock_uuid4():
    with patch.object(main_module, "uuid4", return_value="abc123"):
        yield


@pytest.fixture
def mock_run_chat():
    with patch.object(main_module, "_run_chat", new_callable=AsyncMock) as m:
        yield m


# ---------------------------------------------------------------------------
# _format_response_content
# ---------------------------------------------------------------------------


def test_format_response_content_string():
    assert main_module._format_response_content("hello") == "hello"


def test_format_response_content_list_with_mixed_items():
    content = [
        "line-1",
        {"text": "line-2"},
        {"x": 1},
        10,
    ]

    assert (
        main_module._format_response_content(content) == "line-1\nline-2\n{'x': 1}\n10"
    )


def test_format_response_content_list_filters_empty_strings():
    content = ["", "hello", ""]
    assert main_module._format_response_content(content) == "hello"


def test_format_response_content_dict_with_non_string_text():
    content = [{"text": 42}]
    assert main_module._format_response_content(content) == str({"text": 42})


def test_format_response_content_non_string_non_list():
    assert main_module._format_response_content(42) == "42"


# ---------------------------------------------------------------------------
# _send_message
# ---------------------------------------------------------------------------


def test_send_message_builds_payload_and_returns_formatted_response():
    graph = Mock()
    graph.ainvoke = AsyncMock(
        return_value={"messages": [SimpleNamespace(content=[{"text": "done"}])]}
    )

    response = asyncio.run(main_module._send_message(graph, "thread-1", "hello"))

    assert response == "done"
    graph.ainvoke.assert_awaited_once_with(
        {
            "messages": [
                {
                    "role": "user",
                    "content": "hello",
                }
            ]
        },
        config={"configurable": {"thread_id": "thread-1"}},
    )


# ---------------------------------------------------------------------------
# _run_chat
# ---------------------------------------------------------------------------


def test_run_chat_raises_when_api_key_missing():
    with (
        patch.object(main_module, "load_dotenv"),
        patch.object(main_module.os, "getenv", return_value=None),
        pytest.raises(ValueError, match="OPENAI_API_KEY is required"),
    ):
        asyncio.run(main_module._run_chat("thread-1", None))


def test_run_chat_one_shot_mode(mock_chat_env, mock_send_message, mock_echo):
    asyncio.run(main_module._run_chat("thread-1", "hello"))

    mock_send_message.assert_awaited_once_with(mock_chat_env, "thread-1", "hello")
    mock_echo.assert_called_once_with("Assistant: response")


def test_run_chat_interactive_mode_until_exit(
    mock_chat_env, mock_send_message, mock_prompt, mock_echo
):
    mock_prompt.side_effect = ["hello", "/quit"]

    asyncio.run(main_module._run_chat("thread-1", None))

    mock_send_message.assert_awaited_once_with(mock_chat_env, "thread-1", "hello")
    echoed_lines = [call.args[0] for call in mock_echo.call_args_list]
    assert "Starting interactive chat session." in echoed_lines
    assert "Thread ID: thread-1" in echoed_lines
    assert "Type /exit or /quit to end the session." in echoed_lines
    assert "Assistant: response" in echoed_lines
    assert "Session ended." in echoed_lines


def test_run_chat_interactive_mode_skips_empty_input(
    mock_chat_env, mock_send_message, mock_prompt, mock_echo
):
    """Empty strings must not be sent to the graph; loop should continue."""
    mock_prompt.side_effect = ["", "", "/exit"]

    asyncio.run(main_module._run_chat("thread-1", None))

    mock_send_message.assert_not_awaited()


def test_run_chat_interactive_mode_exit_command(
    mock_chat_env, mock_send_message, mock_prompt, mock_echo
):
    """Both /exit and /quit must end the session."""
    mock_prompt.side_effect = ["/exit"]

    asyncio.run(main_module._run_chat("thread-1", None))

    mock_send_message.assert_not_awaited()
    echoed_lines = [call.args[0] for call in mock_echo.call_args_list]
    assert "Session ended." in echoed_lines


# ---------------------------------------------------------------------------
# main CLI command
# ---------------------------------------------------------------------------


def test_main_command_interactive_mode_no_message(runner, mock_uuid4, mock_run_chat):
    result = runner.invoke(main_module.main, [])

    assert result.exit_code == 0
    mock_run_chat.assert_awaited_once_with(
        thread_id="assistant-template-abc123",
        message=None,
    )


def test_main_command_generates_thread_id_and_runs_chat(
    runner, mock_uuid4, mock_run_chat
):
    result = runner.invoke(main_module.main, ["--message", "hello"])

    assert result.exit_code == 0
    mock_run_chat.assert_awaited_once_with(
        thread_id="assistant-template-abc123",
        message="hello",
    )
