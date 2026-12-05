# 课程 06：MCP 协议集成（高级）

## 学习目标

- 理解 MCP（Model Context Protocol）协议的核心概念
- 掌握工具注册与发现机制
- 了解多 Agent 协作的基本模式

## 核心概念

### 什么是 MCP？

MCP（Model Context Protocol）是一种标准化的协议，定义了 LLM 与外部工具之间的通信方式。
它解决了以下问题：
- **工具注册与发现**：统一的工具注册中心
- **标准化接口**：JSON Schema 描述工具参数
- **安全管理**：鉴权和限流机制
- **多 Agent 协作**：多个 Agent 共享工具和信息

### 本课架构

```
ToolRegistry（工具注册中心）
    ├── 注册工具（JSON Schema 格式）
    ├── 发现工具（按名称或能力搜索）
    └── 调用工具（统一调用接口）

SecurityManager（安全管理）
    ├── API Key 验证
    └── 请求限流

MultiAgentCoordinator（多 Agent 协作）
    ├── Agent 注册
    ├── 能力匹配
    └── 任务分配
```

## 运行方式

```bash
cd react_agent
python -m lessons.lesson_06_mcp_integration.main
python -m lessons.lesson_06_mcp_integration.multi_agent_demo
```

## 本课要点

- MCP 提供了工具的标准化描述和调用方式
- 工具注册中心实现了工具的集中管理
- 多 Agent 协作可以让不同专长的 Agent 共同完成复杂任务
