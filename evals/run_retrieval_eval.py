"""读取一个包含多个测试用例的JSON文件，循环对每个问题执行搜索，验证搜索结果是否符合预期，只评测检索是否命中正确来源；不调用模型，因此可重复、低成本。"""

import json
from pathlib import Path

from app.retrieval import search_knowledge

CASES_FILE = Path(__file__).with_name("rag_cases.json")
cases = json.loads(CASES_FILE.read_text(encoding="utf-8"))

correct = 0
for case in cases:
    sources = [result.source for result in search_knowledge(case["question"])]
    if case["should_refuse"]:
        passed = len(sources) == 0
    else:
        passed = case["expected_source"] in sources

    correct += int(passed)
    print(f"{'PASS' if passed else 'FAIL'} | {case['question']} | 检索到：{sources}")

print(f"\\n检索命中率：{correct}/{len(cases)}")