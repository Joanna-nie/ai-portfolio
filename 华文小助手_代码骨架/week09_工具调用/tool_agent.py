# W9 手写最小工具调用循环（不用框架）
# 依赖：pip install openai python-dotenv
import os
import csv
import sys
import ast
import json
import re
import operator
import datetime

sys.path.insert(0, os.path.dirname(os.path.dirname(os.path.abspath(__file__))))
import weekpath  # noqa: E402  数据路径 + 加载 .env

weekpath.load_env()

import openai  # noqa: E402

VOCAB = weekpath.data_path("生词表.csv")

_client = None


def get_client():
    global _client
    if _client is None:
        key = os.getenv("DEEPSEEK_API_KEY")
        if not key:
            raise RuntimeError("未配置 DEEPSEEK_API_KEY，请先在 .env 中填写")
        _client = openai.OpenAI(base_url="https://api.deepseek.com/v1", api_key=key)
    return _client


def get_time():
    return str(datetime.datetime.now())


# ---- 安全计算：白名单 AST，绝不使用裸 eval ----
_OPS = {
    ast.Add: operator.add, ast.Sub: operator.sub, ast.Mult: operator.mul,
    ast.Div: operator.truediv, ast.Pow: operator.pow, ast.Mod: operator.mod,
    ast.USub: operator.neg, ast.UAdd: operator.pos,
}


def _eval_node(node):
    if isinstance(node, ast.Expression):
        return _eval_node(node.body)
    if isinstance(node, ast.Constant) and isinstance(node.value, (int, float)):
        return node.value
    if isinstance(node, ast.BinOp) and type(node.op) in _OPS:
        return _OPS[type(node.op)](_eval_node(node.left), _eval_node(node.right))
    if isinstance(node, ast.UnaryOp) and type(node.op) in _OPS:
        return _OPS[type(node.op)](_eval_node(node.operand))
    raise ValueError("只允许数字与 + - * / ** % 运算")


def calc(expr):
    """教学演示用：只做四则运算。为什么不用 eval？
    因为 eval 会执行任意 Python 代码，是典型的安全反模式（本课程伦理红线之一）。"""
    try:
        return str(_eval_node(ast.parse(str(expr), mode="eval")))
    except ZeroDivisionError:
        return "错误：除数为 0"
    except Exception as e:
        return "拒绝计算：%s" % e


def hsk_level(word):
    with open(VOCAB, encoding="utf-8") as f:
        for row in csv.DictReader(f):
            if row["词汇"].strip() == str(word).strip():
                return "%s 是 %s 级" % (word, row["HSK等级"])
    return "未找到 %s" % word

def evaluate_text_difficulty(text, target_level="4"):
    """评估课文难度：输入课文和目标等级，输出生词覆盖率与超纲词。"""
    import re
    words = re.findall(r'[\u4e00-\u9fa5]+', text)
    
    vocab_dict = {}
    with open(VOCAB, encoding="utf-8") as f:
        for row in csv.DictReader(f):
            vocab_dict[row["词汇"].strip()] = row["HSK等级"].strip()
            
    total_words = len(words)
    if total_words == 0:
        return "评估失败：未识别到有效中文词汇。"
        
    covered_words = 0
    out_of_syllabus = []
    
    for w in words:
        if w in vocab_dict:
            level = vocab_dict[w]
            if level.isdigit() and level > target_level:
                out_of_syllabus.append(w)
            else:
                covered_words += 1
        else:
            out_of_syllabus.append(w)
            
    coverage_rate = (covered_words / total_words) * 100
    result = f"课文难度评估（目标HSK{target_level}）：\n"
    result += f"- 生词覆盖率：{coverage_rate:.1f}%\n"
    if out_of_syllabus:
        unique_out = list(set(out_of_syllabus))[:10]
        result += f"- 超纲词（前10个）：{'、'.join(unique_out)}"
    else:
        result += "- 未发现超纲词，非常适合当前等级。"
    return result

TOOLS = {
    "get_time": get_time, 
    "current_time": get_time, 
    "calc": calc, 
    "hsk_level": hsk_level,
    "evaluate_text_difficulty": evaluate_text_difficulty  # 新增
}
SYS = ("你是国际中文助教。可用工具只有这4个：get_time（查当前时间，无参数）、"
       "calc（四则运算，如 calc('35*24')）、hsk_level（查生词 HSK 等级，如 hsk_level('把')）、"
       "evaluate_text_difficulty（评估课文难度，如 evaluate_text_difficulty('今天天气很好', '4')）。"
       '如需调用，只输出一行 JSON，格式：{"tool": "工具名", "args": [参数]}；'
       "一次只调用一个工具，绝不编造不存在的工具名；无需工具时直接回答。")


def parse_calls(txt):
    """容错解析：提取所有并列的 JSON 工具调用。"""
    s = (txt or "").strip()
    s = s.replace("```json", "").replace("```", "").strip()
    calls = []
    # 找出所有的 {...} 块
    for blk in re.findall(r"\{.*?\}", s, re.S):
        try:
            obj = json.loads(blk)
            if isinstance(obj, dict):
                calls.append(obj)
        except Exception:
            pass
    return calls


def run(user_msg, max_calls=2):
    msgs = [{"role": "system", "content": SYS}, {"role": "user", "content": user_msg}]
    for _ in range(max_calls):
        txt = get_client().chat.completions.create(
            model="deepseek-chat", messages=msgs).choices[0].message.content
        
        # 解析出所有要调用的工具
        calls = [c for c in parse_calls(txt) if isinstance(c.get("tool"), str) and c.get("tool") in TOOLS]
        
        # 如果模型没调工具，直接返回它的回答
        if not calls:
            return txt
            
        # 批量执行工具
        results = []
        for call in calls:
            args = call.get("args") or []
            if not isinstance(args, list):
                results.append("工具参数格式错误：%r" % (args,))
                continue
            try:
                results.append("%s%r → %s" % (call["tool"], args, TOOLS[call["tool"]](*args)))
            except Exception as e:
                results.append("工具执行失败：%s" % e)
                
        # 把工具结果打包回喂给模型
        msgs += [{"role": "assistant", "content": txt},
                 {"role": "user", "content": "工具返回：%s。请据此作答。" % "；".join(results)}]
                 
    # 达到上限后强制收口
    return get_client().chat.completions.create(
        model="deepseek-chat", messages=msgs).choices[0].message.content


if __name__ == "__main__":
    q = " ".join(sys.argv[1:]) or "'把'字是 HSK 几级词汇？现在几点了？"
    print("用户输入：", q)
    print("助手：", run(q))