"""
测试工具基类和数据模型
"""

import pytest
from react_agent.core.base_tool import BaseTool, ToolParameter, ToolResult


class DummyTool(BaseTool):
    """测试用的虚拟工具"""

    @property
    def name(self) -> str:
        return "dummy"

    @property
    def description(self) -> str:
        return "测试用虚拟工具"

    @property
    def parameters(self) -> list[ToolParameter]:
        return [
            ToolParameter(name="query", type="string", description="查询内容", required=True),
            ToolParameter(name="limit", type="number", description="结果数量", required=False),
        ]

    def run(self, query: str = "", **kwargs) -> ToolResult:
        if not query:
            return ToolResult(success=False, error="query 不能为空")
        return ToolResult(success=True, output=f"结果: {query}")


class TestToolResult:
    """测试 ToolResult 模型"""

    def test_success_result(self):
        result = ToolResult(success=True, output="测试输出")
        assert result.success is True
        assert result.output == "测试输出"
        assert result.error is None
        assert str(result) == "测试输出"

    def test_error_result(self):
        result = ToolResult(success=False, error="出错了")
        assert result.success is False
        assert result.error == "出错了"
        assert "错误" in str(result)

    def test_empty_result(self):
        result = ToolResult(success=True, output="")
        assert result.success is True
        assert str(result) == ""


class TestToolParameter:
    """测试 ToolParameter 模型"""

    def test_required_param(self):
        param = ToolParameter(name="city", description="城市名")
        assert param.required is True
        assert param.type == "string"

    def test_optional_param(self):
        param = ToolParameter(name="limit", type="number", description="数量", required=False)
        assert param.required is False
        assert param.type == "number"


class TestBaseTool:
    """测试 BaseTool 基类"""

    def test_tool_properties(self):
        tool = DummyTool()
        assert tool.name == "dummy"
        assert tool.description == "测试用虚拟工具"
        assert len(tool.parameters) == 2

    def test_run_success(self):
        tool = DummyTool()
        result = tool.run(query="hello")
        assert result.success is True
        assert "hello" in result.output

    def test_run_empty_query(self):
        tool = DummyTool()
        result = tool.run(query="")
        assert result.success is False

    def test_validate_params_pass(self):
        tool = DummyTool()
        error = tool.validate_params(query="test")
        assert error is None

    def test_validate_params_missing_required(self):
        tool = DummyTool()
        error = tool.validate_params()
        assert error is not None
        assert "query" in error

    def test_get_description(self):
        tool = DummyTool()
        desc = tool.get_description()
        assert "dummy" in desc
        assert "query" in desc
        assert "必填" in desc
        assert "可选" in desc
