# M1 会话协议定稿

## ① 事件类型与字段
- **session_id**: 会话唯一标识
- **seq**: 事件序列号（递增）
- **ts**: 时间戳
- **type**: 事件类型（如 user_msg, tool_call, model_reply）
- **payload**: 具体数据内容

## ② 状态机
- `idle` (空闲) -> `listening` (倾听) -> `thinking` (思考) -> `tool_calling` (工具调用) -> `speaking` (输出) -> `idle`
- 支持随时打断：若用户在 speaking 阶段输入，状态回退至 listening。

## ③ 权威与幂等
- **服务端唯一权威**：以服务端记录的会话状态为准。
- **按 seq 去重**：客户端重发或乱序到达的消息，服务端按 seq 序号去重和排序。

## ④ 断线语义
- 客户端断线重连后，携带最后收到的 `seq` 向服务端请求补发，保证消息不丢失。