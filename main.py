# -*- coding: utf-8 -*-
"""入口:组装 agent、多 agent 调度、以及评测/技能的调用示例。"""
from config import client, MODEL
from tools import TOOLS
from agent import Agent
from eval import run_eval
from skills import run_skill, run_planned_agent


# 两个专员,各自只有工具子集(能力边界隔离)
MATH_TOOLS = [t for t in TOOLS if t.name in ("add", "multiply", "divide", "double")]
FILE_TOOLS = [t for t in TOOLS if t.name in ("read_file", "write_file", "list_files")]

math_agent = Agent("数学专员", "你是数学专员,只负责算数。", MATH_TOOLS)
file_agent = Agent("文件专员", "你是文件专员,只负责读写文件。", FILE_TOOLS)


def dispatch(task: str):
    """调度员:判断任务该派给哪个专员。"""
    r = client.chat.completions.create(
        model=MODEL,
        messages=[
            {"role": "system", "content": "你是调度员。根据任务判断派给谁,只回答一个词:math(算数)或 file(文件)。"},
            {"role": "user", "content": task},
        ],
    )
    choice = r.choices[0].message.content.strip()
    print(f"[调度员] 决定派给: {choice}")
    if "file" in choice:
        return file_agent.run(task)
    return math_agent.run(task)


if __name__ == "__main__":
    # 演示 1:多 agent 调度
    print("答案:", dispatch("帮我算 3 加 4"))
    print("答案:", dispatch("帮我看看当前目录有哪些文件"))

    # 演示 2:评测(也可单独 import 后调用 run_skill / run_planned_agent)
    # run_eval()
