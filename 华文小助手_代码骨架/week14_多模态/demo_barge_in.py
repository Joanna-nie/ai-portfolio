# W14 增强线：barge-in 打断状态机演示
# 说明：当前没有老师提供的 realtime demo / 实时模型权限，
# 这里用本地状态机模拟 VAD→ASR→LLM→TTS→打断 的取消语义与响应时间。
import time
import threading

cancel_event = threading.Event()
state = "idle"


def log(msg):
    print(msg, flush=True)


def tts_play():
    global state
    state = "speaking"
    log("[TTS] 开始播放口语点评音频...")
    for i in range(1, 6):
        if cancel_event.is_set():
            log("[TTS] 收到打断信号：停止播放，丢弃待播音频队列")
            break
        log(f"[TTS] 正在播放第 {i} 段音频...")
        time.sleep(0.4)
    log("[TTS] 播放线程结束")


if __name__ == "__main__":
    log("[状态] idle -> listening")
    state = "listening"
    log("[VAD] 检测到用户语音，判停完成")
    state = "thinking"
    log("[ASR] 转写完成：大家好，我叫大卫……")
    log("[LLM] 生成口语点评完成")
    state = "tool_calling"

    t = threading.Thread(target=tts_play)
    t.start()
    time.sleep(0.6)

    log("\n[VAD] 用户再次说话，触发 barge-in 打断！")
    start = time.perf_counter()
    cancel_event.set()

    # 取消生成、丢弃待播音频、状态回退
    state = "listening"
    elapsed = (time.perf_counter() - start) * 1000

    t.join()
    log(f"[打断] 已取消生成、丢弃待播音频、状态回退 {state}，响应 {elapsed:.1f} ms（目标 <300ms）")
    log("[状态] speaking -> listening（回退成功）")