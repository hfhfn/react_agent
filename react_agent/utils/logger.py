"""
日志工具模块 - 基于 Rich 的美化日志

提供统一的日志接口，支持彩色输出和结构化日志格式。
"""

import io
import sys

from rich.console import Console
from rich.theme import Theme

# 自定义主题
_theme = Theme({
    "thought": "cyan italic",
    "action": "green bold",
    "observation": "yellow",
    "error": "red bold",
    "info": "blue",
    "success": "green",
    "step": "magenta bold",
})

# 在 Windows 上使用 UTF-8 输出避免 GBK 编码问题
_file = io.TextIOWrapper(sys.stdout.buffer, encoding="utf-8", errors="replace") if sys.platform == "win32" else None

# 全局控制台实例
console = Console(theme=_theme, file=_file) if _file else Console(theme=_theme)


def log_thought(step: int, content: str) -> None:
    """输出思维步骤"""
    console.print(f"\n[step]=== 步骤 {step} ===[/step]")
    console.print(f"[thought][思维] {content}[/thought]")


def log_action(tool_name: str, params: str) -> None:
    """输出行动步骤"""
    console.print(f"[action][行动] {tool_name}[{params}][/action]")


def log_observation(content: str) -> None:
    """输出观察结果"""
    console.print(f"[observation][观察] {content}[/observation]")


def log_error(content: str) -> None:
    """输出错误信息"""
    console.print(f"[error][错误] {content}[/error]")


def log_info(content: str) -> None:
    """输出一般信息"""
    console.print(f"[info][i] {content}[/info]")


def log_success(content: str) -> None:
    """输出成功信息"""
    console.print(f"[success][OK] {content}[/success]")


def log_final_answer(answer: str) -> None:
    """输出最终答案"""
    console.print()
    console.rule("[success]最终答案[/success]")
    console.print(f"\n{answer}\n")
    console.rule()
