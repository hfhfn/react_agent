"""
MCP 上下文管理器 - 扩展 ContextManager 支持 MCP 协议格式

在标准 TAO 轨迹管理基础上，增加 MCP 协议要求的元数据和格式化能力。
"""

from dataclasses import dataclass, field
from typing import Any, Optional

from react_agent.core.context_manager import ContextManager, TAOStep


@dataclass
class MCPMessage:
    """MCP 协议消息格式

    符合 MCP 协议规范的消息结构，用于 Agent 间通信。

    Attributes:
        role: 消息角色（system/user/assistant/tool）
        content: 消息内容
        tool_call_id: 工具调用 ID（工具结果消息时使用）
        metadata: 附加元数据
    """

    role: str
    content: str
    tool_call_id: Optional[str] = None
    metadata: dict[str, Any] = field(default_factory=dict)


class MCPContextManager(ContextManager):
    """MCP 上下文管理器

    扩展基础 ContextManager，增加 MCP 协议支持：
    - 消息格式化为 MCP 协议格式
    - 支持工具调用 ID 追踪
    - 支持元数据管理
    """

    def __init__(self, max_steps: int = 20, keep_recent: int = 3):
        super().__init__(max_steps=max_steps, keep_recent=keep_recent)
        self._messages: list[MCPMessage] = []
        self._tool_call_counter = 0

    def add_step_with_metadata(
        self,
        step: TAOStep,
        metadata: Optional[dict[str, Any]] = None,
    ) -> str:
        """添加 TAO 步骤并生成 MCP 格式的消息

        Args:
            step: TAO 步骤
            metadata: 附加元数据

        Returns:
            工具调用 ID
        """
        self.add_step(step)

        # 生成工具调用 ID
        self._tool_call_counter += 1
        tool_call_id = f"call_{self._tool_call_counter:04d}"

        # 记录 MCP 格式消息
        self._messages.append(MCPMessage(
            role="assistant",
            content=f"思维：{step.thought}\n行动：{step.action}",
            metadata=metadata or {},
        ))
        self._messages.append(MCPMessage(
            role="tool",
            content=step.observation,
            tool_call_id=tool_call_id,
            metadata=metadata or {},
        ))

        return tool_call_id

    def get_mcp_messages(self) -> list[dict]:
        """获取 MCP 格式的消息列表

        Returns:
            符合 MCP 协议的消息字典列表
        """
        return [
            {
                "role": msg.role,
                "content": msg.content,
                **({"tool_call_id": msg.tool_call_id} if msg.tool_call_id else {}),
            }
            for msg in self._messages
        ]

    def reset(self) -> None:
        """重置所有状态"""
        super().reset()
        self._messages.clear()
        self._tool_call_counter = 0
