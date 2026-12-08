import asyncio
import os
import time
from openai import AsyncOpenAI
import config  # 导入即加载 .env(和你的 agent 一样)

MODEL = config.MODEL
aclient = AsyncOpenAI(
    api_key=os.getenv("DASHSCOPE_API_KEY"),
    base_url=os.getenv("DASHSCOPE_BASE_URL", "https://dashscope.aliyuncs.com/compatible-mode/v1"),
)


async def ask(q: str) -> str:
    """异步问一次 LLM"""
    resp = await aclient.chat.completions.create(
        model=MODEL,
        messages=[{"role": "user", "content": q}],
    )
    return resp.choices[0].message.content


QUESTIONS = [
    "用一句话解释什么是异步",
    "1 + 1 等于几?",
    "北京是哪个国家的首都?",
]


async def main():
    # 串行:一个一个等
    start = time.time()
    for q in QUESTIONS:
        print("  ", await ask(q))
    print(f"串行耗时 {time.time() - start:.1f} 秒\n")

    # 并行:同时发三个请求
    start = time.time()
    answers = await asyncio.gather(*(ask(q) for q in QUESTIONS))
    for a in answers:
        print("  ", a)
    print(f"并行耗时 {time.time() - start:.1f} 秒")


asyncio.run(main())