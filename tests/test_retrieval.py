"""第 14 天：验证中文资料可以被基础检索命中。"""

from app import retrieval


def test_chinese_query_matches_chinese_document(tmp_path, monkeypatch) -> None:
    """临时资料目录避免依赖真实学习资料，也不会修改 data/knowledge。"""
    document = tmp_path / "tool-calling.md"
    document.write_text(
        "工具调用步骤：模型提出请求、应用验证并执行、结果返回给模型。",
        encoding="utf-8",
    )
    monkeypatch.setattr(retrieval, "KNOWLEDGE_DIR", tmp_path)

    results = retrieval.search_knowledge("工具调用由哪三步组成")

    assert results
    assert results[0].source == "tool-calling.md"
    assert results[0].score > 0


def test_empty_knowledge_base_returns_empty_list(tmp_path, monkeypatch) -> None:
    monkeypatch.setattr(retrieval, "KNOWLEDGE_DIR", tmp_path)

    assert retrieval.search_knowledge("工具调用") == []
