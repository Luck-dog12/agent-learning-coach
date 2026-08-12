"""第 5 天：一个安全、只读、可单独测试的工具函数。"""

import json
from pathlib import Path

# __file__ 是本文件路径；parent.parent 回到项目根目录，所以无论从哪里启动都能找到数据。
PROJECT_ROOT = Path(__file__).resolve().parent.parent
PROGRESS_FILE = PROJECT_ROOT / "data" / "progress.json"


def get_learning_progress() -> dict:
    """读取学习进度。

    这是普通 Python 函数，还没有交给模型。它只有读固定 JSON 文件的能力，
    没有删除文件、执行命令或写数据库的权限。
    """
    if not PROGRESS_FILE.exists():
        # 返回固定错误结构，调用方就不必猜测怎样处理异常。
        return {"ok": False, "error": "学习进度文件不存在"}

    try:
        content = PROGRESS_FILE.read_text(encoding="utf-8")
        progress = json.loads(content)
    except (OSError, json.JSONDecodeError) as error:
        return {"ok": False, "error": f"读取进度失败：{error}"}

    # 只返回业务需要的字段，避免未来把敏感字段无意交给模型。
    return {
        "ok": True,
        "learner_name": progress.get("learner_name"),
        "current_day": progress.get("current_day"),
        "completed_days": progress.get("completed_days", []),
        "next_task": progress.get("next_task", "暂无下一任务"),
    }


if __name__ == "__main__":
    print(get_learning_progress())