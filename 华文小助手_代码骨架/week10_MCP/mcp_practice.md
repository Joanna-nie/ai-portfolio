# MCP 实验记录 (mcp_practice.md)

## 1. 配置记录
- **服务端**：`hsk_mcp_server.py`，使用 `mcp` 2.x 环境（自适应兼容 1.x），通过 stdio 方式启动并挂起等待连接。
- **客户端**：使用 Python 的 `mcp` 官方库编写的最小客户端 `demo_client.py`，通过 `StdioServerParameters` 拉起服务端进程并连接。

## 2. 调用证据
- **发现工具列表**：`['hsk_level', 'list_by_level', 'count_by_level']`（包含第3个新增工具）
- **调用 `hsk_level('把')` 返回**：`把 -> 3 级`
- **调用 `list_by_level('3')` 返回**：`把、决定 ...`

## 3. 三者辨析（Function Calling vs MCP vs 普通 API）
1. **Function Calling**：模型侧机制。解决模型如何通过输出 JSON 告诉程序“我要调哪个工具”。
2. **MCP**：工具侧协议。解决外部工具如何以统一的标准（如 USB-C）被大模型发现和调用。
3. **普通 API 调用**：程序侧直连。写死在代码逻辑里，没有大模型的自主决策参与。