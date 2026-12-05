"""
课程 03：ReAct 引擎 - 使用 MockLLM 运行完整循环

这是第一次运行完整的 ReAct 推理循环！
使用 MockLLM 预设响应，无需任何 API key。

我们将运行两个场景：
1. 天气查询 - 简单的单工具场景
2. 航班预订 - 多工具协作场景

运行方式：
    cd react_agent
    python -m lessons.lesson_03_react_engine.main
"""

import sys
import os

sys.path.insert(0, os.path.dirname(os.path.dirname(os.path.dirname(os.path.abspath(__file__)))))

from react_agent.core.react_engine import ReActEngine
from react_agent.core.context_manager import TAOStep
from react_agent.llm.mock_client import MockLLMClient
from react_agent.tools.weather_tool import WeatherTool
from react_agent.tools.calculator_tool import CalculatorTool
from react_agent.tools.flight_tool import FlightSearchTool, FlightBookTool
from react_agent.tools.search_tool import SearchTool
from react_agent.tools.finish_tool import FinishTool
from react_agent.utils.display import display_tao_step, display_final_result
from react_agent.utils.logger import console, log_info, log_success


def on_step_callback(step_num: int, step: TAOStep) -> None:
    """每步回调：实时展示推理过程"""
    display_tao_step(step, step_num)


def demo_weather_query():
    """场景一：天气查询"""
    console.rule("[bold cyan]场景一：天气查询[/bold cyan]")
    log_info("问题：北京今天天气怎么样？\n")

    # 预设 MockLLM 的响应
    mock_responses = [
        "思维：用户想知道北京的天气，我需要调用天气查询工具。\n行动：weather[city=北京]",
        "思维：已经获取到北京的天气信息：晴，25°C，湿度40%，北风3级。我可以给用户一个完整的回答了。\n行动：finish[北京今天天气晴好，温度25°C，湿度40%，北风3级，适合外出活动。]",
    ]

    # 创建引擎
    engine = ReActEngine(
        llm_client=MockLLMClient(mock_responses),
        tools=[WeatherTool(), FinishTool()],
        max_steps=5,
        on_step=on_step_callback,
    )

    # 运行！
    result = engine.run("北京今天天气怎么样？")

    print()
    display_final_result(result.final_answer, result.total_steps, result.success)


def demo_flight_booking():
    """场景二：航班查询与预订"""
    console.rule("[bold cyan]场景二：航班查询与预订[/bold cyan]")
    log_info("问题：帮我查一下北京到上海的航班，选最便宜的帮我预订，乘客姓名张三。\n")

    mock_responses = [
        "思维：用户需要查询北京到上海的航班，然后预订最便宜的。先查航班。\n行动：flight_search[origin=北京, destination=上海]",
        "思维：找到3个航班，最便宜的是 CZ9012（¥450）。用户要求预订最便宜的，乘客是张三。\n行动：flight_book[flight_no=CZ9012, passenger=张三]",
        "思维：预订成功了！CZ9012 北京→上海，18:00出发，票价¥450。我来整理信息告诉用户。\n行动：finish[已为张三预订成功！航班 CZ9012，北京→上海，18:00-20:30，票价¥450。祝旅途愉快！]",
    ]

    engine = ReActEngine(
        llm_client=MockLLMClient(mock_responses),
        tools=[FlightSearchTool(), FlightBookTool(), FinishTool()],
        max_steps=10,
        on_step=on_step_callback,
    )

    result = engine.run("帮我查一下北京到上海的航班，选最便宜的帮我预订，乘客姓名张三。")

    print()
    display_final_result(result.final_answer, result.total_steps, result.success)


def main():
    """课程 03 主函数"""
    console.rule("[bold magenta]课程 03：ReAct 引擎 - 完整推理循环[/bold magenta]")
    log_info("本课使用 MockLLM 运行完整的 ReAct 推理循环（无需 API key）\n")

    # 场景一
    demo_weather_query()
    print()

    # 场景二
    demo_flight_booking()

    print()
    log_success("课程 03 完成！你已经看到了完整的 ReAct TAO 循环是如何工作的。")
    log_info("关键观察：")
    log_info("  1. 引擎构建提示词 → 调用 LLM → 解析输出 → 执行工具 → 循环")
    log_info("  2. finish 工具触发循环终止，参数即为最终答案")
    log_info("  3. on_step 回调让我们实时观察推理过程")
    log_info("\n下一课：课程 04 - 接入真实 LLM（OpenAI/Ollama）")


if __name__ == "__main__":
    main()
