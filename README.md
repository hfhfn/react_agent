# ReAct Agent 教学项目

一个渐进式的 ReAct（Reasoning + Acting）Agent 教学框架，从基础概念到高级集成，帮助你系统性地理解和构建 AI Agent。

## 项目特色

- **渐进式学习**：6 节课程从 TAO 基础到 MCP 协议集成，循序渐进
- **零配置起步**：课程 1-3 使用 MockLLM，无需 API key 即可运行
- **多后端支持**：支持 OpenAI 兼容 API（GPT/DeepSeek/智谱）和 Ollama 本地模型
- **完整工具链**：内置天气、航班、计算器、搜索等模拟工具
- **中文友好**：中文注释和文档，英文变量名

## 快速开始

### 环境要求

- Python >= 3.10
- 推荐使用虚拟环境

### 安装依赖

```bash
pip install openai pydantic pydantic-settings rich httpx aiohttp pytest
```

### 运行第一个课程

```bash
cd react_agent
python -m lessons.lesson_01_basic_tao.main
```

### 配置 LLM（可选，课程 4+ 需要）

```bash
cp .env.example .env
# 编辑 .env 填入你的 API key，并将 DEFAULT_LLM_BACKEND 改为 openai 或 ollama
```

## 课程目录

| 课程 | 主题 | 说明 | 需要 API Key |
|------|------|------|:---:|
| 01 | [TAO 循环基础](lessons/lesson_01_basic_tao/) | 手动构建 TAO 三元组，理解上下文管理 | ❌ |
| 02 | [工具系统](lessons/lesson_02_tools/) | 使用内置工具，编写自定义工具 | ❌ |
| 03 | [ReAct 引擎](lessons/lesson_03_react_engine/) | 用 MockLLM 运行完整 TAO 循环 | ❌ |
| 04 | [接入真实 LLM](lessons/lesson_04_real_llm/) | 配置 OpenAI/Ollama，体验真实推理 | ✅ |
| 05 | [航班预订实战](lessons/lesson_05_flight_booking/) | 多工具协作，错误处理 | ❌ |
| 06 | [MCP 集成](lessons/lesson_06_mcp_integration/) | 工具注册发现，多 Agent 协作 | ❌ |

## 项目架构

```
react_agent/
├── react_agent/              # 核心库
│   ├── core/                 # 核心引擎
│   │   ├── base_tool.py      # 工具基类（BaseTool/ToolResult/ToolParameter）
│   │   ├── context_manager.py # TAO 轨迹管理与裁剪
│   │   ├── action_parser.py  # LLM 输出解析器
│   │   ├── prompt_templates.py # 提示词模板
│   │   └── react_engine.py   # ReAct 核心引擎（TAO 循环）
│   │
│   ├── llm/                  # LLM 客户端
│   │   ├── base_client.py    # 抽象基类
│   │   ├── mock_client.py    # 模拟客户端（教学/测试用）
│   │   ├── openai_client.py  # OpenAI 兼容 API
│   │   └── ollama_client.py  # Ollama 本地模型
│   │
│   ├── tools/                # 内置工具
│   │   ├── weather_tool.py   # 天气查询
│   │   ├── flight_tool.py    # 航班查询+预订
│   │   ├── calculator_tool.py # 计算器
│   │   ├── search_tool.py    # 模拟搜索
│   │   └── finish_tool.py    # 终止标记
│   │
│   ├── mcp/                  # MCP 协议集成
│   │   ├── tool_registry.py  # 工具注册与发现
│   │   ├── mcp_context_manager.py # MCP 上下文管理
│   │   ├── security.py       # 安全层
│   │   └── multi_agent.py    # 多 Agent 协作
│   │
│   ├── config/settings.py    # 配置管理
│   └── utils/                # 工具函数
│       ├── logger.py         # Rich 日志
│       └── display.py        # TAO 可视化
│
├── lessons/                  # 教学课程（6课）
├── tests/                    # 单元测试
└── reference/                # 参考资料
```

## 核心概念

### ReAct 框架

ReAct（Reasoning + Acting）通过交替进行推理和行动来解决问题：

```
用户问题 → 思维 → 行动 → 观察 → 思维 → 行动 → 观察 → ... → 最终答案
```

### TAO 三元组

```
思维（Thought）：分析当前情况，决定下一步
行动（Action）：调用工具，格式为 工具名[参数]
观察（Observation）：工具返回的结果
```

### 行动格式

```
行动：工具名[key=value, key2=value2]
```

示例：
```
行动：weather[city=北京]
行动：flight_search[origin=北京, destination=上海]
行动：calculator[expression=2+3*4]
行动：finish[最终答案内容]
```

## 运行测试

```bash
pytest tests/ -v
```

## 技术栈

- **Python 3.10+**
- **Pydantic v2** — 数据模型和配置管理
- **Rich** — 终端美化输出
- **OpenAI SDK** — LLM API 调用
- **httpx** — HTTP 客户端（Ollama）
- **pytest** — 单元测试

## 参考资料

- [ReAct: Synergizing Reasoning and Acting in Language Models](https://arxiv.org/abs/2210.03629)
- [Model Context Protocol (MCP)](https://modelcontextprotocol.io/)
