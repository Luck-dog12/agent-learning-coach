"""工具声明与工具白名单。新增工具必须经过这里。"""

import json

from app.retrieval import search_knowledge
from app.tools.progress import get_progress_for_agent

TOOL_SCHEMAS = [
    {
        "type": "function",
        "function": {
            "name": "get_learning_progress",
            "description": "仅当用户询问学习进度、已完成天数或下一步任务时使用。",
            "parameters": {
                "type": "object",
                "properties": {},
                "required": [],
                "additionalProperties": False,
            },
        },
    },
    {
        "type": "function",
        "function": {
            "name": "search_knowledge",
            "description": "回答 Agent、RAG、工具调用等课程知识问题前，从本地资料中查找证据。",
            "parameters": {
                "type": "object",
                "properties": {
                    "query": {
                        "type": "string",
                        "description": "用于检索的简短问题或关键词",
                    }
                },
                "required": ["query"],
                "additionalProperties": False,
            },
        },
    },
]


def call_tool(tool_name: str, raw_arguments: str) -> str:
    """执行白名单工具，并将结果统一编码为 JSON 字符串。"""
    try:
        arguments = json.loads(raw_arguments or "{}")
    except json.JSONDecodeError:
        return json.dumps({"ok": False, "error": "参数不是合法 JSON"}, ensure_ascii=False)

    # 每个工具各自验证参数并返回结果；分支结束后立即 return，
    # 所以不同工具的变量和逻辑不会彼此串扰。
    if tool_name == "search_knowledge":
        query = arguments.get("query")
        if not isinstance(query, str) or not query.strip():
            return json.dumps(
                {"ok": False, "error": "query 必须是非空字符串"},
                ensure_ascii=False,
            )

        results = search_knowledge(query)
        return json.dumps(
            {
                "ok": True,
                "results": [
                    {"source": item.source, "text": item.text, "score": item.score}
                    for item in results
                ],
            },
            ensure_ascii=False,
        )

    if tool_name == "get_learning_progress":
        if arguments:
            return json.dumps(
                {"ok": False, "error": "此工具不接受参数"},
                ensure_ascii=False,
            )

        try:
            return json.dumps(
                {"ok": True, "data": get_progress_for_agent()},
                ensure_ascii=False,
            )
        except Exception as error:
            return json.dumps(
                {"ok": False, "error": f"读取进度失败：{error}"},
                ensure_ascii=False,
            )

    # 未登记名称一律拒绝；绝不将模型返回的名字转为任意函数调用。
    return json.dumps({"ok": False, "error": "工具不在白名单中"}, ensure_ascii=False)
