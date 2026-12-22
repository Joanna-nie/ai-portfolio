# 学科智能问答助手 Capstone v2.0

## 安装
- pip install -r requirements.txt
- 配置 `.env` 中 QWEN_API_KEY / DEEPSEEK_API_KEY（不提交仓库）
- 确认 data/pic1.jpg、data/student_speech.mp3 已准备

## 启动
- streamlit run app.py
- 浏览器访问 localhost:8501 演示

## 开源组合模块
- jieba + pypinyin 组合链：用于课文分词、过滤虚词并自动注音，生成带拼音生词表，接入 RAG 预处理。

## 已知限制
- 图像与语音链路需联网调用云端 API，断网只保留纯文本问答
- 真实学生录音/照片必须脱敏后才能上传
- 口语点评和作文评分仅为初评建议，最终成绩需教师复核