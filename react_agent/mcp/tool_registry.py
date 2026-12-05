"""
MCP 工具注册中心 - 工具的注册、发现和调用

实现 MCP 协议中的工具管理功能：
- 使用 JSON Schema 格式描述工具接口
- 支持工具注册、搜索和统一调用
- 可以从 BaseTool 自动转换为 MCP 格式
"""

from dataclasses import dataclass, field
from typing import Any, Optional

from react_agent.core.base_tool import BaseTool, ToolResult


@dataclass
class MCPToolSchema:
    """MCP 工具描述（JSON Schema 格式）

    遵循 MCP 协议规范，使用 JSON Schema 描述工具的输入参数。

    Attributes:
        name: 工具名称
        description: 工具描述
        input_schema: 输入参数的 JSON Schema
        tool_instance: 关联的 BaseTool 实例（用于实际执行）
    """

    name: str
    description: str
    input_schema: dict = field(default_factory=dict)
    tool_instance: Optional[BaseTool] = field(default=None, repr=False)

    def to_json_schema(self) -> dict:
        """转换为标准的 MCP JSON Schema 格式"""
        return {
            "name": self.name,
            "description": self.description,
            "inputSchema": {
                "type": "object",
                "properties": self.input_schema.get("properties", {}),
                "required": self.input_schema.get("required", []),
            },
        }


class ToolRegistry:
    """MCP 工具注册中心

    提供工具的注册、发现和调用功能。
    是 MCP 协议中 Server 端工具管理的核心组件。

    使用示例:
        registry = ToolRegistry()
        registry.register_from_base_tool(WeatherTool())
        result = registry.invoke_tool("weather", city="北京")
    """

    def __init__(self):
        self._tools: dict[str, MCPToolSchema] = {}

    def register(self, schema: MCPToolSchema) -> None:
        """注册一个工具

        Args:
            schema: 工具的 MCP Schema 描述
        """
        self._tools[schema.name] = schema

    def register_from_base_tool(self, tool: BaseTool) -> None:
        """从 BaseTool 实例自动生成 MCP Schema 并注册

        自动将 BaseTool 的参数定义转换为 JSON Schema 格式。

        Args:
            tool: BaseTool 实例
        """
        # 将 ToolParameter 转换为 JSON Schema properties
        properties = {}
        required = []
        for param in tool.parameters:
            type_mapping = {
                "string": "string",
                "number": "number",
                "boolean": "boolean",
                "int": "integer",
                "integer": "integer",
                "float": "number",
            }
            properties[param.name] = {
                "type": type_mapping.get(param.type, "string"),
                "description": param.description,
            }
            if param.required:
                required.append(param.name)

        schema = MCPToolSchema(
            name=tool.name,
            description=tool.description,
            input_schema={"properties": properties, "required": required},
            tool_instance=tool,
        )
        self.register(schema)

    def get_tool_schema(self, name: str) -> Optional[MCPToolSchema]:
        """获取工具的 Schema 描述"""
        return self._tools.get(name)

    def list_tools(self) -> list[str]:
        """列出所有已注册的工具名称"""
        return list(self._tools.keys())

    def search_tools(self, keyword: str) -> list[str]:
        """按关键词搜索工具

        在工具名称和描述中搜索匹配的关键词。

        Args:
            keyword: 搜索关键词

        Returns:
            匹配的工具名称列表
        """
        results = []
        keyword_lower = keyword.lower()
        for name, schema in self._tools.items():
            if (keyword_lower in name.lower()
                    or keyword_lower in schema.description.lower()):
                results.append(name)
        return results

    def invoke_tool(self, name: str, **kwargs: Any) -> ToolResult:
        """调用已注册的工具

        Args:
            name: 工具名称
            **kwargs: 工具参数

        Returns:
            ToolResult: 工具执行结果
        """
        schema = self._tools.get(name)
        if schema is None:
            return ToolResult(
                success=False,
                error=f"工具 '{name}' 未注册",
            )

        if schema.tool_instance is None:
            return ToolResult(
                success=False,
                error=f"工具 '{name}' 没有关联的执行实例",
            )

        try:
            return schema.tool_instance.run(**kwargs)
        except Exception as e:
            return ToolResult(success=False, error=f"工具执行异常: {e}")
