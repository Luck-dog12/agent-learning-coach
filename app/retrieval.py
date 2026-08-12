"""第 14 天：极简关键词检索。每个结果都能定位回原文件。"""

import re
from dataclasses import dataclass
from pathlib import Path

PROJECT_ROOT = Path(__file__).resolve().parent.parent
KNOWLEDGE_DIR = PROJECT_ROOT / "data" / "knowledge"


@dataclass
class SearchResult:
    source: str
    text: str
    score: int


def tokenize(text: str) -> set[str]:
    """将文本转换为可做交集比较的关键词集合。

    中文没有天然空格。若把一整段连续中文当成一个词，用户问题和资料
    只要多一个字就无法匹配。因此这里使用重叠的双字词，例如“工具调用”
    会产生“工具”“具调”“调用”。这是便于理解的基础实现，不是生产级分词器。
    """
    normalized = text.lower()
    tokens: set[str] = set()

    # 英文词按连续字母提取；例如 "tool calling" -> {"tool", "calling"}。
    tokens.update(re.findall(r"[a-zA-Z]+", normalized))

    # 中文片段拆成重叠双字词，保留单字以支持单字查询。
    for phrase in re.findall(r"[\u4e00-\u9fff]+", normalized):
        tokens.update(phrase)
        tokens.update(phrase[index : index + 2] for index in range(len(phrase) - 1))

    return tokens


def search_knowledge(query: str, limit: int = 3) -> list[SearchResult]:
    query_words = tokenize(query)
    results: list[SearchResult] = []


    for path in KNOWLEDGE_DIR.glob("*.md"):
        text = path.read_text(encoding="utf-8")
        score = len(query_words & tokenize(text))  # 查询词与文件词的交集数量。
        if score > 0:
            # 只返回前 500 字，防止把整篇资料塞进下一次模型请求。
            results.append(SearchResult(source=path.name, text=text[:500], score=score))

    return sorted(results, key=lambda item: item.score, reverse=True)[:limit]


if __name__ == "__main__":
    query = "今天上海天气如何"
    results = search_knowledge(query)

    if not results:
        # 空结果也是程序的正常结果，必须明确展示，不能让学习者误以为程序没运行。
        print(f"未找到与“{query}”相关的资料。请检查资料路径、文件内容和关键词。")

    for item in results:
        print(f"来源={item.source} 分数={item.score}\n{item.text}\n---")