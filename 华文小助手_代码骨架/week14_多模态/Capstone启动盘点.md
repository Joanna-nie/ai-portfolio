# Capstone 启动盘点表

| 盘点项 | 我的答案 |
| :--- | :--- |
| 作品清单 | 1. W8 学科问答助手 v1.0（llm.py + rag_qa.py）<br>2. W9 工具调用循环 tool_agent.py<br>3. W12 Coze 低代码智能体<br>4. W13 成语接龙小游戏（含情绪标签）<br>5. W13 jieba 开源自选改造<br>6. W14 多模态图像+语音接入 |
| v2.0 范围 | 做“学科智能问答助手 v2.0”：Streamlit 网页壳，整合 W8 RAG 问答、W9 查生词/计算工具、W12 三段式作文反馈、W14 看图写话与语音转写点评；课堂演示挑 2-3 项。 |
| 上线方式 | Streamlit 本地运行（`streamlit run app.py`，localhost:8501），课堂演示稳定，不依赖外网隧道。 |
| README 三节 | 安装：`pip install -r requirements.txt`，配置 `.env` 密钥，准备 `data/pic1.jpg` 与 `data/student_speech.mp3`<br>启动：`streamlit run app.py`<br>已知限制：图像/语音依赖云端 API，断网降级纯文本问答；真实学生素材需脱敏；AI 评分仅初评，最终教师复核。 |