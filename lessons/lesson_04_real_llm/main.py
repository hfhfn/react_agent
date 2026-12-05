"""
课程 04：接入真实 LLM

本课演示如何使用真实的 LLM 后端（OpenAI/Ollama）驱动 ReAct 推理。
需要配置 API key 或本地 Ollama 服务。

如果没有配置，程序会自动回退到 MockLLM 进行演示。

运行方式：
    cd react_agent
    python -m lessons.lesson_04_real_llm.main
"""

import sys
import os

sys.path.insert(0, os.path.dirname(os.path.dirname(os.path.dirname(os.path.abspath(__file__)))))

from react_agent.config.settings import get_settings
from react_agent.core.react_engine import ReActEngine
from react_agent.core.context_manager import TAOStep
from react_agent.llm.mock_client import MockLLMClient
from react_agent.tools.weather_tool import WeatherTool
from react_agent.tools.calculator_tool import CalculatorTool
from react_agent.tools.flight_tool import FlightSearchTool, FlightBookTool
from react_agent.tools.search_tool import SearchTool
from react_agent.tools.finish_tool import FinishTool
from react_agent.utils.display import display_tao_step, display_final_result
from react_agent.utils.logger import console, log_info, log_success, log_error


def on_step_callback(step_num: int, step: TAOStep) -> None:
    """每步回调：实时展示推理过程"""
    display_tao_step(step, step_num)


def create_llm_client():
    """根据配置创建 LLM 客户端"""
    settings = get_settings()

    if settings.default_llm_backend == "openai":
        if settings.openai_api_key == "sk-not-configured":
            log_error("未配置 OpenAI API key，请在 .env 文件中设置 OPENAI_API_KEY")
            log_info("回退到 MockLLM 模式\n")
            return None
        from react_agent.llm.openai_client import OpenAIClient
        log_info(f"使用 OpenAI 兼容 API: {settings.openai_base_url}")
        log_info(f"模型: {settings.default_model}\n")
        return OpenAIClient.from_settings()

    elif settings.default_llm_backend == "ollama":
        from react_agent.llm.ollama_client import OllamaClient
        log_info(f"使用 Ollama 本地模型: {settings.ollama_base_url}")
        log_info(f"模型: {settings.default_model}\n")
        return OllamaClient.from_settings()

    else:
        log_info("使用 MockLLM 模式（修改 .env 中的 DEFAULT_LLM_BACKEND 切换后端）\n")
        return None


def main():
    """课程 04 主函数"""
    console.rule("[bold magenta]课程 04：接入真实 LLM[/bold magenta]")
    log_info("本课演示使用真实 LLM 驱动 ReAct 推理\n")

    # 尝试创建真实 LLM 客户端
    llm_client = create_llm_client()

    # 准备工具集
    tools = [
        WeatherTool(),
        CalculatorTool(),
        FlightSearchTool(),
        FlightBookTool(),
        SearchTool(),
        FinishTool(),
    ]

    if llm_client is None:
        # 回退到 MockLLM
        log_info("使用 MockLLM 演示（配置真实 LLM 后可体验真正的推理）\n")
        mock_responses = [
            "思维：用户问北京天气，我来查一下。\n行动：weather[city=北京]",
            "思维：北京天气晴好，25°C。再帮查一下 (100-30)*0.8 的计算。\n行动：calculator[expression=(100-30)*0.8]",
            "思维：计算结果是56.0。现在两个问题都回答了。\n行动：finish[北京今天晴天，25°C，湿度40%。另外，(100-30)*0.8 = 56.0]",
        ]
        llm_client = MockLLMClient(mock_responses)

    # 创建引擎
    engine = ReActEngine(
        llm_client=llm_client,
        tools=tools,
        max_steps=8,
        on_step=on_step_callback,
    )

    # 运行问题
    question = "帮我查一下北京的天气，顺便算一下 (100-30)*0.8 等于多少？"
    console.rule(f"[bold cyan]问题：{question}[/bold cyan]")
    print()

    result = engine.run(question)
    print()
    display_final_result(result.final_answer, result.total_steps, result.success)

    print()
    log_success("课程 04 完成！")
    if isinstance(llm_client, MockLLMClient):
        log_info("提示：配置 .env 文件中的 API key 后，可以体验真实 LLM 驱动的推理")
    log_info("下一课：课程 05 - 航班预订实战案例")


if __name__ == "__main__":
    main()
