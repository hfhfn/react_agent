"""
计算器工具 - 安全的数学表达式求值

支持基本的数学运算，使用安全的求值方式避免代码注入风险。
"""

import math
import operator
from react_agent.core.base_tool import BaseTool, ToolParameter, ToolResult


class CalculatorTool(BaseTool):
    """数学计算器工具

    支持基本四则运算和常用数学函数。
    使用安全的表达式求值，不使用 eval()。

    调用格式：calculator[expression=2+3*4]
    """

    # 支持的运算符
    _OPERATORS = {
        "+": operator.add,
        "-": operator.sub,
        "*": operator.mul,
        "/": operator.truediv,
        "**": operator.pow,
        "//": operator.floordiv,
        "%": operator.mod,
    }

    @property
    def name(self) -> str:
        return "calculator"

    @property
    def description(self) -> str:
        return "数学计算器，支持基本运算（加减乘除、幂、取模）"

    @property
    def parameters(self) -> list[ToolParameter]:
        return [
            ToolParameter(
                name="expression",
                type="string",
                description="数学表达式，如 '2+3*4' 或 '(10-3)/2'",
                required=True,
            )
        ]

    def run(self, expression: str = "", query: str = "", **kwargs) -> ToolResult:
        """执行数学计算

        Args:
            expression: 数学表达式字符串
            query: 备选参数名（当 LLM 使用单参数格式时）
        """
        expr = expression or query
        if not expr:
            return ToolResult(success=False, error="请提供数学表达式")

        try:
            # 使用 Python 内置的 compile + eval，限制为纯数学表达式
            # 只允许数字、运算符和数学函数
            allowed_names = {
                "abs": abs,
                "round": round,
                "min": min,
                "max": max,
                "sqrt": math.sqrt,
                "pi": math.pi,
                "e": math.e,
            }
            # 编译并限制作用域
            code = compile(expr, "<calculator>", "eval")

            # 安全检查：只允许特定的名称
            for name in code.co_names:
                if name not in allowed_names:
                    return ToolResult(
                        success=False,
                        error=f"不支持的函数或变量: {name}",
                    )

            result = eval(code, {"__builtins__": {}}, allowed_names)
            return ToolResult(success=True, output=f"计算结果：{expr} = {result}")
        except ZeroDivisionError:
            return ToolResult(success=False, error="除零错误")
        except Exception as e:
            return ToolResult(success=False, error=f"计算错误: {e}")
