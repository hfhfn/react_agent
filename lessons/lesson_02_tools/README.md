# 课程 02：工具系统

## 学习目标

- 理解 ReAct Agent 中工具的角色
- 学会使用内置工具（天气、计算器、搜索等）
- 掌握自定义工具的编写方法

## 核心概念

### 工具是 Agent 的"手脚"

如果说 LLM 是 Agent 的"大脑"，那么工具就是 Agent 的"手脚"。
工具让 Agent 能够与外部世界交互，获取实时信息和执行操作。

### 工具接口

每个工具需要定义：
- `name`: 英文标识符（LLM 用来调用）
- `description`: 功能描述（LLM 用来判断何时使用）
- `parameters`: 参数列表（LLM 用来生成参数）
- `run()`: 执行逻辑

## 运行方式

```bash
cd react_agent
python -m lessons.lesson_02_tools.main
```

## 本课要点

- 所有工具继承 BaseTool 基类
- ToolResult 统一封装成功/失败结果
- validate_params() 用于参数验证
- get_description() 生成供 LLM 理解的描述文本
