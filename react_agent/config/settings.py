"""
配置管理模块 - 使用 pydantic-settings 管理项目配置

支持从 .env 文件和环境变量读取配置，提供类型安全的配置访问。
"""

from pydantic_settings import BaseSettings
from pydantic import Field
from typing import Literal


class Settings(BaseSettings):
    """项目全局配置"""

    # OpenAI 兼容 API 配置
    openai_api_key: str = Field(
        default="sk-not-configured",
        description="OpenAI API Key（支持任何 OpenAI 兼容 API）",
    )
    openai_base_url: str = Field(
        default="https://api.openai.com/v1",
        description="OpenAI 兼容 API 的基础 URL",
    )

    # Ollama 配置
    ollama_base_url: str = Field(
        default="http://localhost:11434",
        description="Ollama 本地服务地址",
    )

    # 默认模型配置
    default_model: str = Field(
        default="gpt-4o-mini",
        description="默认使用的模型名称",
    )
    default_llm_backend: Literal["openai", "ollama", "mock"] = Field(
        default="mock",
        description="默认 LLM 后端类型",
    )

    # ReAct 引擎配置
    max_steps: int = Field(
        default=10,
        description="ReAct 循环最大步数",
    )
    temperature: float = Field(
        default=0.7,
        description="LLM 生成温度",
    )

    # 日志配置
    log_level: Literal["DEBUG", "INFO", "WARNING", "ERROR"] = Field(
        default="INFO",
        description="日志级别",
    )

    model_config = {
        "env_file": ".env",
        "env_file_encoding": "utf-8",
        "extra": "ignore",
    }


# 全局配置单例
_settings = None


def get_settings() -> Settings:
    """获取全局配置单例"""
    global _settings
    if _settings is None:
        _settings = Settings()
    return _settings
