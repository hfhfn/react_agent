"""
行动解析器模块 - 从 LLM 输出中提取结构化行动

将 LLM 的自由文本输出解析为结构化的行动指令。
支持的格式：
    思维：<推理过程>
    行动：<工具名>[<参数>]

解析器需要处理 LLM 输出的各种不规范情况，
包括多余空格、缺少字段、格式错误等。
"""

import re
from dataclasses import dataclass
from typing import Optional


@dataclass
class ParsedAction:
    """解析后的行动结构

    Attributes:
        thought: LLM 的思维推理过程
        tool_name: 要调用的工具名称
        tool_input: 传递给工具的参数字符串
        is_finish: 是否为终止行动（调用 finish 工具）
        raw_text: 原始 LLM 输出文本
    """

    thought: str = ""
    tool_name: str = ""
    tool_input: str = ""
    is_finish: bool = False
    raw_text: str = ""


class ActionParser:
    """LLM 输出解析器

    从 LLM 的自由文本响应中提取思维和行动信息。
    使用正则表达式匹配，并处理各种边界情况。

    支持的格式示例：
        思维：我需要查询北京的天气
        行动：weather[city=北京]

        Thought: I need to check the weather
        Action: weather[city=Beijing]
    """

    # 匹配思维部分（支持中英文标签）
    THOUGHT_PATTERN = re.compile(
        r"(?:思维|Thought)\s*[：:]\s*(.*?)(?=(?:行动|Action)\s*[：:]|$)",
        re.DOTALL,
    )

    # 匹配行动部分：工具名[参数]
    ACTION_PATTERN = re.compile(
        r"(?:行动|Action)\s*[：:]\s*(\w+)\s*\[([^\]]*)\]",
        re.DOTALL,
    )

    # 匹配没有参数的行动：工具名[]
    ACTION_NO_PARAMS_PATTERN = re.compile(
        r"(?:行动|Action)\s*[：:]\s*(\w+)\s*\[\s*\]",
    )

    def parse(self, llm_output: str) -> ParsedAction:
        """解析 LLM 输出文本

        Args:
            llm_output: LLM 返回的原始文本

        Returns:
            ParsedAction: 解析后的结构化行动

        解析逻辑：
        1. 提取思维部分
        2. 提取行动部分（工具名和参数）
        3. 检查是否为终止行动（finish 工具）
        4. 如果无法解析行动，将整段文本作为思维返回
        """
        result = ParsedAction(raw_text=llm_output)

        # 提取思维
        thought_match = self.THOUGHT_PATTERN.search(llm_output)
        if thought_match:
            result.thought = thought_match.group(1).strip()

        # 提取行动
        action_match = self.ACTION_PATTERN.search(llm_output)
        if action_match:
            result.tool_name = action_match.group(1).strip()
            result.tool_input = action_match.group(2).strip()
            result.is_finish = result.tool_name.lower() == "finish"
        else:
            # 尝试匹配无参数的行动
            no_params_match = self.ACTION_NO_PARAMS_PATTERN.search(llm_output)
            if no_params_match:
                result.tool_name = no_params_match.group(1).strip()
                result.tool_input = ""
                result.is_finish = result.tool_name.lower() == "finish"

        # 如果没有提取到思维，将整段文本作为思维（LLM 可能未遵循格式）
        if not result.thought and not result.tool_name:
            result.thought = llm_output.strip()

        return result

    def parse_tool_input(self, tool_input: str) -> dict[str, str]:
        """将工具参数字符串解析为字典

        支持的格式：
            "city=北京, date=2024-01-01"  →  {"city": "北京", "date": "2024-01-01"}
            "北京"  →  {"query": "北京"}  （单个无键参数）
            ""  →  {}  （空参数）

        Args:
            tool_input: 工具参数字符串

        Returns:
            dict: 参数键值对
        """
        if not tool_input.strip():
            return {}

        # 尝试键值对格式: key=value, key2=value2
        if "=" in tool_input:
            params = {}
            # 使用正则分割，支持值中包含逗号的情况
            pairs = re.split(r",\s*(?=\w+=)", tool_input)
            for pair in pairs:
                if "=" in pair:
                    key, value = pair.split("=", 1)
                    params[key.strip()] = value.strip()
            return params

        # 单个值，作为默认的 query 参数
        return {"query": tool_input.strip()}
