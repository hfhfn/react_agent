"""
天气查询工具 - 模拟天气数据

返回预设的天气信息，用于教学演示。
"""

from react_agent.core.base_tool import BaseTool, ToolParameter, ToolResult


class WeatherTool(BaseTool):
    """天气查询工具（模拟数据）

    调用格式：weather[city=北京]
    """

    # 模拟天气数据库
    _WEATHER_DATA = {
        "北京": {"condition": "晴", "temperature": 25, "humidity": 40, "wind": "北风3级"},
        "上海": {"condition": "多云", "temperature": 28, "humidity": 65, "wind": "东南风2级"},
        "广州": {"condition": "阵雨", "temperature": 32, "humidity": 80, "wind": "南风2级"},
        "深圳": {"condition": "雷阵雨", "temperature": 30, "humidity": 85, "wind": "西南风3级"},
        "杭州": {"condition": "晴转多云", "temperature": 27, "humidity": 55, "wind": "东风2级"},
        "成都": {"condition": "阴", "temperature": 22, "humidity": 70, "wind": "微风"},
        "武汉": {"condition": "晴", "temperature": 29, "humidity": 50, "wind": "南风2级"},
        "西安": {"condition": "多云", "temperature": 24, "humidity": 45, "wind": "东北风2级"},
        "南京": {"condition": "晴", "temperature": 26, "humidity": 50, "wind": "东风3级"},
        "重庆": {"condition": "阴转小雨", "temperature": 23, "humidity": 75, "wind": "微风"},
    }

    @property
    def name(self) -> str:
        return "weather"

    @property
    def description(self) -> str:
        return "查询指定城市的天气信息（支持国内主要城市）"

    @property
    def parameters(self) -> list[ToolParameter]:
        return [
            ToolParameter(
                name="city",
                type="string",
                description="城市名称，如 '北京'、'上海'",
                required=True,
            )
        ]

    def run(self, city: str = "", query: str = "", **kwargs) -> ToolResult:
        """查询城市天气

        Args:
            city: 城市名称
            query: 备选参数名
        """
        city_name = city or query
        if not city_name:
            return ToolResult(success=False, error="请提供城市名称")

        # 查找天气数据（支持部分匹配）
        weather = None
        for key, data in self._WEATHER_DATA.items():
            if key in city_name or city_name in key:
                weather = data
                city_name = key
                break

        if weather is None:
            available = "、".join(self._WEATHER_DATA.keys())
            return ToolResult(
                success=False,
                error=f"未找到 '{city_name}' 的天气数据。支持的城市：{available}",
            )

        output = (
            f"{city_name}天气：{weather['condition']}，"
            f"温度 {weather['temperature']}°C，"
            f"湿度 {weather['humidity']}%，"
            f"风力 {weather['wind']}"
        )
        return ToolResult(success=True, output=output)
