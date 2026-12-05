# 学习路径指南

## 推荐学习顺序

```
课程 01 → 课程 02 → 课程 03 → 课程 04 → 课程 05 → 课程 06
 基础概念    工具系统    引擎运行    真实LLM     实战案例    高级集成
```

## 课程详情

### 课程 01：TAO 循环基础
**前置条件**：无
**核心内容**：
- 理解 ReAct 框架的 Thought-Action-Observation 循环
- 手动构建 TAO 三元组
- 使用 ContextManager 管理推理轨迹
- 理解轨迹裁剪机制

**运行**：`python -m lessons.lesson_01_basic_tao.main`

---

### 课程 02：工具系统
**前置条件**：课程 01
**核心内容**：
- 使用内置工具（天气、计算器、航班、搜索）
- 理解 BaseTool 接口规范
- 编写自定义工具
- 工具参数验证和错误处理

**运行**：`python -m lessons.lesson_02_tools.main`

---

### 课程 03：ReAct 引擎
**前置条件**：课程 02
**核心内容**：
- 使用 MockLLM 运行完整的 TAO 循环
- 理解引擎的编排流程
- 使用 on_step 回调观察推理过程
- 天气查询和航班预订两个完整场景

**运行**：`python -m lessons.lesson_03_react_engine.main`

---

### 课程 04：接入真实 LLM
**前置条件**：课程 03 + API Key 或 Ollama
**核心内容**：
- 配置 OpenAI 兼容 API（支持 DeepSeek、智谱等）
- 配置 Ollama 本地模型
- 体验真实 LLM 驱动的推理
- 无 API Key 时自动回退到 MockLLM

**运行**：`python -m lessons.lesson_04_real_llm.main`

---

### 课程 05：航班预订实战
**前置条件**：课程 04
**核心内容**：
- 完整的航班预订流程（查询→选择→预订→确认）
- 异常处理场景（航班满座时的替代方案）
- 多工具协作和动态决策
- 推理轨迹的完整可视化

**运行**：`python -m lessons.lesson_05_flight_booking.main`

---

### 课程 06：MCP 协议集成
**前置条件**：课程 05
**核心内容**：
- MCP 工具注册与发现（JSON Schema 格式）
- 安全管理（API Key 认证、请求限流）
- 多 Agent 协作（能力匹配、任务分配）

**运行**：
```bash
python -m lessons.lesson_06_mcp_integration.main
python -m lessons.lesson_06_mcp_integration.multi_agent_demo
```

## 常见问题

**Q: 没有 API Key 能学习吗？**
A: 可以！课程 01-03 和 05 使用 MockLLM，完全不需要 API Key。课程 04 会自动回退到 MockLLM 模式。

**Q: 支持哪些 LLM？**
A: 任何 OpenAI 兼容的 API（OpenAI、DeepSeek、智谱、月之暗面等），以及通过 Ollama 部署的本地模型（Qwen、LLaMA、Mistral 等）。

**Q: 工具中的数据是真实的吗？**
A: 不是。所有工具使用模拟数据，保证教学环境的可重复性和无外部依赖。
