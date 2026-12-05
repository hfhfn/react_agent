# 课程 01：TAO 循环基础

## 学习目标

- 理解 ReAct 框架的核心思想：推理（Reasoning）+ 行动（Acting）
- 掌握 TAO 三元组的概念：思维（Thought）→ 行动（Action）→ 观察（Observation）
- 学会使用 ContextManager 管理推理轨迹

## 核心概念

### 什么是 ReAct？

ReAct 是一种让大语言模型（LLM）通过"思考-行动-观察"循环来解决复杂问题的框架。
与传统的 LLM 直接生成答案不同，ReAct 让模型：

1. **思维（Thought）**：分析当前情况，推理下一步该做什么
2. **行动（Action）**：调用外部工具（如搜索、计算、查询等）
3. **观察（Observation）**：获取工具返回的结果，作为下一轮推理的依据

### TAO 三元组

每一轮推理都产生一个 TAO 三元组：

```
思维：用户想知道北京的天气，我需要调用天气查询工具
行动：weather[city=北京]
观察：北京天气：晴，25°C，湿度40%
```

## 运行方式

```bash
cd react_agent
python -m lessons.lesson_01_basic_tao.main
```

## 本课要点

- TAOStep 是推理的基本单元
- ContextManager 负责存储和管理轨迹
- 当轨迹过长时，自动裁剪早期内容
