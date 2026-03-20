from .weather_tool import get_weather
from .search_tool import get_attraction

# 将所有工具放入字典，供Agent核心调用
available_tools = {
    "get_weather": get_weather,
    "get_attraction": get_attraction
}