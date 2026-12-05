"""
多 Agent 协作模块 - 基于能力的任务分配

实现简单的多 Agent 协作机制：
- Agent 注册（声明能力和描述）
- 基于能力匹配的任务分配
- 协作执行结果汇总

这是教学简化版本，展示多 Agent 系统的基本架构。
"""

from dataclasses import dataclass, field
from typing import Optional


@dataclass
class AgentInfo:
    """Agent 信息描述

    Attributes:
        name: Agent 名称（唯一标识）
        capabilities: 能力关键词列表（用于任务匹配）
        description: Agent 描述
    """

    name: str
    capabilities: list[str] = field(default_factory=list)
    description: str = ""


@dataclass
class TaskResult:
    """任务执行结果

    Attributes:
        agent_name: 执行任务的 Agent 名称
        task: 原始任务描述
        result: 执行结果
        success: 是否成功
    """

    agent_name: str
    task: str
    result: str = ""
    success: bool = False


class MultiAgentCoordinator:
    """多 Agent 协调器

    负责管理多个 Agent，根据任务内容将任务分配给最合适的 Agent。
    使用简单的关键词匹配算法进行能力匹配。

    使用示例:
        coordinator = MultiAgentCoordinator()
        coordinator.register_agent(AgentInfo(
            name="weather_agent",
            capabilities=["天气", "气象"],
            description="天气查询专家",
        ))
        assigned = coordinator.assign_task("帮我查北京天气")
        # assigned == "weather_agent"
    """

    def __init__(self):
        self._agents: dict[str, AgentInfo] = {}

    def register_agent(self, agent_info: AgentInfo) -> None:
        """注册一个 Agent

        Args:
            agent_info: Agent 的信息描述
        """
        self._agents[agent_info.name] = agent_info

    def get_agent_info(self, name: str) -> Optional[AgentInfo]:
        """获取 Agent 信息"""
        return self._agents.get(name)

    def list_agents(self) -> list[str]:
        """列出所有已注册的 Agent"""
        return list(self._agents.keys())

    def assign_task(self, task: str) -> Optional[str]:
        """根据任务内容分配给最合适的 Agent

        使用简单的关键词匹配：统计任务描述中包含的能力关键词数量，
        匹配最多的 Agent 获得任务。

        Args:
            task: 任务描述文本

        Returns:
            最匹配的 Agent 名称，无匹配时返回 None
        """
        best_agent = None
        best_score = 0

        for name, info in self._agents.items():
            score = sum(1 for cap in info.capabilities if cap in task)
            if score > best_score:
                best_score = score
                best_agent = name

        return best_agent

    def get_capable_agents(self, task: str) -> list[tuple[str, int]]:
        """获取所有能处理该任务的 Agent 及其匹配分数

        Args:
            task: 任务描述

        Returns:
            [(agent_name, score)] 按分数降序排列
        """
        scored = []
        for name, info in self._agents.items():
            score = sum(1 for cap in info.capabilities if cap in task)
            if score > 0:
                scored.append((name, score))

        scored.sort(key=lambda x: x[1], reverse=True)
        return scored
