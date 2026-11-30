# -*- coding: utf-8 -*-
"""Agent:名字 + 人设 + 工具 + 记忆 + 核心循环(ReAct)。"""
import json
from config import client, MODEL, MAX_HISTORY_CHARS
from memory import compress_messages


class Agent:
    """一个 agent = 名字 + 人设 + 工具 + 记忆。"""

    def __init__(self, name, system_prompt, tools):
        self.name = name
        self.system_prompt = system_prompt
        self.tools = tools
        self.tool_funcs = {t.name: t.func for t in tools}
        self.openai_tools = [t.to_openai() for t in tools]
        self.messages = [{"role": "system", "content": system_prompt}]

    def reset(self):
        """清空记忆,回到初始状态。"""
        self.messages = [{"role": "system", "content": self.system_prompt}]

    def run(self, user_input, max_turns=8):
        """跑一轮对话:先压缩历史,再进入 ReAct 循环。"""
        self.messages = compress_messages(self.messages, MAX_HISTORY_CHARS)
        self.messages.append({"role": "user", "content": user_input})

        for turn in range(1, max_turns + 1):
            resp = client.chat.completions.create(
                model=MODEL, messages=self.messages, tools=self.openai_tools)
            msg = resp.choices[0].message

            if msg.tool_calls:
                self.messages.append(msg)
                for tc in msg.tool_calls:
                    name = tc.function.name
                    args = json.loads(tc.function.arguments)
                    print(f"  [{self.name}] 调工具 {name}({args})")
                    try:
                        result = self.tool_funcs[name](**args)
                    except Exception as e:
                        result = f"工具出错: {e}"
                    self.messages.append(
                        {"role": "tool", "tool_call_id": tc.id, "content": str(result)})
                continue
            else:
                self.messages.append(msg)
                return msg.content
        return "(未完成)"
