# 学科智能问答助手 Capstone v2.0

## 功能
- 面向国际中文 HSK3-4 教学的智能助手，可基于课文生成分步备课方案。
- 支持本地优先/云端优先双引擎切换，RAG 知识库先检索再生成。
- 主线 Streamlit 页面整合双引擎、RAG 检索与多步规划；作品集另保留工具调用、MCP、低代码智能体、多模态图像与语音、情绪标签小游戏等可独立运行模块。

## 怎么装
- `cd 华文小助手_代码骨架`
- `python -m pip install -r requirements.txt`
- 若缺 streamlit：`python -m pip install streamlit python-dotenv`
- 配置 `.env`：`QWEN_API_KEY=你的百炼Key`；如需云端点评可配 `DEEPSEEK_API_KEY`（禁止提交 .env）
- 本地模式需：`ollama pull qwen2.5:0.5b`、`ollama pull nomic-embed-text`
- 素材路径：`华文小助手_代码骨架/data/pic1.jpg`、`data/student_speech.mp3`

## 怎么启动
- `cd 华文小助手_代码骨架/week15_部署`
- `python -m streamlit run app.py`
- 浏览器访问 `http://localhost:8501`（端口占用可加 `--server.port 8502`）
- 输入课文名，选择引擎和 RAG 开关，点击“生成备课方案”

## 演示视频
- 2 分钟演示视频链接：https://b23.tv/LR0Jo35

## 已知限制
- 本地 Ollama 未启动或未拉取模型会失败，可切换“云端优先”。
- 本地 0.5b 小模型能力有限，复杂任务可能出现答非所问。
- 图像/语音链路依赖云端 API 与网络，断网仅保留纯文本问答。
- 真实学生录音/照片必须脱敏后使用；本作品使用自编或公开脱敏素材。
- 口语点评与作文评分仅为初评建议，最终成绩需教师复核。
- 实时打断（barge-in）目前用本地状态机模拟取消语义，未接入实时模型。

## 学期能力整合
- W6 双引擎：本地优先、云端兜底、双向异常回退
- W7 RAG：Chroma 检索 + 出处提示
- W8 助手 v1.0：问答粘合层
- W9 工具调用：查 HSK 等级、安全计算器、时间
- W10 MCP：hsk_mcp_server 工具协议
- W11 多步规划：planner_agent 备课方案 + 提示注入实验
- W12 低代码：Coze 作文批改智能体
- W13 小游戏：成语接龙 + 情绪标签
- W14 多模态：看图写话 + 语音转写点评
- W15 部署：Streamlit 启动壳

## 开源与合规
- jieba + pypinyin 组合用于教学分词与注音，许可证核查见 `week13_小游戏/week13_开源自选作业/`
- 开源贡献记录见根目录 `开源贡献记录.md`
- 未复制未授权教程代码；不提交 `.env` 与真实学生隐私素材