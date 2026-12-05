"""
测试各个内置工具
"""

import pytest
from react_agent.tools.weather_tool import WeatherTool
from react_agent.tools.calculator_tool import CalculatorTool
from react_agent.tools.flight_tool import FlightSearchTool, FlightBookTool
from react_agent.tools.search_tool import SearchTool
from react_agent.tools.finish_tool import FinishTool


class TestWeatherTool:
    """测试天气工具"""

    def setup_method(self):
        self.tool = WeatherTool()

    def test_query_known_city(self):
        result = self.tool.run(city="北京")
        assert result.success is True
        assert "晴" in result.output
        assert "25" in result.output

    def test_query_unknown_city(self):
        result = self.tool.run(city="纽约")
        assert result.success is False
        assert "未找到" in result.error

    def test_empty_city(self):
        result = self.tool.run()
        assert result.success is False

    def test_partial_match(self):
        result = self.tool.run(city="上海市")
        assert result.success is True


class TestCalculatorTool:
    """测试计算器工具"""

    def setup_method(self):
        self.tool = CalculatorTool()

    def test_basic_addition(self):
        result = self.tool.run(expression="2+3")
        assert result.success is True
        assert "5" in result.output

    def test_complex_expression(self):
        result = self.tool.run(expression="(10-3)*2")
        assert result.success is True
        assert "14" in result.output

    def test_division_by_zero(self):
        result = self.tool.run(expression="1/0")
        assert result.success is False
        assert "除零" in result.error

    def test_empty_expression(self):
        result = self.tool.run()
        assert result.success is False

    def test_unsafe_expression(self):
        """测试安全性：不允许执行任意代码"""
        result = self.tool.run(expression="__import__('os')")
        assert result.success is False


class TestFlightTools:
    """测试航班工具"""

    def test_search_existing_route(self):
        tool = FlightSearchTool()
        result = tool.run(origin="北京", destination="上海")
        assert result.success is True
        assert "CA1234" in result.output

    def test_search_nonexistent_route(self):
        tool = FlightSearchTool()
        result = tool.run(origin="北京", destination="纽约")
        assert result.success is False

    def test_search_missing_params(self):
        tool = FlightSearchTool()
        result = tool.run()
        assert result.success is False

    def test_book_existing_flight(self):
        tool = FlightBookTool()
        result = tool.run(flight_no="CA1234", passenger="测试用户")
        assert result.success is True
        assert "预订成功" in result.output

    def test_book_missing_passenger(self):
        tool = FlightBookTool()
        result = tool.run(flight_no="CA1234")
        assert result.success is False

    def test_book_nonexistent_flight(self):
        tool = FlightBookTool()
        result = tool.run(flight_no="XX9999", passenger="测试")
        assert result.success is False


class TestSearchTool:
    """测试搜索工具"""

    def setup_method(self):
        self.tool = SearchTool()

    def test_search_known_keyword(self):
        result = self.tool.run(query="ReAct")
        assert result.success is True
        assert "ReAct" in result.output

    def test_search_unknown_keyword(self):
        result = self.tool.run(query="xyznotexist")
        assert result.success is True  # 搜索不到也返回成功
        assert "未找到" in result.output

    def test_empty_query(self):
        result = self.tool.run()
        assert result.success is False


class TestFinishTool:
    """测试终止工具"""

    def test_finish_with_answer(self):
        tool = FinishTool()
        result = tool.run(answer="最终答案")
        assert result.success is True
        assert "最终答案" in result.output

    def test_finish_with_query(self):
        tool = FinishTool()
        result = tool.run(query="备用答案")
        assert result.success is True
