"""
ReAct 核心引擎 - TAO 循环实现

这是整个项目的核心模块，实现了 ReAct（Reasoning + Acting）的主循环：

    构建提示词 → 调用 LLM → 解析行动 → 执行工具 → 更新上下文 → 检查终止

每一轮循环对应一个 TAO（思维-行动-观察）步骤。
引擎通过 on_step 回调函数支持实时展示推理过程，便于教学。
"""

from dataclasses import dataclass, field
from typing import Callable, Optional, Any

from react_agent.core.base_tool import BaseTool, ToolResult
from react_agent.core.context_manager import ContextManager, TAOStep
from react_agent.core.action_parser import ActionParser, ParsedAction
from react_agent.core.prompt_templates import build_react_system_prompt

# 类型别名：步骤回调函数
StepCallback = Callable[[int, TAOStep], None]


@dataclass
class ReActResult:
    """ReAct 引擎执行结果

    Attributes:
        final_answer: 最终答案文本
        trajectory: 完整的 TAO 步骤轨迹
        total_steps: 总执行步数
        success: 是否成功完成（通过 finish 工具正常终止）
    """

    final_answer: str = ""
    trajectory: list[TAOStep] = field(default_factory=list)
    total_steps: int = 0
    success: bool = False


class ReActEngine:
    """ReAct 推理引擎

    核心 TAO 循环引擎，协调 LLM、工具和上下文管理器，
    实现完整的 ReAct 推理过程。

    Args:
        llm_client: LLM 客户端（需实现 generate 方法）
        tools: 可用工具列表
        max_steps: 最大推理步数（防止无限循环）
        on_step: 每步完成后的回调函数（用于实时展示）
        use_simple_prompt: 是否使用简化版提示词

    使用示例:
        engine = ReActEngine(
            llm_client=my_llm,
            tools=[WeatherTool(), CalculatorTool(), FinishTool()],
            max_steps=10,
        )
        result = engine.run("北京今天天气怎么样？")
    """

    def __init__(
        self,
        llm_client: Any,  # BaseLLMClient, 使用 Any 避免循环导入
        tools: list[BaseTool],
        max_steps: int = 10,
        on_step: Optional[StepCallback] = None,
        use_simple_prompt: bool = False,
    ):
        self.llm_client = llm_client
        self.tools = {tool.name: tool for tool in tools}
        self.max_steps = max_steps
        self.on_step = on_step
        self.use_simple_prompt = use_simple_prompt
        self.context = ContextManager()
        self.parser = ActionParser()

    def _build_tool_descriptions(self) -> str:
        """构建所有工具的描述文本"""
        return "\n\n".join(tool.get_description() for tool in self.tools.values())

    def _build_system_prompt(self) -> str:
        """构建系统提示词"""
        tool_desc = self._build_tool_descriptions()
        if self.use_simple_prompt:
            from react_agent.core.prompt_templates import build_simple_react_prompt
            return build_simple_react_prompt(tool_desc)
        return build_react_system_prompt(tool_desc)

    def _build_user_message(self, question: str) -> str:
        """构建发送给 LLM 的用户消息

        包含用户问题和当前推理轨迹（如果有的话）。
        """
        trajectory = self.context.get_trajectory_text()
        if trajectory.strip():
            return f"用户问题：{question}\n\n已有推理过程：\n{trajectory}\n请继续推理。"
        return f"用户问题：{question}"

    def _execute_tool(self, tool_name: str, tool_input: str) -> ToolResult:
        """执行工具调用

        Args:
            tool_name: 工具名称
            tool_input: 原始参数字符串

        Returns:
            ToolResult: 工具执行结果
        """
        # 检查工具是否存在
        if tool_name not in self.tools:
            available = ", ".join(self.tools.keys())
            return ToolResult(
                success=False,
                error=f"未知工具 '{tool_name}'，可用工具: {available}",
            )

        tool = self.tools[tool_name]

        # 解析参数
        params = self.parser.parse_tool_input(tool_input)

        # 验证参数
        validation_error = tool.validate_params(**params)
        if validation_error:
            return ToolResult(success=False, error=validation_error)

        # 执行工具
        try:
            return tool.run(**params)
        except Exception as e:
            return ToolResult(success=False, error=f"工具执行异常: {str(e)}")

    def run(self, question: str) -> ReActResult:
        """运行 ReAct 推理循环

        这是引擎的主入口。给定用户问题，通过 TAO 循环逐步推理，
        直到 LLM 调用 finish 工具或达到最大步数。

        Args:
            question: 用户的问题或任务描述

        Returns:
            ReActResult: 包含最终答案、推理轨迹等信息的结果对象

        执行流程：
        1. 构建系统提示词（含工具描述）
        2. 进入循环：
           a. 构建包含历史轨迹的用户消息
           b. 调用 LLM 获取响应
           c. 解析 LLM 输出（提取思维和行动）
           d. 如果是 finish 行动，返回最终结果
           e. 否则执行工具，获取观察结果
           f. 将 TAO 步骤记录到上下文
           g. 触发 on_step 回调
        3. 超过最大步数时强制终止
        """
        self.context.reset()
        system_prompt = self._build_system_prompt()
        result = ReActResult()

        for step_num in range(1, self.max_steps + 1):
            # 构建消息并调用 LLM
            user_message = self._build_user_message(question)
            llm_response = self.llm_client.generate(
                system_prompt=system_prompt,
                user_message=user_message,
            )

            # 解析 LLM 输出
            parsed = self.parser.parse(llm_response)

            # 检查是否为终止行动
            if parsed.is_finish:
                tao_step = TAOStep(
                    thought=parsed.thought,
                    action=f"finish[{parsed.tool_input}]",
                    observation="任务完成",
                )
                self.context.add_step(tao_step)

                if self.on_step:
                    self.on_step(step_num, tao_step)

                result.final_answer = parsed.tool_input
                result.trajectory = list(self.context.steps)
                result.total_steps = step_num
                result.success = True
                return result

            # 执行工具
            if parsed.tool_name:
                action_str = f"{parsed.tool_name}[{parsed.tool_input}]"
                tool_result = self._execute_tool(parsed.tool_name, parsed.tool_input)
                observation = str(tool_result)
            else:
                # LLM 未生成有效行动，提示其遵循格式
                action_str = "（未识别到有效行动）"
                observation = "请严格按照格式回复：思维：<推理> 行动：<工具名>[<参数>]"

            # 记录 TAO 步骤
            tao_step = TAOStep(
                thought=parsed.thought,
                action=action_str,
                observation=observation,
            )
            self.context.add_step(tao_step)

            # 触发回调
            if self.on_step:
                self.on_step(step_num, tao_step)

        # 超过最大步数
        result.final_answer = "推理步数已达上限，未能得出最终答案。"
        result.trajectory = list(self.context.steps)
        result.total_steps = self.max_steps
        result.success = False
        return result
