"""
航班工具 - 查询和预订航班（模拟数据）

包含两个工具：
- FlightSearchTool: 航班查询
- FlightBookTool: 航班预订
"""

from react_agent.core.base_tool import BaseTool, ToolParameter, ToolResult


# 模拟航班数据库
_FLIGHT_DATABASE = {
    ("北京", "上海"): [
        {"flight_no": "CA1234", "departure": "08:00", "arrival": "10:30", "price": 680, "seats": 15},
        {"flight_no": "MU5678", "departure": "12:00", "arrival": "14:30", "price": 520, "seats": 8},
        {"flight_no": "CZ9012", "departure": "18:00", "arrival": "20:30", "price": 450, "seats": 3},
    ],
    ("上海", "北京"): [
        {"flight_no": "CA1235", "departure": "09:00", "arrival": "11:30", "price": 700, "seats": 20},
        {"flight_no": "MU5679", "departure": "14:00", "arrival": "16:30", "price": 550, "seats": 5},
    ],
    ("北京", "广州"): [
        {"flight_no": "CZ3456", "departure": "07:30", "arrival": "10:45", "price": 980, "seats": 12},
        {"flight_no": "CA7890", "departure": "15:00", "arrival": "18:15", "price": 850, "seats": 0},
    ],
    ("广州", "北京"): [
        {"flight_no": "CZ3457", "departure": "08:00", "arrival": "11:15", "price": 950, "seats": 10},
    ],
    ("上海", "广州"): [
        {"flight_no": "MU1122", "departure": "10:00", "arrival": "12:45", "price": 760, "seats": 18},
    ],
    ("北京", "成都"): [
        {"flight_no": "CA4567", "departure": "06:30", "arrival": "09:30", "price": 720, "seats": 25},
        {"flight_no": "3U8901", "departure": "13:00", "arrival": "16:00", "price": 580, "seats": 6},
    ],
}

# 已预订航班记录
_BOOKED_FLIGHTS: list[dict] = []


class FlightSearchTool(BaseTool):
    """航班查询工具

    查询两个城市之间的可用航班信息。

    调用格式：flight_search[origin=北京, destination=上海]
    """

    @property
    def name(self) -> str:
        return "flight_search"

    @property
    def description(self) -> str:
        return "查询两个城市之间的航班信息（出发地、目的地）"

    @property
    def parameters(self) -> list[ToolParameter]:
        return [
            ToolParameter(name="origin", type="string", description="出发城市"),
            ToolParameter(name="destination", type="string", description="目的城市"),
        ]

    def run(self, origin: str = "", destination: str = "", **kwargs) -> ToolResult:
        """查询航班"""
        if not origin or not destination:
            return ToolResult(success=False, error="请提供出发城市和目的城市")

        # 查找匹配的航线
        flights = None
        for (orig, dest), flight_list in _FLIGHT_DATABASE.items():
            if orig in origin and dest in destination:
                flights = flight_list
                origin, destination = orig, dest
                break

        if flights is None:
            routes = [f"{o}→{d}" for o, d in _FLIGHT_DATABASE.keys()]
            return ToolResult(
                success=False,
                error=f"未找到 {origin}→{destination} 的航班。可用航线：{', '.join(routes)}",
            )

        # 格式化航班信息
        lines = [f"从{origin}到{destination}的航班："]
        for i, f in enumerate(flights, 1):
            seat_info = f"余{f['seats']}座" if f["seats"] > 0 else "已满"
            lines.append(
                f"  {i}. {f['flight_no']} "
                f"{f['departure']}-{f['arrival']} "
                f"¥{f['price']} ({seat_info})"
            )

        return ToolResult(success=True, output="\n".join(lines))


class FlightBookTool(BaseTool):
    """航班预订工具

    预订指定航班号的机票。

    调用格式：flight_book[flight_no=CA1234, passenger=张三]
    """

    @property
    def name(self) -> str:
        return "flight_book"

    @property
    def description(self) -> str:
        return "预订指定航班号的机票（需要航班号和乘客姓名）"

    @property
    def parameters(self) -> list[ToolParameter]:
        return [
            ToolParameter(name="flight_no", type="string", description="航班号，如 CA1234"),
            ToolParameter(name="passenger", type="string", description="乘客姓名"),
        ]

    def run(self, flight_no: str = "", passenger: str = "", **kwargs) -> ToolResult:
        """预订航班"""
        if not flight_no:
            return ToolResult(success=False, error="请提供航班号")
        if not passenger:
            return ToolResult(success=False, error="请提供乘客姓名")

        flight_no = flight_no.upper()

        # 在数据库中查找航班
        for (origin, dest), flights in _FLIGHT_DATABASE.items():
            for flight in flights:
                if flight["flight_no"] == flight_no:
                    if flight["seats"] <= 0:
                        return ToolResult(
                            success=False,
                            error=f"航班 {flight_no} 已无余座",
                        )

                    # 模拟预订
                    flight["seats"] -= 1
                    booking = {
                        "flight_no": flight_no,
                        "passenger": passenger,
                        "origin": origin,
                        "destination": dest,
                        "departure": flight["departure"],
                        "price": flight["price"],
                    }
                    _BOOKED_FLIGHTS.append(booking)

                    return ToolResult(
                        success=True,
                        output=(
                            f"预订成功！\n"
                            f"航班：{flight_no} {origin}→{dest}\n"
                            f"乘客：{passenger}\n"
                            f"出发时间：{flight['departure']}\n"
                            f"票价：¥{flight['price']}"
                        ),
                    )

        return ToolResult(success=False, error=f"未找到航班号 {flight_no}")
