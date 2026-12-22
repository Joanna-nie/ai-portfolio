# 组合式使用演示：jieba（分词/词性/教学词典） + pypinyin（自动注音）
import jieba
import jieba.posseg as pseg
from pypinyin import lazy_pinyin

text = "讲解把字句时要注意语序，愚公移山的故事很感人。"

# 1) jieba 自定义教学词典，避免“把字句”被切碎
jieba.add_word("把字句")

result = []
# 2) jieba 词性过滤 + pypinyin 给每个词注音
for word, flag in pseg.cut(text):
    if flag in ("uj", "ul", "p"):  # 过滤助词/介词
        continue
    py = " ".join(lazy_pinyin(word))
    result.append(f"{word}({py}/{flag})")

print("【组合处理结果】")
print(" / ".join(result))