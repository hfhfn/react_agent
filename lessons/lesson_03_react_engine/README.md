# 课程 03：ReAct 引擎 - 完整推理循环

## 学习目标

- 理解 ReAct 引擎的完整工作流程
- 使用 MockLLM 运行完整的 TAO 循环
- 观察引擎如何协调 LLM、工具和上下文管理器

## 核心概念

### ReAct 引擎工作流程

```
用户问题 → [构建提示词] → [调用LLM] → [解析输出] → [执行工具] → [更新上下文]
                ↑                                                    ↓
                └────────────── 循环直到 finish ──────────────────────┘
```

### MockLLM 的作用

MockLLM 按预设的响应序列返回，让我们无需 API key 就能体验完整的 ReAct 流程。
这对于理解引擎的运行机制非常有帮助。

## 运行方式

```bash
cd react_agent
python -m lessons.lesson_03_react_engine.main
```

## 本课要点

- ReActEngine 是核心编排器，协调所有组件
- on_step 回调可以实时观察每一步推理
- finish 工具触发循环终止
- max_steps 防止无限循环
