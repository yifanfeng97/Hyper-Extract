"""Offline regressions for provider selection in the CLI and client factories."""

import pytest

from hyperextract.cli.config import ConfigManager, EmbedderConfig, LLMConfig
from hyperextract.utils.client import PROVIDER_PRESETS, _parse_client_spec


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


@pytest.mark.parametrize("data", [{}, {"provider": "vllm"}])
def test_config_keeps_defaults_without_a_preset_model(data):
    assert LLMConfig.from_dict(data).model == LLMConfig().model
    assert EmbedderConfig.from_dict(data).model == EmbedderConfig().model
