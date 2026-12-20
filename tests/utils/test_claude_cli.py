"""Tests for the Claude Code CLI provider. No real CLI process is started."""

import json
import subprocess
import threading
import time

import pytest
from langchain_core.prompts import ChatPromptTemplate
from pydantic import BaseModel, ValidationError

from hyperextract.utils import claude_cli
from hyperextract.utils.claude_cli import ChatClaudeCLI
from hyperextract.utils.client import create_client, create_embedder, create_llm


class Person(BaseModel):
    name: str


class People(BaseModel):
    items: list[Person]


@pytest.fixture
def cli(monkeypatch):
    """Replace the CLI with a stub; returns recorded calls and the reply."""

    class Stub:
        def __init__(self):
            self.calls: list = []
            self.reply: dict = {"is_error": False, "result": "hi"}
            self.stdout: str | None = None
            self.stderr = ""
            self.returncode = 0

    stub = Stub()

    def run(command, **kwargs):
        stub.calls.append((command, kwargs))
        stdout = json.dumps(stub.reply) if stub.stdout is None else stub.stdout
        return subprocess.CompletedProcess(
            command, stub.returncode, stdout, stub.stderr
        )

    monkeypatch.setattr(claude_cli.shutil, "which", lambda _: "/bin/claude")
    monkeypatch.setattr(claude_cli.subprocess, "run", run)
    return stub


def test_create_llm_needs_no_key(monkeypatch):
    monkeypatch.delenv("ANTHROPIC_API_KEY", raising=False)
    llm = create_llm("claude-cli")
    assert isinstance(llm, ChatClaudeCLI)
    assert llm.model == "sonnet"
    assert create_llm("claude-cli:opus").model == "opus"
    assert create_llm("claude-cli", max_concurrency=2).max_concurrency == 2


def test_embedder_is_rejected_and_pairing_works():
    with pytest.raises(ValueError, match='llm="claude-cli"'):
        create_embedder("claude-cli")
    llm, _ = create_client(
        llm="claude-cli", embedder="vllm:bge@http://localhost:1/v1", api_key="x"
    )
    assert isinstance(llm, ChatClaudeCLI)


def test_plain_chat_sends_prompt_on_stdin(cli):
    chain = ChatPromptTemplate.from_messages([("system", "Be brief"), ("human", "{q}")])
    response = (chain | ChatClaudeCLI()).invoke({"q": "a secret document"})

    assert response.content == "hi"
    command, kwargs = cli.calls[0]
    assert kwargs["input"] == "a secret document"
    assert "a secret document" not in command
    assert command[command.index("--system-prompt") + 1] == "Be brief"
    assert command[command.index("--tools") + 1] == ""
    assert "--bare" not in command  # --bare ignores the CLI's login
    assert "--json-schema" not in command


def test_api_credentials_do_not_reach_the_cli(cli, monkeypatch):
    for name in ("ANTHROPIC_API_KEY", "ANTHROPIC_AUTH_TOKEN"):
        monkeypatch.setenv(name, "sk-must-not-leak")
    ChatClaudeCLI().invoke("x")
    assert "sk-must-not-leak" not in cli.calls[0][1]["env"].values()


def test_structured_output_returns_model(cli):
    cli.reply = {"structured_output": {"items": [{"name": "Ada"}]}}
    chain = ChatPromptTemplate.from_template("{t}") | (
        ChatClaudeCLI().with_structured_output(People, method="function_calling")
    )
    assert chain.invoke({"t": "Ada"}) == People(items=[Person(name="Ada")])
    command = cli.calls[0][0]
    schema = json.loads(command[command.index("--json-schema") + 1])
    assert schema == People.model_json_schema()


def test_bad_structured_output_raises(cli):
    runnable = ChatClaudeCLI().with_structured_output(People)
    with pytest.raises(RuntimeError, match="no structured output"):
        runnable.invoke("x")
    cli.reply = {"structured_output": {"items": [{}]}}
    with pytest.raises(ValidationError):
        runnable.invoke("x")


def test_cli_errors_are_reported(cli, monkeypatch):
    cli.reply = {"is_error": True, "result": "usage limit reached"}
    with pytest.raises(RuntimeError, match="usage limit reached"):
        ChatClaudeCLI().invoke("x")

    cli.stdout, cli.stderr, cli.returncode = "", "unknown option", 1
    with pytest.raises(RuntimeError, match=r"exit 1.*unknown option"):
        ChatClaudeCLI().invoke("x")

    def timeout(command, **kwargs):
        raise subprocess.TimeoutExpired(command, kwargs["timeout"])

    monkeypatch.setattr(claude_cli.subprocess, "run", timeout)
    with pytest.raises(RuntimeError, match="timed out after 5s"):
        ChatClaudeCLI(timeout=5).invoke("x")

    monkeypatch.setattr(claude_cli.shutil, "which", lambda _: None)
    with pytest.raises(RuntimeError, match="not found on PATH"):
        ChatClaudeCLI().invoke("x")


def test_concurrency_is_capped_below_max_workers(cli, monkeypatch):
    lock = threading.Lock()
    active = peak = 0

    def run(command, **kwargs):
        nonlocal active, peak
        with lock:
            active += 1
            peak = max(peak, active)
        time.sleep(0.02)
        with lock:
            active -= 1
        return subprocess.CompletedProcess(command, 0, '{"result": "ok"}', "")

    monkeypatch.setattr(claude_cli.subprocess, "run", run)
    llm = ChatClaudeCLI(max_concurrency=2)
    assert len(llm.batch(["x"] * 8, config={"max_concurrency": 8})) == 8
    assert peak <= 2


def test_config_is_valid_without_a_key(tmp_path, monkeypatch):
    from hyperextract.cli.config import ConfigManager

    monkeypatch.delenv("OPENAI_BASE_URL", raising=False)
    monkeypatch.setenv("OPENAI_API_KEY", "sk-openai")
    cm = ConfigManager(tmp_path / "config.toml")
    cm.set_llm(provider="claude-cli", model="sonnet", api_key="")
    cm.set_embedder(provider="openai", model="text-embedding-3-small")

    assert cm.get_llm_config().api_key == ""  # must not borrow the OpenAI key
    assert cm.validate() == (True, "Configuration is valid")


def test_interactive_init_does_not_ask_for_an_llm_key(tmp_path, monkeypatch):
    import tomllib

    from hyperextract.cli.commands import config as config_cmd

    path = tmp_path / "config.toml"
    monkeypatch.setattr("hyperextract.cli.config.DEFAULT_CONFIG_FILE", path)
    menu: list[str] = []
    monkeypatch.setattr(
        config_cmd.console, "print", lambda *a, **k: menu.extend(map(str, a))
    )
    prompts: list[str] = []

    def answer(prompt):
        prompts.append(prompt)
        if len(prompts) == 1:
            line = next(m for m in menu if "Claude Code CLI" in m)
            return line.split("[")[1].split("]")[0]
        return "sk-emb" if "API Key" in prompt else ""

    monkeypatch.setattr(config_cmd.console, "input", answer)
    config_cmd.init(provider=None, api_key=None, base_url=None)

    data = tomllib.loads(path.read_text(encoding="utf-8"))
    assert data["llm"]["provider"] == "claude-cli"
    assert data["llm"]["model"] == "sonnet"
    assert data["llm"]["api_key"] == ""
    assert data["embedder"]["provider"] == "openai"
    assert sum("API Key" in p for p in prompts) == 1  # the embedder's
