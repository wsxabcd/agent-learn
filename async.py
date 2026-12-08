import asyncio


async def fetch(name, fail=False):
    await asyncio.sleep(1)
    if fail:
        raise RuntimeError(f"{name} 出错了!")
    return f"{name} 成功"


async def main():
    results = await asyncio.gather(
        fetch("任务1"),
        fetch("任务2", fail=True),
        fetch("任务3"),
        return_exceptions=True,  # 关键
    )
    print("✅ return_exceptions=True 的结果:")
    for r in results:
        print(f"  {r!r}")  # 你会看到:成功的是字符串,失败的是异常对象

asyncio.run(main())