import jieba
import jieba.posseg as pseg

text = "讲解把字句时要注意语序"
print("【改造前-默认分词】：", "/".join(jieba.cut(text)))

# 改动1：添加自定义教学词典
jieba.add_word("把字句")

words = pseg.cut(text)
result = []

# 改动2和3：过滤无意义虚词，并保留词性
for word, flag in words:
    if flag not in ['uj', 'ul', 'p']:  
        result.append(f"{word}({flag})")

print("【改造后-教学专业分词】：", " / ".join(result))