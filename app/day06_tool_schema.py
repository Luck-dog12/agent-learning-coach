import json

from day05_read_progress import get_learning_progress

# 这个 JSON Schema 会随请求发给模型。此工具没有参数，所以 properties 为空。
TOOLS = [
    {
        "type": "function",
        "function": {
            "name": "get_learning_progress",
            "description": "当用户询问当前学习天数、已完成内容或下一步任务时，读取本地学习进度。",
            "parameters": {
                "type": "object",
                "properties": {},
                "required": [],
                "additionalProperties": False,
            },
        },
    }
]


def execute_tool(tool_name: str, raw_arguments: str) -> str:
    """只允许执行白名单里的工具，并返回 JSON 字符串给模型。"""
    try:
        arguments = json.loads(raw_arguments or "{}")
    except json.JSONDecodeError:
        return json.dumps({"ok": False, "error": "工具参数不是合法 JSON"}, ensure_ascii=False)

    # 这个工具不接受参数。先拒绝多余参数，防止模型猜出不存在的能力。
    if arguments:
        return json.dumps({"ok": False, "error": "get_learning_progress 不接受参数"}, ensure_ascii=False)

    if tool_name == "get_learning_progress":
        return json.dumps(get_learning_progress(), ensure_ascii=False)

    # 永远不要写 eval(tool_name)、getattr(...) 或执行模型返回的任意字符串。
    return json.dumps({"ok": False, "error": f"不允许的工具：{tool_name}"}, ensure_ascii=False)#兜底机制


if __name__ == "__main__":
    print("声明给模型的工具：")
    print(json.dumps(TOOLS, ensure_ascii=False, indent=2))
    print("\\n本地执行结果：")
    print(execute_tool("get_learning_progress", "{}"))
    print(execute_tool("delete_everything", "{}"))