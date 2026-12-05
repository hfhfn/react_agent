"""
pytest 配置和共享 fixtures
"""

import sys
import os
import pytest

# 确保项目根目录在路径中
sys.path.insert(0, os.path.dirname(os.path.dirname(os.path.abspath(__file__))))


@pytest.fixture
def mock_responses():
    """预设的 MockLLM 响应序列"""
    return [
        "思维：需要查询天气\n行动：weather[city=北京]",
        "思维：获取到天气信息了\n行动：finish[北京天气晴好，25°C]",
    ]


@pytest.fixture
def flight_booking_responses():
    """航班预订场景的 MockLLM 响应"""
    return [
        "思维：查询航班\n行动：flight_search[origin=北京, destination=上海]",
        "思维：选最便宜的预订\n行动：flight_book[flight_no=CZ9012, passenger=测试用户]",
        "思维：预订成功\n行动：finish[已预订 CZ9012 北京→上海]",
    ]
