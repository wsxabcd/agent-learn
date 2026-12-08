# -*- coding: utf-8 -*-
"""入口:组装 agent、多 agent 调度、以及评测/技能的调用示例。"""
from config import client, MODEL, SYSTEM_PROMPT
from tools import TOOLS
from agent import Agent
from eval import run_eval
from skills import run_skill, run_planned_agent
import asyncio

# 两个专员,各自只有工具子集(能力边界隔离)
MATH_TOOLS = [t for t in TOOLS if t.name in ("add", "multiply", "divide", "double")]
FILE_TOOLS = [t for t in TOOLS if t.name in ("read_file", "write_file", "list_files")]

math_agent = Agent("数学专员", "你是数学专员,只负责算数。", MATH_TOOLS)
file_agent = Agent("文件专员", "你是文件专员,只负责读写文件。", FILE_TOOLS)


async def dispatch(task: str):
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
        return await file_agent.run(task)
    return await math_agent.run(task)


async def chat():
    """和 agent 对话(它会记住上下文)。"""
    agent = Agent("个人助手", SYSTEM_PROMPT, TOOLS)
    print("=== 你的 Personal Agent ===")
    print("直接输入消息开始对话,输入 quit 退出。")
    while True:
        user_input = input("\n你> ").strip()
        if user_input.lower() in ("quit", "exit", "退出", "q"):
            print("再见!")
            break
        if not user_input:
            continue
        answer = await agent.run(user_input)
        print(f"\n助手> {answer}")


if __name__ == "__main__":
    import sys


    async def _main():
        mode = sys.argv[1] if len(sys.argv) > 1 else "chat"
        if mode == "chat":
            await chat()
        elif mode == "eval":
            await run_eval()
        elif mode == "skill":
            await run_skill("analyze_project")
        elif mode == "dispatch":
            print("答案:", await dispatch("帮我算 3 加 4"))
            print("答案:", await dispatch("帮我看看当前目录有哪些文件"))
        else:
            print("用法: python main.py [chat|eval|skill|dispatch]")


    asyncio.run(_main())
