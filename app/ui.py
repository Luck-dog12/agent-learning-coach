"""最小 Streamlit 界面，直接调用本项目 Python 函数，便于演示。"""

import sys
from pathlib import Path

import streamlit as st

# Streamlit 运行 app/ui.py 时会把 app/ 而非项目根目录放到导入路径中。
# 将项目根目录放到最前面，才能稳定使用 `from app...` 形式的包导入。
PROJECT_ROOT = Path(__file__).resolve().parent.parent
if str(PROJECT_ROOT) not in sys.path:
    sys.path.insert(0, str(PROJECT_ROOT))

from app.agent import answer
from app.plan_generator import generate_plan_draft
from app.workflow import submit_draft

st.set_page_config(page_title="学习教练 Agent")
st.title("学习教练 Agent")
st.caption("模型建议是草稿；只有明确确认后才应保存。")

question = st.text_input("问一个关于进度或课程知识的问题")
if st.button("提问") and question:
    with st.spinner("正在运行 Agent..."):
        st.write(answer(question))

request = st.text_area("描述你的学习目标，例如：每天 30 分钟，想学习 RAG")
if st.button("生成计划草稿") and request:
    draft = submit_draft(generate_plan_draft(request))
    st.subheader("待确认草稿")
    st.json(draft.model_dump(mode="json"))
    st.warning("这一步没有保存学习计划。确认按钮将在下一次课程迭代中接入。")
