# 课程 04：接入真实 LLM

## 学习目标

- 配置 OpenAI 兼容 API（支持 OpenAI、DeepSeek、智谱等）
- 配置 Ollama 本地模型
- 体验真实 LLM 驱动的 ReAct 推理

## 前提条件

至少满足以下之一：
- 拥有 OpenAI API key（或 DeepSeek、智谱等兼容 API 的 key）
- 本地安装了 Ollama 并拉取了模型

## 配置方式

### 方式一：OpenAI 兼容 API

1. 复制 `.env.example` 为 `.env`
2. 填入你的 API key：

```env
OPENAI_API_KEY=sk-your-actual-key
OPENAI_BASE_URL=https://api.openai.com/v1
DEFAULT_MODEL=gpt-4o-mini
DEFAULT_LLM_BACKEND=openai
```

如果使用 DeepSeek：
```env
OPENAI_API_KEY=sk-your-deepseek-key
OPENAI_BASE_URL=https://api.deepseek.com/v1
DEFAULT_MODEL=deepseek-chat
DEFAULT_LLM_BACKEND=openai
```

### 方式二：Ollama 本地模型

```bash
# 安装 Ollama 后
ollama pull qwen2.5:7b
ollama serve
```

```env
OLLAMA_BASE_URL=http://localhost:11434
DEFAULT_MODEL=qwen2.5:7b
DEFAULT_LLM_BACKEND=ollama
```

## 运行方式

```bash
cd react_agent
python -m lessons.lesson_04_real_llm.main
```

## 本课要点

- OpenAIClient 通过 base_url 切换不同的 API 后端
- OllamaClient 调用本地 Ollama 服务
- 真实 LLM 的输出可能不完全遵循格式，引擎需要容错处理
