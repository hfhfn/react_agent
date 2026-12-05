"""
工具基类模块 - 定义所有工具的标准接口

ReAct Agent 中的工具是 Agent 与外部世界交互的桥梁。
每个工具都需要：
1. 声明自己的名称和描述（供 LLM 理解何时使用）
2. 声明参数格式（供 LLM 生成正确的调用参数）
3. 实现 run() 方法（实际执行逻辑）
"""

from abc import ABC, abstractmethod
from pydantic import BaseModel, Field
from typing import Any, Optional


class ToolParameter(BaseModel):
    """工具参数定义

    描述工具接受的单个参数的元信息，用于生成工具描述供 LLM 参考。

    示例:
        ToolParameter(name="city", type="string", description="城市名称", required=True)
    """

    name: str = Field(description="参数名称")
    type: str = Field(default="string", description="参数类型: string, number, boolean")
    description: str = Field(description="参数说明")
    required: bool = Field(default=True, description="是否必填")


class ToolResult(BaseModel):
    """工具执行结果

    封装工具执行后的返回值，统一成功和失败的结果格式。

    示例:
        # 成功结果
        ToolResult(success=True, output="北京当前温度：25°C")
        # 失败结果
        ToolResult(success=False, error="未找到该城市的天气数据")
    """

    success: bool = Field(description="执行是否成功")
    output: str = Field(default="", description="执行输出内容")
    error: Optional[str] = Field(default=None, description="错误信息（失败时）")

    def __str__(self) -> str:
        """字符串表示，用于插入 LLM 上下文"""
        if self.success:
            return self.output
        return f"错误: {self.error}"


class BaseTool(ABC):
    """工具抽象基类

    所有工具必须继承此类并实现以下方法：
    - name: 工具名称（英文，LLM 用于识别）
    - description: 工具描述（中文，解释工具用途）
    - parameters: 参数列表
    - run(): 执行逻辑

    使用示例:
        class MyTool(BaseTool):
            @property
            def name(self) -> str:
                return "my_tool"

            @property
            def description(self) -> str:
                return "我的自定义工具"

            @property
            def parameters(self) -> list[ToolParameter]:
                return [ToolParameter(name="query", description="查询内容")]

            def run(self, **kwargs) -> ToolResult:
                return ToolResult(success=True, output=f"结果: {kwargs['query']}")
    """

    @property
    @abstractmethod
    def name(self) -> str:
        """工具名称（英文标识符，如 'weather', 'calculator'）"""
        ...

    @property
    @abstractmethod
    def description(self) -> str:
        """工具功能描述（供 LLM 理解何时使用该工具）"""
        ...

    @property
    @abstractmethod
    def parameters(self) -> list[ToolParameter]:
        """工具接受的参数列表"""
        ...

    @abstractmethod
    def run(self, **kwargs: Any) -> ToolResult:
        """执行工具逻辑

        Args:
            **kwargs: 工具参数，键名对应 parameters 中定义的 name

        Returns:
            ToolResult: 执行结果
        """
        ...

    def validate_params(self, **kwargs: Any) -> Optional[str]:
        """验证参数是否满足要求

        Returns:
            None 表示验证通过，否则返回错误信息字符串
        """
        for param in self.parameters:
            if param.required and param.name not in kwargs:
                return f"缺少必填参数: {param.name}"
        return None

    def get_description(self) -> str:
        """生成供 LLM 使用的工具描述文本

        格式示例:
            weather: 查询指定城市的天气信息
              参数:
              - city (string, 必填): 城市名称
        """
        lines = [f"{self.name}: {self.description}"]
        if self.parameters:
            lines.append("  参数:")
            for param in self.parameters:
                required_str = "必填" if param.required else "可选"
                lines.append(
                    f"  - {param.name} ({param.type}, {required_str}): {param.description}"
                )
        return "\n".join(lines)
