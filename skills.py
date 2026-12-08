# -*- coding: utf-8 -*-
"""技能与规划:SKILLS(固定流程)+ Planning(动态规划)。"""
from config import client, MODEL, SYSTEM_PROMPT
from tools import TOOLS
from agent import Agent


SKILLS = {
    "analyze_project": {
        "description": "分析当前项目,生成一句话总结到 summary.txt",
        "steps": (
            "1. 用 list_files 列出所有文件\n"
            "2. 识别主程序文件(通常是最大的 .py 或 main/app 开头的)\n"
            "3. 用 read_file 读取主程序\n"
            "4. 用一句话总结它的功能\n"
            "5. 用 write_file 把总结写到 summary.txt"
        ),
    },
}


def make_plan(task: str) -> str:
    """让模型为任务生成一个分步计划。"""
    resp = client.chat.completions.create(
        model=MODEL,
        messages=[
            {"role": "system", "content": "你是任务规划者。把任务拆解成分步计划,每步一行,用 1. 2. 3. 编号,只输出计划本身,不要执行。"},
            {"role": "user", "content": task},
        ],
    )
    return resp.choices[0].message.content


async def run_skill(skill_name: str, task: str = ""):
    """按技能里预写的固定流程执行任务。"""
    skill = SKILLS[skill_name]
    agent = Agent("技能执行者", SYSTEM_PROMPT, TOOLS)
    agent.messages.append({"role": "system", "content":
        f"你正在执行技能「{skill_name}」。严格按照以下步骤操作,不要遗漏:\n{skill['steps']}"})
    return await agent.run(task or skill["description"])


async def run_planned_agent(task: str):
    """先规划,再带着计划执行。"""
    plan = make_plan(task)
    print(f"\n===== 【计划】 =====\n{plan}\n===== 【开始执行】 =====")
    agent = Agent("规划执行者", SYSTEM_PROMPT, TOOLS)
    agent.messages.append({"role": "system", "content":
        f"你的执行计划如下,请严格按照计划逐步完成:\n{plan}"})
    return await agent.run(task)
