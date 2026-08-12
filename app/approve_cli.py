"""最小人工确认界面。用户不输入 y，就不会写入正式计划。"""

from app.plan_store import load_pending_draft, save_pending_draft
from app.workflow import approve_draft, save_draft

draft = load_pending_draft()
if draft is None:
    print("没有待确认草稿。请先运行第 19 天的生成流程。")
else:
    print(draft.model_dump_json(indent=2))
    choice = input("确认保存吗？输入 y 确认，其余任意输入取消：").strip().lower()
    if choice == "y":
        saved = save_draft(approve_draft(draft))
        print(f"已保存，状态：{saved.status}")
    else:
        # 非 y 不进行写入，草稿仍留在 pending_draft.json，可下次继续处理。
        save_pending_draft(draft)
        print("未保存正式计划，草稿已保留。")