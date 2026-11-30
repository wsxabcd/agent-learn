# -*- coding: utf-8 -*-
"""
MCP 客户端:连接上面的服务器,跨进程调用它的工具。
注意:add 和 get_weather 不在这里,它们在另一个进程(mcp_server.py)里。
"""
import asyncio
import sys
from mcp import ClientSession, StdioServerParameters
from mcp.client.stdio import stdio_client


async def main():
    # 用当前 Python 去启动 mcp_server.py(一个独立的进程)
    params = StdioServerParameters(command=sys.executable, args=["mcp_server.py"])

    # 建立 stdio 连接
    async with stdio_client(params) as (read, write):
        async with ClientSession(read, write) as session:
            await session.initialize()

            # 看看服务器提供了哪些工具
            tools = await session.list_tools()
            print("服务器提供的工具:", [t.name for t in tools.tools])

            # 跨进程调用 add
            r = await session.call_tool("add", {"a": 3, "b": 4})
            print("调用 add(3, 4) →", r.content[0].text)

            # 跨进程调用 get_weather
            r2 = await session.call_tool("get_weather", {"city": "北京"})
            print("调用 get_weather('北京') →", r2.content[0].text)


asyncio.run(main())
