# he config

Manage Hyper-Extract configuration for LLM and embedder settings.

---

## Synopsis

```bash
he config [COMMAND] [OPTIONS]
```

## Commands

| Command | Description |
|---------|-------------|
| `init` | Initialize configuration (uses provider preset to auto-fill model and URL) |
| `show` | Display current configuration |
| `llm` | Configure LLM settings |
| `embedder` | Configure embedder settings |

Switching providers with `he config llm -p` or `he config embedder -p` clears the previous provider's saved key, URL and model for that service. Pass any overrides with the new provider. Editing the same provider keeps fields you omit.

---

## he config init

Initialize configuration. This is the **lazy one-step setup** — if you pass `-p` and `-k`, it skips all prompts and uses built-in presets:

- **OpenAI preset**: `gpt-4o-mini` + `text-embedding-3-small`
- **Bailian preset**: `qwen3.6-plus` + `text-embedding-v4`
- **DeepSeek preset**: `deepseek-v4-flash` (LLM only — no embedder preset)
- **Anthropic preset**: `claude-opus-4-8` (LLM only — no embedder preset, pair with an OpenAI-compatible embedder)
- **OrcaRouter preset**: `orcarouter/auto` (OpenAI-compatible gateway; key `ORCAROUTER_API_KEY`)
- **Xindu preset**: `gpt-6.3-astra` (LLM only). [Get an API key](https://xindu.xyz) and set `XINDU_API_KEY`. Run `he config llm -p xindu` to keep your current embedder.
- **Atlas Cloud preset**: `deepseek-ai/deepseek-v4-flash` (LLM only — no embedder preset, pair with an OpenAI-compatible embedder; key `ATLASCLOUD_API_KEY`)
- **Runcrate preset**: `deepseek-ai/DeepSeek-V4.1-Flash` + `BAAI/bge-m3` (LLM and embedder on one key `RUNCRATE_API_KEY`)
- **Ollama preset**: `gpt-oss:20b` + `embeddinggemma` on `http://localhost:11434/v1` (local; the key is required but ignored — pass any value, e.g. `-k ollama`)
- **Cerebras preset**: `qwen-3.8-27b` (LLM only — no embedder preset, pair with an OpenAI-compatible embedder; key `CEREBRAS_API_KEY`)
- **Mistral AI preset**: `mistral-large-latest` + `mistral-embed` (LLM and embedder on one key `MISTRAL_API_KEY`)
- **Moonshot (Kimi) preset**: `kimi-k3.1-pro` (LLM only — no embedder preset, pair with an OpenAI-compatible embedder; key `MOONSHOT_API_KEY`)
- **CloudGPU preset**: `deepseek-v4.1-flash` (LLM only — no embedder preset, configure an embedding provider separately; key `CLOUDGPU_API_KEY`)
- **Jina AI preset**: `jina-embeddings-v5-text-small` (embedder only — no LLM, pair with any LLM provider; key `JINA_API_KEY`)
- **TrustedRouter preset**: `deepseek/deepseek-v4-flash` + `openai/text-embedding-3-small` (OpenAI-compatible gateway; LLM and embedder on one key `TRUSTEDROUTER_API_KEY`)
- **Google Gemini preset**: `gemini-3.8-flash` (LLM only — no embedder preset, pair with an OpenAI-compatible embedder; alias `gemini`)

```bash
he config init [OPTIONS]
```

### Options

| Option | Short | Description |
|--------|-------|-------------|
| `--provider` | `-p` | Provider preset (`openai` / `anthropic` / `google` / `orcarouter` / `atlascloud` / `trustedrouter` / `runcrate` / `moonshot` / `mistral` / `cerebras` / `deepseek` / `bailian` / `ollama` / `vllm`) |
| `--provider` | `-p` | Provider preset (`openai` / `anthropic` / `google` / `orcarouter` / `atlascloud` / `trustedrouter` / `runcrate` / `cloudgpu` / `deepseek` / `bailian` / `vllm`) |
| `--api-key` | `-k` | API key for both LLM and embedder |
| `--base-url` | `-u` | Custom API base URL (optional) |

### Examples

#### Lazy one-step setup (recommended)

```bash
# OpenAI
he config init -p openai -k sk-your-api-key-here

# Bailian (Alibaba Cloud)
he config init -p bailian -k sk-your-api-key-here

# DeepSeek (LLM only — pair with an OpenAI-compatible embedder)
he config llm -p deepseek -k sk-your-deepseek-key
he config embedder -p openai -k sk-your-openai-key

# Anthropic (LLM only — pair with an OpenAI-compatible embedder)
he config llm -p anthropic -k sk-your-anthropic-key
he config embedder -p openai -k sk-your-openai-key

# OrcaRouter (OpenAI-compatible gateway)
he config init -p orcarouter -k or-your-orcarouter-key

# Atlas Cloud (LLM only — pair with an OpenAI-compatible embedder)
he config llm -p atlascloud -k your-atlascloud-key
he config embedder -p openai -k sk-your-openai-key

# Runcrate (LLM and embedder on one key)
he config init -p runcrate -k your-runcrate-key

# Ollama (local; LLM and embedder on one endpoint, key value ignored)
he config init -p ollama -k ollama
# Cerebras (LLM only — pair with an OpenAI-compatible embedder)
he config llm -p cerebras -k your-cerebras-key
he config embedder -p openai -k sk-your-openai-key

# Mistral AI (LLM and embedder on one key)
he config init -p mistral -k your-mistral-key

# Moonshot / Kimi (LLM only — pair with an OpenAI-compatible embedder)
he config llm -p moonshot -k your-moonshot-key
# CloudGPU (LLM only — configure an embedding provider separately)
he config init -p cloudgpu -k your-cloudgpu-key
he config embedder -p openai -k sk-your-openai-key

# Jina AI (embedder only — pair it with any LLM provider)
he config llm -p openai -k sk-your-openai-key
he config embedder -p jina -k jina-your-key
# TrustedRouter (OpenAI-compatible gateway; LLM and embedder on one key)
he config init -p trustedrouter -k your-trustedrouter-key

# Google Gemini (LLM only — pair with an OpenAI-compatible embedder)
he config llm -p google -k your-google-api-key
he config embedder -p openai -k sk-your-openai-key
```

This saves the preset's default model and API URL automatically.

#### With custom base URL

```bash
he config init -p openai -k sk-your-key -u https://api.openai.com/v1
```

#### Interactive setup

```bash
he config init
# Prompts for model names and API keys step by step
```

---

## he config show

Display current configuration.

```bash
he config show
```

**Output:**

```
┌──────────────────────────────────────────────────────────────────┐
│                Hyper-Extract Configuration                       │
├──────────┬──────────┬─────────────────────┬──────────┬───────────┤
│ Service  │ Provider │ Model               │ API Key  │ Base URL  │
├──────────┼──────────┼─────────────────────┼──────────┼───────────┤
│ LLM      │ bailian  │ qwen3.6-plus        │ sk-xx... │ dashsc... │
│ Embedder │ bailian  │ text-embedding-v4   │ sk-xx... │ dashsc... │
└──────────┴──────────┴─────────────────────┴──────────┴───────────┘
```

---

## he config llm

Configure LLM settings individually.

```bash
he config llm [OPTIONS]
```

### Options

| Option | Short | Description |
|--------|-------|-------------|
| `--provider` | `-p` | Provider preset (e.g. `openai`, `anthropic`, `google`, `orcarouter`, `atlascloud`, `trustedrouter`, `runcrate`, `deepseek`, `bailian`, `ollama`, `vllm`) |
| `--provider` | `-p` | Provider preset (e.g. `openai`, `anthropic`, `google`, `orcarouter`, `atlascloud`, `trustedrouter`, `runcrate`, `moonshot`, `mistral`, `cerebras`, `deepseek`, `bailian`, `vllm`) |
| `--provider` | `-p` | Provider preset (e.g. `openai`, `anthropic`, `google`, `orcarouter`, `atlascloud`, `trustedrouter`, `runcrate`, `cloudgpu`, `deepseek`, `bailian`, `vllm`) |
| `--api-key` | `-k` | LLM API key |
| `--model` | `-m` | LLM model name |
| `--base-url` | `-u` | Custom API base URL |
| `--show` | — | Show current LLM configuration |
| `--unset` | — | Clear LLM configuration |

### Examples

```bash
# View LLM config
he config llm --show

# Update LLM model (OpenAI)
he config llm -p openai --model gpt-4o

# Update LLM model (Bailian)
he config llm -p bailian --model qwen-plus

# Configure local vLLM
he config llm -p vllm \
  --api-key dummy \
  --base-url http://localhost:8000/v1 \
  --model Qwen/Qwen3.5-9B

# Reset LLM config
he config llm --unset
```

---

## he config embedder

Configure embedder settings individually.

```bash
he config embedder [OPTIONS]
```

### Options

| Option | Short | Description |
|--------|-------|-------------|
| `--provider` | `-p` | Provider preset (e.g. `openai`, `anthropic`, `google`, `orcarouter`, `atlascloud`, `trustedrouter`, `runcrate`, `deepseek`, `bailian`, `ollama`, `vllm`) |
| `--provider` | `-p` | Provider preset (e.g. `openai`, `anthropic`, `google`, `orcarouter`, `atlascloud`, `trustedrouter`, `runcrate`, `moonshot`, `mistral`, `cerebras`, `deepseek`, `bailian`, `vllm`) |
| `--provider` | `-p` | Provider preset (e.g. `openai`, `anthropic`, `google`, `orcarouter`, `atlascloud`, `trustedrouter`, `runcrate`, `cloudgpu`, `deepseek`, `bailian`, `vllm`) |
| `--api-key` | `-k` | Embedder API key |
| `--model` | `-m` | Embedder model name |
| `--base-url` | `-u` | Custom API base URL |
| `--show` | — | Show current embedder configuration |
| `--unset` | — | Clear embedder configuration |

### Examples

```bash
# View embedder config
he config embedder --show

# Use a larger OpenAI embedding model
he config embedder -p openai --model text-embedding-3-large

# Configure local vLLM embedder
he config embedder -p vllm \
  --api-key dummy \
  --base-url http://localhost:8001/v1 \
  --model BAAI/bge-m3

# Reset embedder config
he config embedder --unset
```

---

## Configuration File

Configuration is stored at:

- **Linux/macOS**: `~/.he/config.toml`
- **Windows**: `%USERPROFILE%\.he\config.toml`

### Examples

=== "Bailian (Alibaba Cloud)"

    ```toml
    [llm]
    provider = "bailian"
    model = "qwen3.6-plus"
    api_key = "sk-your-api-key"
    base_url = "https://dashscope.aliyuncs.com/compatible-mode/v1"

    [embedder]
    provider = "bailian"
    model = "text-embedding-v4"
    api_key = ""
    base_url = ""
    ```

=== "Local vLLM"

    ```toml
    [llm]
    provider = "vllm"
    model = "Qwen/Qwen3.5-9B"
    api_key = "dummy"
    base_url = "http://localhost:8000/v1"

    [embedder]
    provider = "vllm"
    model = "BAAI/bge-m3"
    api_key = "dummy"
    base_url = "http://localhost:8001/v1"
    ```

## Environment Variables

| Variable | Description |
|----------|-------------|
| `OPENAI_API_KEY` | API key fallback for LLM and embedder |
| `OPENAI_BASE_URL` | Custom API base URL fallback |

**Priority (highest first):** command-line flags → environment variables → config file → defaults.

---

## Troubleshooting

### "API key not found"

```bash
he config init -k your-api-key
```

Or:

```bash
export OPENAI_API_KEY=your-api-key
```

### "Configuration file not found"

```bash
he config init -k your-api-key
```

---

## See Also

- [Configuration Reference](../configuration.md) — Detailed configuration options
- [Installation Guide](../../getting-started/installation.md) — Initial setup
