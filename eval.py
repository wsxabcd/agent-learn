# -*- coding: utf-8 -*-
"""评测:eval harness(测试集 + LLM 判分 + 隔离 + 报告)。"""
from config import client, MODEL, SYSTEM_PROMPT
from tools import TOOLS
from agent import Agent


def judge(question: str, answer: str, expected: str) -> bool:
    """用另一个 LLM 当判分员,判断回答是否正确。"""
    resp = client.chat.completions.create(
        model=MODEL,
        messages=[
            {"role": "system", "content": "你是评测员。判断回答是否正确回答了问题。只输出一个字:对 或 错。"},
            {"role": "user", "content": f"问题:{question}\n正确答案应包含:{expected}\n实际回答:{answer}"},
        ],
    )
    verdict = resp.choices[0].message.content.strip()
    print(f"  [判分员] {verdict}")
    return "对" in verdict and "错" not in verdict


TEST_CASES = [
    ("3 加 4 等于多少?",    "7"),
    ("5 乘以 6 等于多少?",  "30"),
    ("北京今天天气怎么样?", "晴"),
    ("10 除以 2 等于多少?", "5"),
]


def run_eval(agent=None):
    """跑一遍评测:每题独立记忆,最后报通过率。"""
    if agent is None:
        agent = Agent("通用助手", SYSTEM_PROMPT, TOOLS)

    total = len(TEST_CASES)
    passed = 0
    for i, (question, expected) in enumerate(TEST_CASES, 1):
        agent.reset()  # 关键:每题都用干净记忆
        print(f"\n========== 评测第 {i} 题: {question} ==========")
        answer = agent.run(question) or ""
        ok = judge(question, answer, expected)
        passed += 1 if ok else 0
        print(f"  >>> 判分: {'通过' if ok else '失败'}")
    print(f"\n========== 评测结果: {passed}/{total} 通过 ==========")
