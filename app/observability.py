"""只记录调试必须的信息；绝不记录 API Key。"""

import json
import logging
import uuid
from datetime import datetime, timezone

logging.basicConfig(level=logging.INFO, format="%(message)s")
logger = logging.getLogger("learning_coach")


def new_run_id() -> str:
    return uuid.uuid4().hex[:12]


def log_event(run_id: str, event: str, **data: object) -> None:
    # JSON 日志便于后续查询；default=str 防止日期等对象导致记录失败。
    payload = {
        "time": datetime.now(timezone.utc).isoformat(),
        "run_id": run_id,
        "event": event,
        **data,
    }
    logger.info(json.dumps(payload, ensure_ascii=False, default=str))