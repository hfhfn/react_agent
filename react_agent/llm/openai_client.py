"""
OpenAI 兼容 API 客户端

支持任何 OpenAI 兼容的 API 后端，包括：
- OpenAI 官方 API
- DeepSeek API
- 智谱 AI（GLM）API
- 其他兼容 OpenAI 格式的服务

通过设置不同的 base_url 和 api_key 即可切换后端。
"""

from openai import OpenAI
from react_agent.llm.base_client import BaseLLMClient


class OpenAIClient(BaseLLMClient):
    """OpenAI 兼容 API 客户端

    封装 openai SDK，提供与 ReAct 引擎对接的统一接口。

    Args:
        api_key: API 密钥
        base_url: API 基础 URL（切换不同的 OpenAI 兼容服务）
        model: 模型名称（如 gpt-4o-mini, deepseek-chat 等）
        temperature: 生成温度（0.0-2.0，越高越随机）

    使用示例:
        # 使用 OpenAI 官方
        client = OpenAIClient(api_key="sk-xxx", model="gpt-4o-mini")

        # 使用 DeepSeek
        client = OpenAIClient(
            api_key="sk-xxx",
            base_url="https://api.deepseek.com/v1",
            model="deepseek-chat",
        )
    """

    def __init__(
        self,
        api_key: str = "sk-not-configured",
        base_url: str = "https://api.openai.com/v1",
        model: str = "gpt-4o-mini",
        temperature: float = 0.7,
    ):
        self.model = model
        self.temperature = temperature
        self.client = OpenAI(api_key=api_key, base_url=base_url)

    def generate(self, system_prompt: str, user_message: str) -> str:
        """调用 OpenAI 兼容 API 生成响应

        Args:
            system_prompt: 系统提示词
            user_message: 用户消息

        Returns:
            str: 模型生成的文本

        Raises:
            Exception: API 调用失败时抛出异常
        """
        try:
            response = self.client.chat.completions.create(
                model=self.model,
                messages=[
                    {"role": "system", "content": system_prompt},
                    {"role": "user", "content": user_message},
                ],
                temperature=self.temperature,
            )
            return response.choices[0].message.content or ""
        except Exception as e:
            raise RuntimeError(f"OpenAI API 调用失败: {e}") from e

    @classmethod
    def from_settings(cls) -> "OpenAIClient":
        """从全局配置创建客户端实例

        读取 Settings 中的 openai_api_key、openai_base_url 等配置。

        Returns:
            OpenAIClient: 配置好的客户端实例
        """
        from react_agent.config.settings import get_settings
        settings = get_settings()
        return cls(
            api_key=settings.openai_api_key,
            base_url=settings.openai_base_url,
            model=settings.default_model,
            temperature=settings.temperature,
        )
