"""
课程 02：工具系统

本课演示 ReAct Agent 的工具系统：
1. 使用内置工具（天气、计算器、航班、搜索）
2. 理解工具描述如何帮助 LLM 选择工具
3. 编写自定义工具

运行方式：
    cd react_agent
    python -m lessons.lesson_02_tools.main
"""

import sys
import os

sys.path.insert(0, os.path.dirname(os.path.dirname(os.path.dirname(os.path.abspath(__file__)))))

from react_agent.core.base_tool import BaseTool, ToolParameter, ToolResult
from react_agent.tools.weather_tool import WeatherTool
from react_agent.tools.calculator_tool import CalculatorTool
from react_agent.tools.flight_tool import FlightSearchTool
from react_agent.tools.search_tool import SearchTool
from react_agent.tools.finish_tool import FinishTool
from react_agent.utils.logger import console, log_info, log_success, log_error


def main():
    """课程 02 主函数：体验工具系统"""

    console.rule("[bold magenta]课程 02：工具系统[/bold magenta]")
    log_info("本课将演示 ReAct Agent 的工具系统\n")

    # ========== 第一部分：使用内置工具 ==========
    log_info("📖 第一部分：使用内置工具")
    print()

    tools = [
        WeatherTool(),
        CalculatorTool(),
        FlightSearchTool(),
        SearchTool(),
        FinishTool(),
    ]

    # 展示所有工具的描述
    log_info("当前可用工具：")
    for tool in tools:
        console.print(f"\n[green]{tool.get_description()}[/green]")
    print()

    # 演示工具调用
    log_info("--- 调用天气工具 ---")
    weather = WeatherTool()
    result = weather.run(city="北京")
    console.print(f"  结果: {result}")
    print()

    log_info("--- 调用计算器工具 ---")
    calc = CalculatorTool()
    result = calc.run(expression="(100 - 30) * 0.8")
    console.print(f"  结果: {result}")
    print()

    log_info("--- 调用航班查询工具 ---")
    flight = FlightSearchTool()
    result = flight.run(origin="北京", destination="上海")
    console.print(f"  结果: {result}")
    print()

    log_info("--- 调用搜索工具 ---")
    search = SearchTool()
    result = search.run(query="ReAct")
    console.print(f"  结果: {result}")
    print()

    # ========== 第二部分：参数验证 ==========
    log_info("📖 第二部分：参数验证与错误处理")
    print()

    log_info("--- 缺少必填参数 ---")
    result = weather.run()  # 不传参数
    console.print(f"  结果: {result}")
    print()

    log_info("--- 查询不存在的城市 ---")
    result = weather.run(city="亚特兰大")
    console.print(f"  结果: {result}")
    print()

    # ========== 第三部分：自定义工具 ==========
    log_info("📖 第三部分：编写自定义工具")
    print()

    # 定义一个简单的自定义工具
    class TimeTool(BaseTool):
        """时间查询工具（演示用）"""

        @property
        def name(self) -> str:
            return "time"

        @property
        def description(self) -> str:
            return "查询当前时间（演示用，返回模拟时间）"

        @property
        def parameters(self) -> list[ToolParameter]:
            return [
                ToolParameter(
                    name="timezone",
                    type="string",
                    description="时区，如 'Asia/Shanghai'",
                    required=False,
                )
            ]

        def run(self, timezone: str = "Asia/Shanghai", **kwargs) -> ToolResult:
            # 返回模拟时间
            return ToolResult(
                success=True,
                output=f"当前时间（{timezone}）：2024-06-15 14:30:00",
            )

    time_tool = TimeTool()
    log_info(f"自定义工具描述：\n{time_tool.get_description()}")
    print()

    result = time_tool.run()
    console.print(f"  调用结果: {result}")
    print()

    log_success("课程 02 完成！你已经掌握了工具系统的使用和自定义方法。")
    log_info("下一课：课程 03 - 使用 MockLLM 运行完整的 ReAct 循环")


if __name__ == "__main__":
    main()
