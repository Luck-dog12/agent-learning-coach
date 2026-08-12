"""项目当前的命令行入口。"""

from app.agent import answer

if __name__ == "__main__":
    print(answer("今天上海天气如何？"))


#from app.plan_generator import generate_plan_draft
#from app.workflow import submit_draft

#if __name__ == "__main__":
 #   draft = generate_plan_draft("我每天只有 30 分钟，想学习 Agent 的 RAG。")
  #  waiting = submit_draft(draft)

   # from app.plan_store import save_pending_draft
    #save_pending_draft(waiting)

    #print(waiting.model_dump_json(indent=2))
    #print("上面只是草稿，尚未写入 data/approved_plan.json。")