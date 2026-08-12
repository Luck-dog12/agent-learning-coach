"""工具白名单的单元测试：运行它们不花模型费用。"""

import json

from app.retrieval import SearchResult
from app.tools.registry import call_tool


def test_unknown_tool_is_rejected() -> None:
    result = json.loads(call_tool("delete_everything", "{}"))
    assert result["ok"] is False
    assert result["error"] == "工具不在白名单中"


def test_progress_tool_rejects_extra_arguments() -> None:
    result = json.loads(call_tool("get_learning_progress", '{"path": "C:/"}'))
    assert result["ok"] is False
    assert "不接受参数" in result["error"]


def test_progress_tool_reads_allowed_data() -> None:
    result = json.loads(call_tool("get_learning_progress", "{}"))
    assert result["ok"] is True
    assert "current_day" in result["data"]


def test_search_tool_returns_search_results(monkeypatch) -> None:
    """工具注册层应原样转发检索结果，不依赖真实资料文件。"""
    monkeypatch.setattr(
        "app.tools.registry.search_knowledge",
        lambda query: [SearchResult(source="source.md", text="证据", score=2)],
    )

    result = json.loads(call_tool("search_knowledge", '{"query": "工具调用"}'))

    assert result == {
        "ok": True,
        "results": [{"source": "source.md", "text": "证据", "score": 2}],
    }


def test_search_tool_rejects_missing_query() -> None:
    result = json.loads(call_tool("search_knowledge", "{}"))

    assert result["ok"] is False
    assert result["error"] == "query 必须是非空字符串"
