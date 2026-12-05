"""
测试行动解析器
"""

import pytest
from react_agent.core.action_parser import ActionParser, ParsedAction


class TestActionParser:
    """测试 LLM 输出解析"""

    def setup_method(self):
        self.parser = ActionParser()

    def test_parse_standard_format(self):
        """测试标准中文格式"""
        text = "思维：需要查天气\n行动：weather[city=北京]"
        result = self.parser.parse(text)
        assert result.thought == "需要查天气"
        assert result.tool_name == "weather"
        assert result.tool_input == "city=北京"
        assert result.is_finish is False

    def test_parse_english_format(self):
        """测试英文格式"""
        text = "Thought: need weather\nAction: weather[city=Beijing]"
        result = self.parser.parse(text)
        assert result.thought == "need weather"
        assert result.tool_name == "weather"

    def test_parse_finish_action(self):
        """测试终止行动"""
        text = "思维：已经有答案了\n行动：finish[最终答案内容]"
        result = self.parser.parse(text)
        assert result.is_finish is True
        assert result.tool_input == "最终答案内容"

    def test_parse_empty_params(self):
        """测试空参数"""
        text = "思维：不需要参数\n行动：some_tool[]"
        result = self.parser.parse(text)
        assert result.tool_name == "some_tool"
        assert result.tool_input == ""

    def test_parse_no_action(self):
        """测试没有行动的情况"""
        text = "我觉得应该这样做..."
        result = self.parser.parse(text)
        assert result.tool_name == ""
        assert result.thought == text

    def test_parse_multi_params(self):
        """测试多参数"""
        text = "思维：查航班\n行动：flight_search[origin=北京, destination=上海]"
        result = self.parser.parse(text)
        assert result.tool_name == "flight_search"
        assert "origin=北京" in result.tool_input

    def test_raw_text_preserved(self):
        """测试原始文本保留"""
        text = "思维：test\n行动：tool[param]"
        result = self.parser.parse(text)
        assert result.raw_text == text


class TestParseToolInput:
    """测试工具参数解析"""

    def setup_method(self):
        self.parser = ActionParser()

    def test_key_value_format(self):
        """测试键值对格式"""
        params = self.parser.parse_tool_input("city=北京, date=2024-01-01")
        assert params["city"] == "北京"
        assert params["date"] == "2024-01-01"

    def test_single_value(self):
        """测试单值格式"""
        params = self.parser.parse_tool_input("北京")
        assert params["query"] == "北京"

    def test_empty_input(self):
        """测试空输入"""
        params = self.parser.parse_tool_input("")
        assert params == {}

    def test_expression_input(self):
        """测试表达式输入"""
        params = self.parser.parse_tool_input("expression=2+3*4")
        assert params["expression"] == "2+3*4"
