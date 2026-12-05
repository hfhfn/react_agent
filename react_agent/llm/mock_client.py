"""
模拟 LLM 客户端 - 教学和测试用

按预设的响应序列依次返回，无需任何 API key 或网络连接。
这是课程 1-3 的默认客户端，让学习者无需配置即可体验完整的 ReAct 流程。

使用方式：
    client = MockLLMClient([
        "思维：需要查天气\\n行动：weather[city=北京]",
        "思维：已获得天气信息\\n行动：finish[北京今天晴，25°C]",
    ])
"""

from react_agent.llm.base_client import BaseLLMClient


class MockLLMClient(BaseLLMClient):
    """模拟 LLM 客户端

    按预设的响应列表依次返回。当所有预设响应用完后，
    返回默认的终止响应。

    Args:
        responses: 预设的 LLM 响应列表，按顺序返回
        default_response: 预设响应用完后的默认返回

    示例:
        client = MockLLMClient([
            "思维：我需要计算这个数学题\\n行动：calculator[2 + 3]",
            "思维：计算结果是5\\n行动：finish[2 + 3 = 5]",
        ])
        # 第一次调用返回第一条响应
        response1 = client.generate("system", "user")
        # 第二次调用返回第二条响应
        response2 = client.generate("system", "user")
    """

    def __init__(
        self,
        responses: list[str] | None = None,
        default_response: str = "思维：没有更多预设响应了\n行动：finish[预设响应已用完]",
    ):
        self.responses = list(responses) if responses else []
        self.default_response = default_response
        self._call_count = 0

    def generate(self, system_prompt: str, user_message: str) -> str:
        """返回下一条预设响应

        Args:
            system_prompt: 系统提示词（模拟客户端忽略此参数）
            user_message: 用户消息（模拟客户端忽略此参数）

        Returns:
            str: 预设的响应文本
        """
        if self._call_count < len(self.responses):
            response = self.responses[self._call_count]
            self._call_count += 1
            return response
        return self.default_response

    @property
    def call_count(self) -> int:
        """已调用的次数"""
        return self._call_count

    def reset(self) -> None:
        """重置调用计数器"""
        self._call_count = 0
