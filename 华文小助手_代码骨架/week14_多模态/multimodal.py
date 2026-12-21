# W14 多模态接入：图像理解 + 语音转写（通义千问 / 阿里云百炼）
# 依赖：pip install openai python-dotenv requests
import os
import sys
import base64
import requests

sys.path.insert(0, os.path.dirname(os.path.dirname(os.path.abspath(__file__))))
import weekpath  # noqa: E402

weekpath.load_env()

import openai  # noqa: E402


def get_qwen_key():
    """优先读取 QWEN_API_KEY，兼容旧的 DASHSCOPE_API_KEY。"""
    key = os.getenv("QWEN_API_KEY") or os.getenv("DASHSCOPE_API_KEY")
    if not key:
        raise RuntimeError(
            "未配置 QWEN_API_KEY。请在项目根目录 .env 中写入：\n"
            "QWEN_API_KEY=sk-你的阿里云百炼Key"
        )
    return key


def vl_client():
    """通义视觉模型：百炼 OpenAI 兼容接口。"""
    return openai.OpenAI(
        base_url="https://dashscope.aliyuncs.com/compatible-mode/v1",
        api_key=get_qwen_key(),
    )


def image_to_exercise(image_path):
    """看图生成一道“看图写话”练习题 + 3 条评分要点。"""
    with open(image_path, "rb") as f:
        img = base64.b64encode(f.read()).decode()

    # 你截图里可用的视觉模型
    model = os.getenv("QWEN_VISION_MODEL", "qwen3.8-flash")

    r = vl_client().chat.completions.create(
        model=model,
        messages=[{
            "role": "user",
            "content": [
                {
                    "type": "text",
                    "text": "基于这张图出一道国际中文“看图写话”练习题，并附 3 条评分要点。"
                },
                {
                    "type": "image_url",
                    "image_url": {
                        "url": f"data:image/jpeg;base64,{img}"
                    }
                },
            ],
        }],
    )
    return r.choices[0].message.content


def _extract_asr_text(data):
    """兼容不同返回结构，提取转写文本。"""
    if isinstance(data, dict):
        # 讲义示例结构
        if isinstance(data.get("sentence"), dict) and data["sentence"].get("text"):
            return data["sentence"]["text"]

        out = data.get("output")
        if isinstance(out, dict):
            if isinstance(out.get("text"), str):
                return out["text"]
            if out.get("choices"):
                content = out["choices"][0]["message"]["content"]
                if isinstance(content, str):
                    return content
                if isinstance(content, list):
                    texts = []
                    for item in content:
                        if isinstance(item, dict) and item.get("text"):
                            texts.append(item["text"])
                    if texts:
                        return "".join(texts)

        if isinstance(data.get("text"), str):
            return data["text"]

    raise RuntimeError("ASR 返回结构未知：\n" + str(data)[:1000])


def speech_to_text(audio_path):
    """通义语音转写：短音频同步识别。"""
    with open(audio_path, "rb") as f:
        b64 = base64.b64encode(f.read()).decode()

    ext = os.path.splitext(audio_path)[1].lower().lstrip(".") or "mp3"
    fmt = ext if ext in ("mp3", "wav") else "mp3"

    # 你截图里的最新版本模型
    model = os.getenv("QWEN_ASR_MODEL", "qwen-audio-3.0-asr-flash")

    # 标准百炼端点；如你用的是教师 Token Plan，可通过环境变量覆盖
    url = os.getenv(
        "QWEN_ASR_URL",
        "https://dashscope.aliyuncs.com/api/v1/services/aigc/multimodal-generation/generation",
    )

    payload = {
        "model": model,
        "input": {
            "messages": [{
                "role": "user",
                "content": [{
                    "type": "input_audio",
                    "input_audio": {
                        "data": f"data:audio/{fmt};base64,{b64}"
                    }
                }]
            }]
        },
        "parameters": {
            "format": fmt,
            "sample_rate": 16000
        }
    }

    headers = {
        "Authorization": "Bearer " + get_qwen_key(),
        "Content-Type": "application/json",
    }

    r = requests.post(url, headers=headers, json=payload, timeout=120)

    # 如果原生端点失败，再尝试 OpenAI 兼容音频转写接口
    if r.status_code != 200:
        try:
            client = vl_client()  # 同一个 base_url + key
            with open(audio_path, "rb") as f:
                tr = client.audio.transcriptions.create(
                    model=model,
                    file=f,
                )
            if getattr(tr, "text", None):
                return tr.text
        except Exception:
            pass

        raise RuntimeError(
            f"ASR 请求失败 {r.status_code}:\n{r.text[:1000]}"
        )

    data = r.json()
    return _extract_asr_text(data)


if __name__ == "__main__":
    pic = weekpath.data_path("pic1.jpg")
    audio = weekpath.data_path("student_speech.mp3")

    if os.path.exists(pic):
        try:
            print("【看图写话】\n", image_to_exercise(pic))
        except Exception as e:
            print("图像处理失败：", e)
    else:
        print("跳过图像：未找到 data/pic1.jpg")

    if os.path.exists(audio):
        try:
            text = speech_to_text(audio)
            print("\n【转写文本】\n", text)

            from llm import LLM
            print(
                "\n【口语点评】\n",
                LLM().ask(
                    "请按口语流利度框架点评这段转写文本：\n" + text,
                    prefer="api"
                )
            )
        except Exception as e:
            print("\n语音处理失败：", e)
    else:
        print("跳过语音：未找到 data/student_speech.mp3")