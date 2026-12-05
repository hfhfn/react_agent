"""
模拟搜索工具 - 返回预设的搜索结果

模拟搜索引擎的行为，根据关键词返回预设的结果。
"""

from react_agent.core.base_tool import BaseTool, ToolParameter, ToolResult


class SearchTool(BaseTool):
    """模拟搜索引擎工具

    根据关键词返回预设的搜索结果。
    用于教学演示信息检索场景。

    调用格式：search[query=ReAct框架]
    """

    # 预设搜索结果数据库
    _SEARCH_DATA = {
        "ReAct": [
            "ReAct: Synergizing Reasoning and Acting in Language Models (Yao et al., 2022)",
            "ReAct 框架通过交替进行推理（Reasoning）和行动（Acting）来解决复杂任务",
            "ReAct 的核心是 思维-行动-观察（TAO）循环",
        ],
        "MCP": [
            "Model Context Protocol (MCP) 是 Anthropic 提出的模型上下文协议",
            "MCP 定义了 LLM 与外部工具之间的标准通信协议",
            "MCP 支持工具注册、发现和安全调用",
        ],
        "LLM": [
            "大语言模型（LLM）是基于 Transformer 架构的生成式 AI 模型",
            "主流 LLM 包括 GPT-4、Claude、Qwen、LLaMA 等",
            "LLM Agent 是基于 LLM 的自主决策系统",
        ],
        "Python": [
            "Python 是一种通用的高级编程语言",
            "Python 3.12 引入了类型参数语法和性能改进",
            "Python 生态系统拥有丰富的 AI/ML 库",
        ],
        "航班": [
            "国内主要航空公司：国航(CA)、东航(MU)、南航(CZ)、海航(HU)",
            "航班查询可通过各航司官网或携程、飞猪等平台",
            "建议提前14天购票可获得较优惠价格",
        ],
    }

    @property
    def name(self) -> str:
        return "search"

    @property
    def description(self) -> str:
        return "搜索引擎，根据关键词搜索相关信息"

    @property
    def parameters(self) -> list[ToolParameter]:
        return [
            ToolParameter(
                name="query",
                type="string",
                description="搜索关键词",
                required=True,
            )
        ]

    def run(self, query: str = "", **kwargs) -> ToolResult:
        """执行模拟搜索"""
        if not query:
            return ToolResult(success=False, error="请提供搜索关键词")

        # 在预设数据中查找匹配的结果
        results = []
        for keyword, items in self._SEARCH_DATA.items():
            if keyword.lower() in query.lower() or query.lower() in keyword.lower():
                results.extend(items)

        if not results:
            return ToolResult(
                success=True,
                output=f"搜索 '{query}' 未找到相关结果。请尝试其他关键词。",
            )

        # 格式化搜索结果
        lines = [f"搜索 '{query}' 的结果："]
        for i, result in enumerate(results[:5], 1):
            lines.append(f"  {i}. {result}")

        return ToolResult(success=True, output="\n".join(lines))
