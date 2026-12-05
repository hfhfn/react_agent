"""
MCP 安全管理模块 - 鉴权和限流

提供 MCP 协议中的安全层功能：
- API Key 认证
- 请求限流（简单的固定窗口计数器）

这是教学简化版本，生产环境需要更完善的安全机制。
"""

import time
from dataclasses import dataclass, field


@dataclass
class SecurityManager:
    """安全管理器

    提供基本的认证和限流功能。

    Args:
        valid_api_keys: 有效的 API Key 集合
        rate_limit: 每分钟最大请求数
    """

    valid_api_keys: set[str] = field(default_factory=set)
    rate_limit: int = 60  # 每分钟请求数

    # 请求计数器: {user_id: [(timestamp, count)]}
    _request_counts: dict[str, list[float]] = field(
        default_factory=dict, repr=False
    )

    def authenticate(self, api_key: str) -> bool:
        """验证 API Key

        Args:
            api_key: 待验证的 API Key

        Returns:
            是否验证通过
        """
        if not self.valid_api_keys:
            # 未配置 API Key 时，允许所有请求（开发模式）
            return True
        return api_key in self.valid_api_keys

    def check_rate_limit(self, user_id: str) -> bool:
        """检查请求是否在限流范围内

        使用简单的滑动窗口算法：统计过去60秒内的请求数。

        Args:
            user_id: 用户标识

        Returns:
            是否允许请求
        """
        now = time.time()
        window_start = now - 60  # 60秒窗口

        if user_id not in self._request_counts:
            self._request_counts[user_id] = []

        # 清理过期记录
        self._request_counts[user_id] = [
            t for t in self._request_counts[user_id] if t > window_start
        ]

        # 检查是否超限
        if len(self._request_counts[user_id]) >= self.rate_limit:
            return False

        # 记录本次请求
        self._request_counts[user_id].append(now)
        return True

    def reset_rate_limits(self) -> None:
        """重置所有限流计数器"""
        self._request_counts.clear()
