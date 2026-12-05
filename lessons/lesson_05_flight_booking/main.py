"""
课程 05：航班预订实战案例

完整的航班预订场景，展示多工具协作和错误处理。
包含两个场景：
1. 正常预订流程
2. 处理异常情况（航班满座后的备选方案）

运行方式：
    cd react_agent
    python -m lessons.lesson_05_flight_booking.main
"""

import sys
import os

sys.path.insert(0, os.path.dirname(os.path.dirname(os.path.dirname(os.path.abspath(__file__)))))

from react_agent.core.react_engine import ReActEngine
from react_agent.core.context_manager import TAOStep
from react_agent.llm.mock_client import MockLLMClient
from react_agent.tools.weather_tool import WeatherTool
from react_agent.tools.flight_tool import FlightSearchTool, FlightBookTool
from react_agent.tools.finish_tool import FinishTool
from react_agent.utils.display import display_tao_step, display_final_result, display_trajectory_table
from react_agent.utils.logger import console, log_info, log_success


def on_step_callback(step_num: int, step: TAOStep) -> None:
    display_tao_step(step, step_num)


def demo_normal_booking():
    """场景一：正常的航班预订流程"""
    console.rule("[bold cyan]场景一：正常航班预订[/bold cyan]")
    log_info("问题：我想从北京飞成都，帮我查一下航班并预订最便宜的，乘客李明。\n")

    mock_responses = [
        "思维：用户想从北京飞成都，需要先查询可用航班。\n行动：flight_search[origin=北京, destination=成都]",
        "思维：找到2个航班：CA4567（¥720，06:30）和3U8901（¥580，13:00）。最便宜的是3U8901（¥580）。用户要求预订最便宜的，乘客是李明。\n行动：flight_book[flight_no=3U8901, passenger=李明]",
        "思维：预订成功！3U8901 北京→成都，13:00-16:00，¥580。还需要查看一下目的地天气，给用户更好的出行建议。\n行动：weather[city=成都]",
        "思维：成都天气阴天，22°C。我已经有了所有需要的信息，可以给用户一个完整的回复了。\n行动：finish[已为李明预订成功！\n\n航班信息：\n- 航班号：3U8901\n- 航线：北京→成都\n- 时间：13:00-16:00\n- 票价：¥580\n\n成都天气提示：阴天，22°C，建议携带薄外套。]",
    ]

    engine = ReActEngine(
        llm_client=MockLLMClient(mock_responses),
        tools=[FlightSearchTool(), FlightBookTool(), WeatherTool(), FinishTool()],
        max_steps=10,
        on_step=on_step_callback,
    )

    result = engine.run("我想从北京飞成都，帮我查一下航班并预订最便宜的，乘客李明。")
    print()
    display_final_result(result.final_answer, result.total_steps, result.success)
    print()
    display_trajectory_table(result.trajectory)


def demo_error_handling():
    """场景二：处理异常情况（航班满座）"""
    console.rule("[bold cyan]场景二：异常处理 - 航班满座[/bold cyan]")
    log_info("问题：帮我预订北京到广州的航班，选CA7890，乘客王芳。\n")
    log_info("（注意：CA7890 已无余座，Agent 需要处理这个错误）\n")

    mock_responses = [
        "思维：用户要预订 CA7890，直接尝试预订。\n行动：flight_book[flight_no=CA7890, passenger=王芳]",
        "思维：CA7890 已经没有余座了！我需要查一下北京到广州还有没有其他航班可选。\n行动：flight_search[origin=北京, destination=广州]",
        "思维：找到另一个航班 CZ3456（¥980，07:30-10:45，余12座）。虽然比原来贵一些，但有余座。我来帮用户预订这个替代航班。\n行动：flight_book[flight_no=CZ3456, passenger=王芳]",
        "思维：替代航班预订成功了！CZ3456 北京→广州，07:30出发，¥980。虽然不是用户最初想要的CA7890，但我给出了合理的替代方案。\n行动：finish[很抱歉，您选择的 CA7890 航班已满座。\n\n已为您改订替代航班：\n- 航班号：CZ3456\n- 航线：北京→广州\n- 时间：07:30-10:45\n- 票价：¥980\n- 乘客：王芳\n\n预订成功！]",
    ]

    engine = ReActEngine(
        llm_client=MockLLMClient(mock_responses),
        tools=[FlightSearchTool(), FlightBookTool(), FinishTool()],
        max_steps=10,
        on_step=on_step_callback,
    )

    result = engine.run("帮我预订北京到广州的航班，选CA7890，乘客王芳。")
    print()
    display_final_result(result.final_answer, result.total_steps, result.success)


def main():
    """课程 05 主函数"""
    console.rule("[bold magenta]课程 05：航班预订实战案例[/bold magenta]")
    log_info("本课展示多工具协作和错误处理的实战场景\n")

    demo_normal_booking()
    print()
    demo_error_handling()

    print()
    log_success("课程 05 完成！关键观察：")
    log_info("  1. Agent 可以串联多个工具完成复杂任务")
    log_info("  2. 工具返回错误时，Agent 能分析原因并寻找替代方案")
    log_info("  3. 真实 LLM 在这类场景中表现得更加灵活")
    log_info("\n下一课：课程 06 - MCP 协议集成（高级）")


if __name__ == "__main__":
    main()
