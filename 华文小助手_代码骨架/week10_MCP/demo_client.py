import asyncio
import sys
from mcp import ClientSession, StdioServerParameters
from mcp.client.stdio import stdio_client

async def main():
    # 使用当前 Python 解释器运行服务端脚本
    params = StdioServerParameters(command=sys.executable, args=["hsk_mcp_server.py"])
    async with stdio_client(params) as (r, w):
        async with ClientSession(r, w) as s:
            await s.initialize()
            
            # 第一步：发现工具
            tools = await s.list_tools()
            print("【发现工具】:", [t.name for t in tools.tools])
            
            # 第二步：调用 hsk_level
            res = await s.call_tool("hsk_level", {"word": "把"})
            print("【调用 hsk_level('把') 返回】:", res.content[0].text)
            
            # 第三步：调用 list_by_level 查3级词汇
            res2 = await s.call_tool("list_by_level", {"level": "3"})
            print("【调用 list_by_level('3') 返回】:", res2.content[0].text[:50], "...") # 截取前50字展示

if __name__ == "__main__":
    asyncio.run(main())