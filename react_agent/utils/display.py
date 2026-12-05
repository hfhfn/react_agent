"""
教学用美化输出模块 - TAO 步骤可视化

提供 TAO（思维-行动-观察）循环的表格展示和结果面板，
帮助学习者直观理解 ReAct 推理过程。
"""

import io
import sys

from rich.console import Console
from rich.table import Table
from rich.panel import Panel
from rich.text import Text
from typing import TYPE_CHECKING

if TYPE_CHECKING:
    from react_agent.core.context_manager import TAOStep, ContextManager

# 在 Windows 上使用 UTF-8 输出避免 GBK 编码问题
_file = io.TextIOWrapper(sys.stdout.buffer, encoding="utf-8", errors="replace") if sys.platform == "win32" else None
console = Console(file=_file) if _file else Console()


def display_tao_step(step: "TAOStep", step_number: int) -> None:
    """以面板形式展示单个 TAO 步骤"""
    panel_content = Text()
    panel_content.append("[思维]\n", style="cyan bold")
    panel_content.append(f"  {step.thought}\n\n", style="cyan")
    panel_content.append("[行动]\n", style="green bold")
    panel_content.append(f"  {step.action}\n\n", style="green")
    panel_content.append("[观察]\n", style="yellow bold")
    panel_content.append(f"  {step.observation}", style="yellow")

    panel = Panel(
        panel_content,
        title=f"[magenta bold]步骤 {step_number}[/magenta bold]",
        border_style="blue",
        expand=False,
    )
    console.print(panel)


def display_trajectory_table(steps: list["TAOStep"]) -> None:
    """以表格形式展示完整的 TAO 轨迹"""
    table = Table(
        title="ReAct 推理轨迹",
        show_header=True,
        header_style="bold magenta",
        border_style="blue",
        expand=True,
    )

    table.add_column("步骤", style="dim", width=6, justify="center")
    table.add_column("思维", style="cyan", ratio=2)
    table.add_column("行动", style="green", ratio=1)
    table.add_column("观察", style="yellow", ratio=2)

    for i, step in enumerate(steps, 1):
        # 截断过长的文本用于表格展示
        thought = _truncate(step.thought, 80)
        action = _truncate(step.action, 40)
        observation = _truncate(step.observation, 80)
        table.add_row(str(i), thought, action, observation)

    console.print(table)


def display_final_result(answer: str, total_steps: int, success: bool) -> None:
    """展示最终结果面板"""
    status = "[OK] 成功" if success else "[X] 失败"
    status_style = "green" if success else "red"

    panel = Panel(
        f"{answer}\n\n[dim]总步数: {total_steps} | 状态: [{status_style}]{status}[/{status_style}][/dim]",
        title="[bold]最终结果[/bold]",
        border_style=status_style,
        expand=False,
    )
    console.print(panel)


def _truncate(text: str, max_length: int) -> str:
    """截断过长的文本"""
    if len(text) <= max_length:
        return text
    return text[:max_length - 3] + "..."
