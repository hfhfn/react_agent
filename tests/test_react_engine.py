"""
测试 ReAct 引擎
"""

import pytest
from react_agent.core.react_engine import ReActEngine, ReActResult
from react_agent.core.context_manager import TAOStep
from react_agent.llm.mock_client import MockLLMClient
from react_agent.tools.weather_tool import WeatherTool
from react_agent.tools.calculator_tool import CalculatorTool
from react_agent.tools.finish_tool import FinishTool


class TestReActEngine:
    """测试 ReAct 推理引擎"""

    def _create_engine(self, responses: list[str], **kwargs) -> ReActEngine:
        """辅助方法：创建测试用引擎"""
        return ReActEngine(
            llm_client=MockLLMClient(responses),
            tools=[WeatherTool(), CalculatorTool(), FinishTool()],
            **kwargs,
        )

    def test_simple_weather_query(self):
        """测试简单的天气查询流程"""
        responses = [
            "思维：查天气\n行动：weather[city=北京]",
            "思维：已获取\n行动：finish[北京天气晴好]",
        ]
        engine = self._create_engine(responses)
        result = engine.run("北京天气？")

        assert result.success is True
        assert result.total_steps == 2
        assert "北京" in result.final_answer

    def test_finish_terminates_loop(self):
        """测试 finish 终止循环"""
        responses = [
            "思维：直接回答\n行动：finish[答案是42]",
        ]
        engine = self._create_engine(responses)
        result = engine.run("答案是什么？")

        assert result.success is True
        assert result.total_steps == 1
        assert "42" in result.final_answer

    def test_max_steps_limit(self):
        """测试最大步数限制"""
        # 只提供不会 finish 的响应
        responses = [
            "思维：继续查\n行动：weather[city=北京]",
        ] * 5
        engine = self._create_engine(responses, max_steps=3)
        result = engine.run("无限查询")

        assert result.success is False
        assert result.total_steps == 3

    def test_unknown_tool_handling(self):
        """测试未知工具处理"""
        responses = [
            "思维：用未知工具\n行动：unknown_tool[test]",
            "思维：换个工具\n行动：finish[用已知工具了]",
        ]
        engine = self._create_engine(responses)
        result = engine.run("测试")

        assert result.success is True
        # 第一步应该有错误信息
        assert len(result.trajectory) >= 1

    def test_on_step_callback(self):
        """测试步骤回调"""
        callback_steps = []

        def callback(step_num: int, step: TAOStep) -> None:
            callback_steps.append((step_num, step))

        responses = [
            "思维：查天气\n行动：weather[city=北京]",
            "思维：完成\n行动：finish[结果]",
        ]
        engine = self._create_engine(responses, on_step=callback)
        engine.run("测试")

        assert len(callback_steps) == 2
        assert callback_steps[0][0] == 1
        assert callback_steps[1][0] == 2

    def test_invalid_format_recovery(self):
        """测试格式错误恢复"""
        responses = [
            "我不知道该怎么做",  # 无效格式
            "思维：重新来\n行动：finish[最终答案]",
        ]
        engine = self._create_engine(responses)
        result = engine.run("测试格式恢复")

        assert result.success is True

    def test_calculator_integration(self):
        """测试计算器工具集成"""
        responses = [
            "思维：需要计算\n行动：calculator[expression=2+3]",
            "思维：结果是5\n行动：finish[2+3=5]",
        ]
        engine = self._create_engine(responses)
        result = engine.run("计算 2+3")

        assert result.success is True
        assert result.total_steps == 2
