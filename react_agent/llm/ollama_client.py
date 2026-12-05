"""
Ollama 本地模型客户端

通过 HTTP API 调用 Ollama 本地部署的模型。
无需 API key，适合离线环境和隐私敏感场景。

前提条件：
    1. 安装 Ollama: https://ollama.ai
    2. 拉取模型: ollama pull qwen2.5:7b
    3. 启动服务: ollama serve（默认端口 11434）
"""

import httpx
from react_agent.llm.base_client import BaseLLMClient


class OllamaClient(BaseLLMClient):
    """Ollama 本地模型客户端

    通过 httpx 调用 Ollama 的 REST API，支持本地部署的各种开源模型。

    Args:
        base_url: Ollama 服务地址（默认 http://localhost:11434）
        model: 模型名称（如 qwen2.5:7b, llama3:8b 等）
        temperature: 生成温度

    使用示例:
        client = OllamaClient(model="qwen2.5:7b")
        response = client.generate(
            system_prompt="你是一个助手",
            user_message="你好",
        )
    """

    def __init__(
        self,
        base_url: str = "http://localhost:11434",
        model: str = "qwen2.5:7b",
        temperature: float = 0.7,
    ):
        self.base_url = base_url.rstrip("/")
        self.model = model
        self.temperature = temperature

    def generate(self, system_prompt: str, user_message: str) -> str:
        """调用 Ollama API 生成响应

        使用 /api/chat 端点，支持多轮对话格式。

        Args:
            system_prompt: 系统提示词
            user_message: 用户消息

        Returns:
            str: 模型生成的文本

        Raises:
            RuntimeError: API 调用失败或服务不可用
        """
        url = f"{self.base_url}/api/chat"
        payload = {
            "model": self.model,
            "messages": [
                {"role": "system", "content": system_prompt},
                {"role": "user", "content": user_message},
            ],
            "stream": False,
            "options": {
                "temperature": self.temperature,
            },
        }

        try:
            with httpx.Client(timeout=120.0) as client:
                response = client.post(url, json=payload)
                response.raise_for_status()
                data = response.json()
                return data.get("message", {}).get("content", "")
        except httpx.ConnectError:
            raise RuntimeError(
                f"无法连接到 Ollama 服务 ({self.base_url})。\n"
                "请确认：\n"
                "1. 已安装 Ollama: https://ollama.ai\n"
                "2. 服务已启动: ollama serve\n"
                f"3. 已拉取模型: ollama pull {self.model}"
            )
        except httpx.HTTPStatusError as e:
            raise RuntimeError(f"Ollama API 返回错误: {e.response.status_code}") from e
        except Exception as e:
            raise RuntimeError(f"Ollama API 调用失败: {e}") from e

    async def agenerate(self, system_prompt: str, user_message: str) -> str:
        """异步调用 Ollama API

        使用 httpx.AsyncClient 实现真正的异步调用。
        """
        url = f"{self.base_url}/api/chat"
        payload = {
            "model": self.model,
            "messages": [
                {"role": "system", "content": system_prompt},
                {"role": "user", "content": user_message},
            ],
            "stream": False,
            "options": {
                "temperature": self.temperature,
            },
        }

        try:
            async with httpx.AsyncClient(timeout=120.0) as client:
                response = await client.post(url, json=payload)
                response.raise_for_status()
                data = response.json()
                return data.get("message", {}).get("content", "")
        except Exception as e:
            raise RuntimeError(f"Ollama 异步调用失败: {e}") from e

    @classmethod
    def from_settings(cls) -> "OllamaClient":
        """从全局配置创建客户端实例"""
        from react_agent.config.settings import get_settings
        settings = get_settings()
        return cls(
            base_url=settings.ollama_base_url,
            model=settings.default_model,
            temperature=settings.temperature,
        )
