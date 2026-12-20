"""Chat model backed by a locally installed, signed-in Claude Code CLI.

Each request runs ``claude -p`` as a subprocess, so it uses whatever login the
CLI already has and needs no API key in Hyper-Extract's config.
"""

import json
import os
import shutil
import subprocess
import tempfile
import threading
from typing import Any

from langchain_core.language_models.chat_models import BaseChatModel
from langchain_core.messages import AIMessage, BaseMessage, SystemMessage
from langchain_core.outputs import ChatGeneration, ChatResult
from langchain_core.runnables import Runnable, RunnableLambda
from pydantic import BaseModel, PrivateAttr

_DEFAULT_SYSTEM_PROMPT = "You are a precise information extraction engine."

# ANTHROPIC_*: the CLI prefers these over its own login, which would silently
# move usage to API billing. CLAUDECODE marks a nested interactive session.
_STRIPPED_ENV = ("ANTHROPIC_API_KEY", "ANTHROPIC_AUTH_TOKEN", "CLAUDECODE")


class ChatClaudeCLI(BaseChatModel):
    """LangChain chat model that shells out to ``claude -p``.

    The CLI has no temperature or max-token flags, so neither is exposed here.
    """

    model: str = "sonnet"
    timeout: float = 600
    # Every in-flight request is its own CLI process, so this caps extraction's
    # max_workers (default 10) regardless of what the caller asks for.
    max_concurrency: int = 4

    _slots: threading.BoundedSemaphore = PrivateAttr()

    def model_post_init(self, context: Any, /) -> None:
        super().model_post_init(context)
        self._slots = threading.BoundedSemaphore(self.max_concurrency)

    @property
    def _llm_type(self) -> str:
        return "claude-cli"

    def _run_cli(
        self, messages: list[BaseMessage], json_schema: dict | None = None
    ) -> dict[str, Any]:
        """Run one request and return the CLI's JSON result object."""
        executable = shutil.which("claude")
        if not executable:
            raise RuntimeError(
                "The 'claude' command was not found on PATH. Install Claude Code "
                "and sign in by running 'claude' once."
            )

        system = "\n\n".join(
            str(m.content) for m in messages if isinstance(m, SystemMessage)
        )
        turns = [m for m in messages if not isinstance(m, SystemMessage)]
        if len(turns) == 1:
            prompt = str(turns[0].content)
        else:
            prompt = "\n\n".join(f"{m.type}: {m.content}" for m in turns)

        # Plain completion only: no tools, user/project settings, MCP servers,
        # skills or saved session. Not --bare, which ignores the CLI's login.
        command = [
            executable,
            "-p",
            "--output-format",
            "json",
            "--model",
            self.model,
            "--tools",
            "",
            "--setting-sources",
            "",
            "--strict-mcp-config",
            "--disable-slash-commands",
            "--no-session-persistence",
            "--system-prompt",
            system or _DEFAULT_SYSTEM_PROMPT,
        ]
        if json_schema is not None:
            command += ["--json-schema", json.dumps(json_schema)]

        env = {k: v for k, v in os.environ.items() if k not in _STRIPPED_ENV}

        # An empty cwd keeps the caller's CLAUDE.md out of the request. The
        # prompt goes through stdin: documents can exceed argv limits.
        with self._slots, tempfile.TemporaryDirectory() as cwd:
            try:
                proc = subprocess.run(
                    command,
                    input=prompt,
                    capture_output=True,
                    encoding="utf-8",
                    errors="replace",
                    timeout=self.timeout,
                    cwd=cwd,
                    env=env,
                    check=False,
                )
            except subprocess.TimeoutExpired:
                raise RuntimeError(
                    f"claude CLI timed out after {self.timeout:g}s"
                ) from None

        try:
            result = json.loads(proc.stdout)
        except ValueError:
            result = None
        if not isinstance(result, dict):
            detail = (proc.stderr or proc.stdout).strip()[:500]
            raise RuntimeError(f"claude CLI failed (exit {proc.returncode}): {detail}")
        if proc.returncode != 0 or result.get("is_error"):
            detail = result.get("result") or result.get("subtype") or "unknown error"
            raise RuntimeError(
                f"claude CLI failed (exit {proc.returncode}): {str(detail)[:500]}"
            )
        return result

    def _generate(
        self,
        messages: list[BaseMessage],
        stop: list[str] | None = None,
        run_manager: Any = None,
        **kwargs: Any,
    ) -> ChatResult:
        result = self._run_cli(messages)
        message = AIMessage(content=result.get("result") or "")
        return ChatResult(generations=[ChatGeneration(message=message)])

    def with_structured_output(
        self, schema: dict | type, *, include_raw: bool = False, **kwargs: Any
    ) -> Runnable:
        """Return a runnable that yields ``schema`` instances (or dicts).

        Uses the CLI's ``--json-schema``. ``method`` is accepted for
        compatibility with other chat models and ignored.
        """
        if include_raw:
            raise NotImplementedError("claude-cli does not support include_raw=True")

        is_model = isinstance(schema, type) and issubclass(schema, BaseModel)
        json_schema = schema.model_json_schema() if is_model else schema

        def _invoke(prompt: Any) -> Any:
            messages = self._convert_input(prompt).to_messages()
            output = self._run_cli(messages, json_schema).get("structured_output")
            if output is None:
                raise RuntimeError("claude CLI returned no structured output")
            return schema.model_validate(output) if is_model else output

        return RunnableLambda(_invoke)
