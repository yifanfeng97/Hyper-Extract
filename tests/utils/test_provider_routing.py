"""Offline regressions for provider selection in the CLI and client factories."""

import json
from unittest.mock import patch

import httpx
import pytest
from pydantic import BaseModel

from hyperextract import AutoModel
from hyperextract.cli.config import ConfigManager, EmbedderConfig, LLMConfig
from hyperextract.utils.client import (
    PROVIDER_PRESETS,
    _parse_client_spec,
    create_client,
    create_embedder,
    create_llm,
    get_client,
)


@pytest.mark.parametrize("kind", ["llm", "embedder"])
def test_dict_spec_uses_same_endpoint_and_model_as_shorthand(kind):
    spec = {"provider": "runcrate", "temperature": 0.2}
    config = _parse_client_spec(spec, default_kind=kind)
    expected = _parse_client_spec("runcrate", default_kind=kind)
    assert config == {**expected, "temperature": 0.2}
    custom = _parse_client_spec({**spec, "base_url": "https://custom.test"})
    assert custom["base_url"] == "https://custom.test"


@pytest.mark.parametrize("kind", ["llm", "embedder"])
def test_switch_drops_previous_credentials_and_endpoint(tmp_path, monkeypatch, kind):
    monkeypatch.delenv("OPENAI_BASE_URL", raising=False)
    monkeypatch.delenv("OPENAI_API_KEY", raising=False)
    monkeypatch.setenv("RUNCRATE_API_KEY", "new-key")
    path = tmp_path / "config.toml"
    manager = ConfigManager(path)
    update = getattr(manager, f"set_{kind}")
    update(provider="openai", api_key="old-key", base_url="https://old.test")
    update(provider="runcrate")

    cfg = getattr(ConfigManager(path), f"get_{kind}_config")()
    assert cfg.api_key == "new-key"
    assert cfg.base_url == PROVIDER_PRESETS["runcrate"]["base_url"]
    assert cfg.model == PROVIDER_PRESETS["runcrate"][f"default_{kind}"]


def test_switch_keeps_explicit_overrides_and_independent_embedder(tmp_path):
    manager = ConfigManager(tmp_path / "config.toml")
    manager.set_embedder(provider="openai", api_key="embed-key")
    manager.set_llm(provider="openai", api_key="old-key")
    manager.set_llm(provider="runcrate", api_key="new-key", base_url="https://new.test")
    manager.set_llm(provider="runcrate", model="custom-model")
    cfg = manager.get_llm_config()
    assert (cfg.api_key, cfg.base_url, cfg.model) == (
        "new-key",
        "https://new.test",
        "custom-model",
    )
    assert manager.get_embedder_config().api_key == "embed-key"


def test_alias_keeps_provider_settings(tmp_path):
    manager = ConfigManager(tmp_path / "config.toml")
    manager.set_llm(provider="anthropic", api_key="same-key", model="custom-model")
    manager.set_llm(provider="claude")
    cfg = manager.get_llm_config()
    assert (cfg.api_key, cfg.model) == ("same-key", "custom-model")


def test_toml_uses_preset_models_when_omitted(tmp_path, monkeypatch):
    monkeypatch.setenv("XINDU_API_KEY", "chat-key")
    monkeypatch.setenv("OPENAI_API_KEY", "embed-key")
    monkeypatch.delenv("OPENAI_BASE_URL", raising=False)
    path = tmp_path / "config.toml"
    path.write_text('[llm]\nprovider = "xindu"\n[embedder]\nprovider = "openai"\n')
    llm, embedder = get_client(path)
    assert llm.model_name == "gpt-6.3-astra"
    assert llm.openai_api_base == "https://xindu.xyz/v1"
    assert embedder.model == "text-embedding-3-small"
    assert EmbedderConfig.from_dict({"provider": "runcrate"}).model == "BAAI/bge-m3"


@pytest.mark.parametrize("data", [{}, {"provider": "vllm"}])
def test_config_keeps_defaults_without_a_preset_model(data):
    assert LLMConfig.from_dict(data).model == LLMConfig().model
    assert EmbedderConfig.from_dict(data).model == EmbedderConfig().model


def test_keyword_cannot_relabel_a_preset_endpoint(monkeypatch):
    monkeypatch.setenv("OPENAI_API_KEY", "wrong-key")
    monkeypatch.delenv("XINDU_API_KEY", raising=False)
    with pytest.raises(ValueError, match="provider"):
        create_llm("xindu", provider="openai")


def test_xindu_does_not_borrow_openai_settings(tmp_path, monkeypatch):
    monkeypatch.setenv("OPENAI_API_KEY", "embed-key")
    monkeypatch.setenv("OPENAI_BASE_URL", "https://other.test/v1")
    monkeypatch.delenv("XINDU_API_KEY", raising=False)
    manager = ConfigManager(tmp_path / "config.toml")
    manager.set_llm(provider="openai", api_key="old-key")
    manager.set_llm(provider="xindu")
    valid, reason = manager.validate()
    assert not valid and "XINDU_API_KEY" in reason
    assert manager.get_llm_config().base_url == "https://xindu.xyz/v1"
    with pytest.raises(ValueError, match="XINDU_API_KEY"):
        create_llm("xindu")
    with pytest.raises(ValueError, match="separate embedder"):
        create_embedder("xindu")


def test_xindu_model_and_key_override(monkeypatch):
    monkeypatch.setenv("XINDU_API_KEY", "from-env")
    llm = create_llm(
        "xindu:claude-opus-5-6", provider="xindu", api_key="explicit", temperature=0.4
    )
    assert llm.model_name == "claude-opus-5-6"
    assert llm.temperature == 0.4
    assert llm.openai_api_key.get_secret_value() == "explicit"


@pytest.mark.parametrize(
    ("spec", "model"),
    [
        ({"provider": "xindu"}, "gpt-6.3-astra"),
        ("xindu:claude-opus-5-6", "claude-opus-5-6"),
        ("xindu:gemini-4-argon", "gemini-4-argon"),
    ],
)
def test_xindu_extraction_and_chat(monkeypatch, spec, model) -> None:
    class Person(BaseModel):
        name: str

    monkeypatch.setenv("OPENAI_API_KEY", "embed-key")
    monkeypatch.setenv("XINDU_API_KEY", "chat-key")
    llm, embedder = create_client(llm=spec, embedder="openai")
    assert embedder.openai_api_key.get_secret_value() == "embed-key"

    def reply(request: httpx.Request, **kwargs) -> httpx.Response:
        assert request.method == "POST"
        assert str(request.url) == "https://xindu.xyz/v1/chat/completions"
        assert request.headers["authorization"] == "Bearer chat-key"
        body = json.loads(request.content)
        assert body["model"] == model
        message: dict[str, object] = {"role": "assistant", "content": "Ada"}
        if body.get("tools"):
            assert body["tool_choice"]["function"]["name"] == "Person"
            function = {"name": "Person", "arguments": '{"name":"Ada"}'}
            message["content"] = None
            message["tool_calls"] = [
                {"id": "call_test", "type": "function", "function": function}
            ]
        return httpx.Response(
            200, request=request, json={"choices": [{"index": 0, "message": message}]}
        )

    with patch("httpx.Client.send", side_effect=reply) as send:
        extractor = AutoModel(Person, llm, embedder, on_error="raise")
        assert extractor.parse("Ada lives in London.").data == Person(name="Ada")
        assert llm.invoke("Who lives in London?").content == "Ada"
    assert send.call_count == 2
