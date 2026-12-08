# he config

管理 Hyper-Extract 的 LLM 和嵌入模型配置。

---

## 概要

```bash
he config [COMMAND] [OPTIONS]
```

## 命令

| 命令 | 描述 |
|---------|-------------|
| `init` | 初始化配置（使用 provider preset 自动填充模型和地址） |
| `show` | 显示当前配置 |
| `llm` | 配置 LLM 设置 |
| `embedder` | 配置嵌入模型设置 |

---

## he config init

初始化配置。这是**懒人一键配置** —— 只要传入 `-p` 和 `-k`，就会自动使用内置 preset 默认值，无需任何交互：

- **OpenAI preset**: `gpt-4o-mini` + `text-embedding-3-small`
- **百炼 preset**: `qwen3.6-plus` + `text-embedding-v4`
- **DeepSeek preset**: `deepseek-v4-flash`（仅 LLM —— 无嵌入预设）
- **Anthropic preset**: `claude-opus-4-8`（仅 LLM —— 无嵌入预设，请搭配 OpenAI 兼容嵌入器）
- **OrcaRouter preset**: `orcarouter/auto`（OpenAI 兼容网关；密钥 `ORCAROUTER_API_KEY`）
- **Atlas Cloud preset**: `deepseek-ai/deepseek-v4-flash`（仅 LLM —— 无嵌入预设，请搭配 OpenAI 兼容嵌入器；密钥 `ATLASCLOUD_API_KEY`）
- **Runcrate preset**: `deepseek-ai/DeepSeek-V4.1-Flash` + `BAAI/bge-m3`（LLM 与嵌入器共用一个密钥 `RUNCRATE_API_KEY`）
- **Ollama preset**: `gpt-oss:20b` + `embeddinggemma`，地址 `http://localhost:11434/v1`（本地运行；密钥必填但会被忽略，可传任意值，如 `-k ollama`）
- **Cerebras preset**: `qwen-3.8-27b`（仅 LLM —— 无嵌入预设，请搭配 OpenAI 兼容嵌入器；密钥 `CEREBRAS_API_KEY`）
- **Mistral AI preset**: `mistral-large-latest` + `mistral-embed`（LLM 与嵌入器共用一个密钥 `MISTRAL_API_KEY`）
- **Moonshot (Kimi) preset**: `kimi-k3.1-pro`（仅 LLM —— 无嵌入预设，请搭配 OpenAI 兼容嵌入器；密钥 `MOONSHOT_API_KEY`）
- **CloudGPU preset**: `deepseek-v4.1-flash`（仅 LLM —— 无嵌入预设，请单独配置嵌入模型；密钥 `CLOUDGPU_API_KEY`）
- **Jina AI preset**: `jina-embeddings-v5-text-small`（仅嵌入 —— 无 LLM，请搭配任意 LLM provider；密钥 `JINA_API_KEY`）
- **TrustedRouter preset**: `deepseek/deepseek-v4-flash` + `openai/text-embedding-3-small`（OpenAI 兼容网关；LLM 与嵌入器共用一个密钥 `TRUSTEDROUTER_API_KEY`）
- **Inference.net preset**: `deepseek-v4.1-flash`（仅 LLM，请搭配 OpenAI 兼容嵌入器；密钥 `INFERENCE_API_KEY` 或 `INFERENCENET_API_KEY`）
- **Google Gemini preset**: `gemini-3.8-flash`（仅 LLM —— 无嵌入预设，请搭配 OpenAI 兼容嵌入器；别名 `gemini`）

```bash
he config init [OPTIONS]
```

### 选项

| 选项 | 简写 | 描述 |
|--------|-------|-------------|
| `--provider` | `-p` | 提供商 preset (`openai` / `anthropic` / `google` / `orcarouter` / `atlascloud` / `trustedrouter` / `runcrate` / `moonshot` / `mistral` / `cerebras` / `deepseek` / `bailian` / `ollama` / `vllm`) |
| `--provider` | `-p` | 提供商 preset (`openai` / `anthropic` / `google` / `orcarouter` / `atlascloud` / `trustedrouter` / `runcrate` / `cloudgpu` / `deepseek` / `bailian` / `vllm`) |
| `--api-key` | `-k` | LLM 和嵌入模型的 API 密钥 |
| `--base-url` | `-u` | 自定义 API 基础 URL（可选） |

### 示例

#### 懒人一键配置（推荐）

```bash
# OpenAI
he config init -p openai -k sk-your-api-key-here

# 百炼（阿里云）
he config init -p bailian -k sk-your-api-key-here

# DeepSeek（仅 LLM —— 请搭配 OpenAI 兼容嵌入器）
he config llm -p deepseek -k sk-your-deepseek-key
he config embedder -p openai -k sk-your-openai-key

# Anthropic（仅 LLM —— 请搭配 OpenAI 兼容嵌入器）
he config llm -p anthropic -k sk-your-anthropic-key
he config embedder -p openai -k sk-your-openai-key

# OrcaRouter（OpenAI 兼容网关）
he config init -p orcarouter -k or-your-orcarouter-key

# Atlas Cloud（仅 LLM —— 请搭配 OpenAI 兼容嵌入器）
he config llm -p atlascloud -k your-atlascloud-key
he config embedder -p openai -k sk-your-openai-key

# Runcrate（LLM 与嵌入器共用一个密钥）
he config init -p runcrate -k your-runcrate-key

# Ollama（本地运行；LLM 与嵌入器共用一个端点，密钥值会被忽略）
he config init -p ollama -k ollama
# Cerebras（仅 LLM —— 请搭配 OpenAI 兼容嵌入器）
he config llm -p cerebras -k your-cerebras-key
he config embedder -p openai -k sk-your-openai-key

# Mistral AI（LLM 与嵌入器共用一个密钥）
he config init -p mistral -k your-mistral-key

# Moonshot 月之暗面 / Kimi（仅 LLM —— 请搭配 OpenAI 兼容嵌入器）
he config llm -p moonshot -k your-moonshot-key
# CloudGPU（仅 LLM —— 请单独配置嵌入模型）
he config init -p cloudgpu -k your-cloudgpu-key
he config embedder -p openai -k sk-your-openai-key

# Jina AI（仅嵌入 —— 请搭配任意 LLM provider）
he config llm -p openai -k sk-your-openai-key
he config embedder -p jina -k jina-your-key
# TrustedRouter（OpenAI 兼容网关；LLM 与嵌入器共用一个密钥）
he config init -p trustedrouter -k your-trustedrouter-key

# Inference.net（仅 LLM，请搭配 OpenAI 兼容嵌入器）
he config llm -p inferencenet -k your-inference-api-key
he config embedder -p openai -k sk-your-openai-key

# Google Gemini（仅 LLM —— 请搭配 OpenAI 兼容嵌入器）
he config llm -p google -k your-google-api-key
he config embedder -p openai -k sk-your-openai-key
```

执行后会自动保存对应 preset 的默认模型和 API 地址。

#### 使用自定义基础 URL

```bash
he config init -p openai -k sk-your-key -u https://api.openai.com/v1
```

#### 交互式初始化

```bash
he config init
# 按步骤交互式输入模型名称和 API 密钥
```

---

## he config show

显示当前配置。

```bash
he config show
```

**输出示例：**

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

单独配置 LLM 设置。

```bash
he config llm [OPTIONS]
```

### 选项

| 选项 | 简写 | 描述 |
|--------|-------|-------------|
| `--provider` | `-p` | 提供商 preset（如 `openai`、`anthropic`、`google`、`orcarouter`、`atlascloud`、`trustedrouter`、`runcrate`、`deepseek`、`bailian`、`ollama`、`vllm`） |
| `--provider` | `-p` | 提供商 preset（如 `openai`、`anthropic`、`google`、`orcarouter`、`atlascloud`、`trustedrouter`、`runcrate`、`moonshot`、`mistral`、`cerebras`、`deepseek`、`bailian`、`vllm`） |
| `--provider` | `-p` | 提供商 preset（如 `openai`、`anthropic`、`google`、`orcarouter`、`atlascloud`、`trustedrouter`、`runcrate`、`cloudgpu`、`deepseek`、`bailian`、`vllm`） |
| `--api-key` | `-k` | LLM API 密钥 |
| `--model` | `-m` | LLM 模型名称 |
| `--base-url` | `-u` | 自定义 API 基础 URL |
| `--show` | — | 查看当前 LLM 配置 |
| `--unset` | — | 清除 LLM 配置 |

### 示例

```bash
# 查看 LLM 配置
he config llm --show

# 修改 LLM 模型（OpenAI）
he config llm -p openai --model gpt-4o

# 修改 LLM 模型（百炼）
he config llm -p bailian --model qwen-plus

# 配置本地 vLLM
he config llm -p vllm \
  --api-key dummy \
  --base-url http://localhost:8000/v1 \
  --model Qwen/Qwen3.5-9B

# 重置 LLM 配置
he config llm --unset
```

---

## he config embedder

单独配置嵌入模型设置。

```bash
he config embedder [OPTIONS]
```

### 选项

| 选项 | 简写 | 描述 |
|--------|-------|-------------|
| `--provider` | `-p` | 提供商 preset（如 `openai`、`anthropic`、`google`、`orcarouter`、`atlascloud`、`trustedrouter`、`runcrate`、`deepseek`、`bailian`、`ollama`、`vllm`） |
| `--provider` | `-p` | 提供商 preset（如 `openai`、`anthropic`、`google`、`orcarouter`、`atlascloud`、`trustedrouter`、`runcrate`、`moonshot`、`mistral`、`cerebras`、`deepseek`、`bailian`、`vllm`） |
| `--provider` | `-p` | 提供商 preset（如 `openai`、`anthropic`、`google`、`orcarouter`、`atlascloud`、`trustedrouter`、`runcrate`、`cloudgpu`、`deepseek`、`bailian`、`vllm`） |
| `--api-key` | `-k` | 嵌入模型 API 密钥 |
| `--model` | `-m` | 嵌入模型名称 |
| `--base-url` | `-u` | 自定义 API 基础 URL |
| `--show` | — | 查看当前嵌入模型配置 |
| `--unset` | — | 清除嵌入模型配置 |

### 示例

```bash
# 查看嵌入模型配置
he config embedder --show

# 使用 OpenAI 更大的嵌入模型
he config embedder -p openai --model text-embedding-3-large

# 配置本地 vLLM 嵌入
he config embedder -p vllm \
  --api-key dummy \
  --base-url http://localhost:8001/v1 \
  --model BAAI/bge-m3

# 重置嵌入模型配置
he config embedder --unset
```

---

## 配置文件

配置存储在：

- **Linux/macOS**: `~/.he/config.toml`
- **Windows**: `%USERPROFILE%\.he\config.toml`

### 配置示例

=== "百炼 (阿里云)"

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

=== "本地 vLLM"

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

## 环境变量

| 变量 | 描述 |
|----------|-------------|
| `OPENAI_API_KEY` | LLM 和嵌入模型的 API 密钥备用方案 |
| `OPENAI_BASE_URL` | 自定义 API 基础 URL 备用方案 |

**优先级（从高到低）：** 命令行参数 → 环境变量 → 配置文件 → 默认值。

---

## 故障排除

### "未找到 API 密钥"

```bash
he config init -k your-api-key
```

或：

```bash
export OPENAI_API_KEY=your-api-key
```

### "未找到配置文件"

```bash
he config init -k your-api-key
```

---

## 另请参见

- [配置参考](../configuration.md) — 详细配置选项说明
- [安装指南](../../getting-started/installation.md) — 初始安装步骤
