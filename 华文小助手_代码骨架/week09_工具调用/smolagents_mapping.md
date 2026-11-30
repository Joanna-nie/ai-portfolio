# smolagents 与手写循环对照映射表

| 我写的 tool_agent.py | smolagents 里对应什么 |
| :--- | :--- |
| TOOLS 字典（函数名到函数的映射） | `@tool` 装饰器将带类型注解的函数变为 Tool，注册给 Agent |
| SYS 提示词要求输出 JSON | 框架内部使用模型原生 tool calling 模板（prompt template） |
| parse_calls 正则提取与解析 JSON | 框架内部解析 `ChatMessageToolCall`，无需手写正则 |
| TOOLS[name](*args) 执行与异常兜底 | 框架按 `Tool.inputs` 自动校验参数并执行，结果转为消息 |
| run() 手动回喂与 max_calls 循环控制 | 框架 `MultiStepAgent` 管理循环步数与终止条件 |