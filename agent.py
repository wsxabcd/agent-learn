import asyncio
import json
from config import async_client, MODEL, MAX_HISTORY_CHARS
from memory import compress_messages


class Agent:
    def __init__(self, name, system_prompt, tools):
        self.name = name
        self.system_prompt = system_prompt
        self.tools = tools
        self.tool_funcs = {t.name: t.func for t in tools}
        self.openai_tools = [t.to_openai() for t in tools]
        self.messages = [{"role": "system", "content": system_prompt}]

    def reset(self):
        self.messages = [{"role": "system", "content": self.system_prompt}]

    async def run(self, user_input, max_turns=8):
        self.messages = compress_messages(self.messages, MAX_HISTORY_CHARS)
        self.messages.append({"role": "user", "content": user_input})

        for turn in range(1, max_turns + 1):
            resp = await async_client.chat.completions.create(
                model=MODEL, messages=self.messages, tools=self.openai_tools)
            msg = resp.choices[0].message

            if msg.tool_calls:
                self.messages.append(msg)
                # 关键:并行执行所有工具调用
                results = await asyncio.gather(
                    *(self._call_tool(tc) for tc in msg.tool_calls),
                    return_exceptions=True,
                )
                for tc, result in zip(msg.tool_calls, results):
                    self.messages.append(
                        {"role": "tool", "tool_call_id": tc.id, "content": str(result)})
                continue
            else:
                self.messages.append(msg)
                return msg.content
        return "(未完成)"

    async def _call_tool(self, tc):
        name = tc.function.name
        args = json.loads(tc.function.arguments)
        print(f"  [{self.name}] 调工具 {name}({args})")
        try:
            return await asyncio.to_thread(self.tool_funcs[name], **args)
        except Exception as e:
            return f"工具出错: {e}"