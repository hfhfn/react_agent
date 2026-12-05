"""
终止标记工具 - 标记任务完成

当 Agent 认为已经收集到足够的信息可以回答问题时，
调用此工具给出最终答案并终止 ReAct 循环。

注意：此工具的执行由 ReActEngine 特殊处理，
engine 在检测到 finish 行动时会直接终止循环。
"""

from react_agent.core.base_tool import BaseTool, ToolParameter, ToolResult


class FinishTool(BaseTool):
    """任务完成标记工具

    调用格式：finish[最终答案内容]

    这是一个特殊的工具：
    - ReAct 引擎在检测到 finish 调用时会终止循环
    - 参数内容即为最终答案
    - 实际的 run() 方法通常不会被调用（引擎提前拦截）
    """

    @property
    def name(self) -> str:
        return "finish"

    @property
    def description(self) -> str:
        return "结束任务并给出最终答案。参数为最终答案内容"

    @property
    def parameters(self) -> list[ToolParameter]:
        return [
            ToolParameter(
                name="answer",
                type="string",
                description="最终答案内容",
                required=True,
            )
        ]

    def run(self, answer: str = "", query: str = "", **kwargs) -> ToolResult:
        """返回最终答案

        通常不会被直接调用（引擎提前拦截），
        但实现 run() 以保持接口一致性。
        """
        final_answer = answer or query
        return ToolResult(success=True, output=final_answer)
