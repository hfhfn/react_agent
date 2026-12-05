"""
LLM 客户端抽象基类

定义所有 LLM 客户端必须实现的统一接口。
支持同步和异步两种调用方式。
"""

from abc import ABC, abstractmethod


class BaseLLMClient(ABC):
    """LLM 客户端抽象基类

    所有 LLM 后端（OpenAI、Ollama、Mock等）都必须继承此类，
    实现统一的调用接口，使 ReAct 引擎可以透明切换不同后端。
    """

    @abstractmethod
    def generate(self, system_prompt: str, user_message: str) -> str:
        """同步生成 LLM 响应

        Args:
            system_prompt: 系统提示词（定义 Agent 角色和规则）
            user_message: 用户消息（包含问题和推理历史）

        Returns:
            str: LLM 生成的文本响应
        """
        ...

    async def agenerate(self, system_prompt: str, user_message: str) -> str:
        """异步生成 LLM 响应（默认回退到同步实现）

        子类可以覆盖此方法提供真正的异步实现。

        Args:
            system_prompt: 系统提示词
            user_message: 用户消息

        Returns:
            str: LLM 生成的文本响应
        """
        return self.generate(system_prompt, user_message)
