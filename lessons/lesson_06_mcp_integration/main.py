"""
课程 06：MCP 协议集成

本课演示 MCP（Model Context Protocol）的核心概念：
1. 工具注册与发现
2. JSON Schema 格式的工具描述
3. 安全管理（鉴权和限流）

运行方式：
    cd react_agent
    python -m lessons.lesson_06_mcp_integration.main
"""

import sys
import os

sys.path.insert(0, os.path.dirname(os.path.dirname(os.path.dirname(os.path.abspath(__file__)))))

from react_agent.mcp.tool_registry import MCPToolSchema, ToolRegistry
from react_agent.mcp.security import SecurityManager
from react_agent.tools.weather_tool import WeatherTool
from react_agent.tools.calculator_tool import CalculatorTool
from react_agent.tools.flight_tool import FlightSearchTool
from react_agent.utils.logger import console, log_info, log_success, log_error

import json


def main():
    """课程 06 主函数：MCP 协议集成"""
    console.rule("[bold magenta]课程 06：MCP 协议集成[/bold magenta]")
    log_info("本课演示 MCP 的工具注册、发现和安全管理\n")

    # ========== 第一部分：工具注册与发现 ==========
    log_info("📖 第一部分：工具注册与发现")
    print()

    # 创建工具注册中心
    registry = ToolRegistry()

    # 注册内置工具
    tools = [WeatherTool(), CalculatorTool(), FlightSearchTool()]
    for tool in tools:
        registry.register_from_base_tool(tool)
        log_info(f"  已注册工具: {tool.name}")

    print()

    # 查看注册的工具列表
    all_tools = registry.list_tools()
    log_info(f"已注册 {len(all_tools)} 个工具：")
    for name in all_tools:
        schema = registry.get_tool_schema(name)
        if schema:
            console.print(f"  [green]{name}[/green]: {schema.description}")
    print()

    # 查看工具的 JSON Schema
    log_info("工具的 JSON Schema 描述（MCP 标准格式）：")
    weather_schema = registry.get_tool_schema("weather")
    if weather_schema:
        schema_dict = weather_schema.to_json_schema()
        console.print_json(json.dumps(schema_dict, ensure_ascii=False, indent=2))
    print()

    # 搜索工具
    log_info("按关键词搜索工具：")
    results = registry.search_tools("天气")
    log_info(f"  搜索 '天气'：{[r for r in results]}")
    results = registry.search_tools("计算")
    log_info(f"  搜索 '计算'：{[r for r in results]}")
    print()

    # 调用工具
    log_info("通过注册中心调用工具：")
    result = registry.invoke_tool("weather", city="北京")
    console.print(f"  weather(city=北京) → {result}")
    result = registry.invoke_tool("calculator", expression="2**10")
    console.print(f"  calculator(expression=2**10) → {result}")
    print()

    # ========== 第二部分：安全管理 ==========
    log_info("📖 第二部分：安全管理")
    print()

    security = SecurityManager(
        valid_api_keys={"key-001", "key-002"},
        rate_limit=3,  # 每分钟3次
    )

    # 认证测试
    log_info("API Key 认证测试：")
    log_info(f"  key-001 验证: {security.authenticate('key-001')}")
    log_info(f"  invalid-key 验证: {security.authenticate('invalid-key')}")
    print()

    # 限流测试
    log_info("请求限流测试（限制每分钟3次）：")
    for i in range(5):
        allowed = security.check_rate_limit("user-1")
        status = "✅ 允许" if allowed else "❌ 限流"
        log_info(f"  第 {i+1} 次请求: {status}")
    print()

    log_success("课程 06 完成！你已经了解了 MCP 协议的核心概念。")
    log_info("运行 multi_agent_demo.py 查看多 Agent 协作演示")


if __name__ == "__main__":
    main()
