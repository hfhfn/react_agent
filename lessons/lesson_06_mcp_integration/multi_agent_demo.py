"""
课程 06 扩展：多 Agent 协作演示

展示如何通过 MultiAgentCoordinator 实现多个 Agent 的协作，
每个 Agent 负责不同领域（天气、航班、计算），
协调器根据任务内容分配给最合适的 Agent。

运行方式：
    cd react_agent
    python -m lessons.lesson_06_mcp_integration.multi_agent_demo
"""

import sys
import os

sys.path.insert(0, os.path.dirname(os.path.dirname(os.path.dirname(os.path.abspath(__file__)))))

from react_agent.mcp.multi_agent import MultiAgentCoordinator, AgentInfo
from react_agent.core.react_engine import ReActEngine
from react_agent.core.context_manager import TAOStep
from react_agent.llm.mock_client import MockLLMClient
from react_agent.tools.weather_tool import WeatherTool
from react_agent.tools.calculator_tool import CalculatorTool
from react_agent.tools.flight_tool import FlightSearchTool, FlightBookTool
from react_agent.tools.finish_tool import FinishTool
from react_agent.utils.display import display_tao_step, display_final_result
from react_agent.utils.logger import console, log_info, log_success


def on_step_callback(step_num: int, step: TAOStep) -> None:
    display_tao_step(step, step_num)


def create_weather_agent() -> ReActEngine:
    """创建天气专家 Agent"""
    mock = MockLLMClient([
        "思维：需要查询天气信息。\n行动：weather[city=北京]",
        "思维：获取到天气信息了。\n行动：finish[北京天气：晴，25°C，湿度40%，适合出行。]",
    ])
    return ReActEngine(
        llm_client=mock,
        tools=[WeatherTool(), FinishTool()],
        max_steps=5,
        on_step=on_step_callback,
    )


def create_flight_agent() -> ReActEngine:
    """创建航班专家 Agent"""
    mock = MockLLMClient([
        "思维：需要查询航班信息。\n行动：flight_search[origin=北京, destination=上海]",
        "思维：找到航班信息了。\n行动：finish[北京→上海航班：CA1234(¥680)、MU5678(¥520)、CZ9012(¥450)。推荐最经济的CZ9012。]",
    ])
    return ReActEngine(
        llm_client=mock,
        tools=[FlightSearchTool(), FlightBookTool(), FinishTool()],
        max_steps=5,
        on_step=on_step_callback,
    )


def create_calc_agent() -> ReActEngine:
    """创建计算专家 Agent"""
    mock = MockLLMClient([
        "思维：需要做数学计算。\n行动：calculator[expression=580*2+120]",
        "思维：计算完成了。\n行动：finish[580*2+120 = 1280]",
    ])
    return ReActEngine(
        llm_client=mock,
        tools=[CalculatorTool(), FinishTool()],
        max_steps=5,
        on_step=on_step_callback,
    )


def main():
    """多 Agent 协作演示"""
    console.rule("[bold magenta]多 Agent 协作演示[/bold magenta]")
    log_info("展示多个专业 Agent 协作完成不同类型的任务\n")

    # 创建协调器
    coordinator = MultiAgentCoordinator()

    # 注册 Agent
    coordinator.register_agent(AgentInfo(
        name="weather_agent",
        capabilities=["天气", "气象", "温度", "weather"],
        description="天气查询专家",
    ))
    coordinator.register_agent(AgentInfo(
        name="flight_agent",
        capabilities=["航班", "机票", "飞机", "flight"],
        description="航班查询与预订专家",
    ))
    coordinator.register_agent(AgentInfo(
        name="calc_agent",
        capabilities=["计算", "数学", "算", "calculator"],
        description="数学计算专家",
    ))

    # Agent 实例映射
    agents = {
        "weather_agent": create_weather_agent,
        "flight_agent": create_flight_agent,
        "calc_agent": create_calc_agent,
    }

    # 模拟多个任务
    tasks = [
        "帮我查一下北京的天气",
        "查询北京到上海的航班",
        "计算 580*2+120 等于多少",
    ]

    for task in tasks:
        console.rule(f"[bold cyan]任务：{task}[/bold cyan]")

        # 协调器分配任务
        assigned = coordinator.assign_task(task)
        if assigned:
            log_info(f"分配给: {assigned} ({coordinator.get_agent_info(assigned).description})\n")
            # 创建对应的 Agent 并执行
            agent = agents[assigned]()
            result = agent.run(task)
            print()
            display_final_result(result.final_answer, result.total_steps, result.success)
        else:
            log_info("未找到合适的 Agent 处理此任务")
        print()

    log_success("多 Agent 协作演示完成！")
    log_info("关键概念：")
    log_info("  1. 每个 Agent 专注于特定领域")
    log_info("  2. 协调器根据任务内容匹配最合适的 Agent")
    log_info("  3. 这是构建复杂 AI 系统的基础模式")


if __name__ == "__main__":
    main()
