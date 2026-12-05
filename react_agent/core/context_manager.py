"""
上下文管理模块 - TAO 轨迹管理与裁剪

管理 ReAct 推理过程中的 TAO（思维-行动-观察）轨迹。
当对话历史过长时，自动裁剪早期内容，保留最近几轮完整记录。

核心概念：
- TAOStep: 单个推理步骤的三元组（思维、行动、观察）
- ContextManager: 维护完整轨迹，并在需要时进行智能裁剪
"""

from dataclasses import dataclass, field
from typing import Optional


@dataclass
class TAOStep:
    """单个 TAO（思维-行动-观察）步骤

    ReAct 推理的基本单元。每一步包含：
    - thought: Agent 的推理思考过程
    - action: Agent 决定执行的行动（工具名[参数]）
    - observation: 行动执行后的观察结果

    示例:
        step = TAOStep(
            thought="用户想知道北京的天气，我需要调用天气查询工具",
            action="weather[city=北京]",
            observation="北京：晴，25°C，湿度40%"
        )
    """

    thought: str = ""
    action: str = ""
    observation: str = ""


@dataclass
class ContextManager:
    """TAO 轨迹管理器

    负责存储和管理 ReAct 推理过程中的所有 TAO 步骤。
    当轨迹超过指定长度时，自动裁剪早期内容。

    裁剪策略：保留最近 keep_recent 轮完整记录，
    早期记录生成摘要后丢弃，避免 LLM 上下文窗口溢出。

    Args:
        max_steps: 保存的最大步骤数
        keep_recent: 裁剪时保留的最近步骤数
    """

    max_steps: int = 20
    keep_recent: int = 3
    steps: list[TAOStep] = field(default_factory=list)
    _summary: str = ""

    def add_step(self, step: TAOStep) -> None:
        """添加一个 TAO 步骤，超限时自动裁剪"""
        self.steps.append(step)
        if len(self.steps) > self.max_steps:
            self._trim()

    def _trim(self) -> None:
        """裁剪早期步骤，保留最近 keep_recent 轮

        被裁剪的步骤会生成摘要，以保留关键信息。
        """
        if len(self.steps) <= self.keep_recent:
            return

        # 将早期步骤生成摘要
        old_steps = self.steps[:-self.keep_recent]
        summary_parts = []
        for i, step in enumerate(old_steps, 1):
            summary_parts.append(f"步骤{i}: {step.action} → {step.observation[:50]}...")

        self._summary = "【早期推理摘要】\n" + "\n".join(summary_parts)
        self.steps = self.steps[-self.keep_recent:]

    def get_trajectory_text(self) -> str:
        """获取完整轨迹文本，供 LLM 作为上下文

        Returns:
            格式化的轨迹文本，包含摘要（如有）和所有当前步骤
        """
        parts = []

        if self._summary:
            parts.append(self._summary)
            parts.append("")

        for i, step in enumerate(self.get_display_step_numbers(), 1):
            idx, s = step
            parts.append(f"思维{idx}：{s.thought}")
            parts.append(f"行动{idx}：{s.action}")
            parts.append(f"观察{idx}：{s.observation}")
            parts.append("")

        return "\n".join(parts)

    def get_display_step_numbers(self) -> list[tuple[int, TAOStep]]:
        """获取带序号的步骤列表（考虑裁剪偏移）"""
        offset = self._get_offset()
        return [(i + offset, step) for i, step in enumerate(self.steps, 1)]

    def _get_offset(self) -> int:
        """计算因裁剪产生的序号偏移"""
        if not self._summary:
            return 0
        # 从摘要中统计被裁剪的步骤数
        return self._summary.count("步骤")

    @property
    def step_count(self) -> int:
        """已执行的总步数（包括被裁剪的）"""
        return len(self.steps) + self._get_offset()

    def reset(self) -> None:
        """重置轨迹，清除所有步骤和摘要"""
        self.steps.clear()
        self._summary = ""
