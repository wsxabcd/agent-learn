# -*- coding: utf-8 -*-
"""
MCP 服务器:把工具暴露出去,供任何 MCP 客户端调用。
这个文件自己不会直接跑,是由客户端通过 stdio 协议启动的。
"""
from mcp.server.mcpserver import MCPServer

mcp = MCPServer("我的工具服务器")


@mcp.tool()
def add(a: int, b: int) -> int:
    """两数相加"""
    return a + b


@mcp.tool()
def get_weather(city: str) -> str:
    """查询城市天气(假数据)"""
    data = {"北京": "晴, 25°C", "上海": "多云, 28°C"}
    return data.get(city, f"{city}: 没查到")


if __name__ == "__main__":
    mcp.run()  # 默认用 stdio 传输,等客户端来连
