# -*- coding: utf-8 -*-
"""
第 1 步:手写一个最小的「对话 + 工具调用」agent
================================================
看懂下面这个 while 循环,你就理解了 agent 的核心。

运行:
    python step1_agent_loop.py

依赖:
    pip install openai
"""
import json
import os
from openai import OpenAI
from datetime import datetime

# ---------- 1. 读取密钥 ----------
def _load_env(path):
    """极简 .env 解析:把 KEY=VALUE 读进 os.environ(不覆盖已存在的)"""
    if not os.path.exists(path):
        return
    with open(path, encoding="utf-8") as f:
        for line in f:
            line = line.strip()
            if not line or line.startswith("#") or "=" not in line:
                continue
            k, v = line.split("=", 1)
            os.environ.setdefault(k.strip(), v.strip())


# 指向你自己的 .env(里面要有 DASHSCOPE_API_KEY 和 DASHSCOPE_BASE_URL)
_env_path = os.path.join(os.path.dirname(os.path.abspath(__file__)),
                         "..", "lc-course", "notebook", ".env")
_load_env(_env_path)

client = OpenAI(
    api_key=os.getenv("DASHSCOPE_API_KEY"),
    base_url=os.getenv("DASHSCOPE_BASE_URL",
                       "https://dashscope.aliyuncs.com/compatible-mode/v1"),
)
MODEL = "qwen-plus"


# ---------- 2. 定义工具:就是普通的 Python 函数 ----------
def add(a: float, b: float) -> float:
    """两数相加"""
    return a + b


def multiply(a: float, b: float) -> float:
    """两数相乘"""
    return a * b


def get_weather(city: str) -> str:
    """查询某个城市今天的天气(这里用假数据,不联网)"""
    fake = {"北京": "晴, 25°C", "上海": "多云, 28°C", "广州": "小雨, 30°C"}
    return fake.get(city, f"{city}: 没查到,默认晴天 22°C")


def double(x: float) -> float:
    """把一个数翻倍"""
    return x * 2


def get_current_time(fmt: str = "%H:%M:%S") -> str:
    """获取当前时间,fmt 是时间格式,比如 %H:%M:%S 或 %Y-%m-%d"""
    return datetime.now().strftime(fmt)


def divide(a: float, b: float) -> float:
    """a 除以 b"""
    return a / b


def read_file(path: str) -> str:
    """读取一个文本文件的内容,path 是文件路径"""
    with open(path, encoding="utf-8") as f:
        return f.read()


def write_file(path: str, content: str) -> str:
    """把内容写入文件,path 是文件路径,content 是要写入的内容"""
    with open(path, "w", encoding="utf-8") as f:
        f.write(content)
    return f"已写入 {len(content)} 个字符到 {path}"


def list_files(directory: str = ".") -> str:
    """列出指定目录下的文件和子文件夹,每行一个"""
    try:
        entries = sorted(os.listdir(directory))
    except FileNotFoundError:
        return f"目录不存在: {directory}"
    return "\n".join(entries) if entries else "(空目录)"


class Tool:
    """一个工具 = 名字 + 函数 + 说明书 + 参数,全部写在一处"""

    def __init__(self, name, func, description, properties, required):
        self.name = name
        self.func = func
        self.description = description
        self.properties = properties
        self.required = required

    def to_openai(self):
        """转成 OpenAI 要的 JSON 格式"""
        return {
            "type": "function",
            "function": {
                "name": self.name,
                "description": self.description,
                "parameters": {
                    "type": "object",
                    "properties": self.properties,
                    "required": self.required,
                },
            },
        }

TOOLS = [
      Tool("add", add,
           "两数相加,返回 a+b",
           {"a": {"type": "number"}, "b": {"type": "number"}},
           ["a", "b"]),
      Tool("multiply", multiply,
           "两数相乘,返回 a*b",
           {"a": {"type": "number"}, "b": {"type": "number"}},
           ["a", "b"]),
      Tool("get_weather", get_weather,
           "查询某个城市今天的天气",
           {"city": {"type": "string"}},
           ["city"]),
      Tool("double", double,
           "把一个数翻倍,返回 x*2",
           {"x": {"type": "number"}},
           ["x"]),
      Tool("get_current_time", get_current_time,
           "获取当前日期和时间",
           {"fmt": {"type": "string", "description": "时间格式,如 %H:%M:%S"}}, []),
      Tool("divide", divide,
           "a 除以 b",
           {"a": {"type": "number"}, "b": {"type": "number"}},
           ["a", "b"]),
      Tool("read_file", read_file,
           "读取一个文本文件的内容",
           {"path": {"type": "string", "description": "文件路径"}},
           ["path"]),
      Tool("write_file", write_file,
           "把内容写入文本文件,会覆盖已有内容",
           {"path": {"type": "string", "description": "文件路径"},
            "content": {"type": "string", "description": "要写入的内容"}},
           ["path", "content"]),
      Tool("list_files", list_files,
           "列出指定目录下的文件名和子文件夹,每行一个。只看有哪些文件时用它,看文件内容用 read_file",
           {"directory": {"type": "string",
                          "description": "目录路径(文件夹),例如 '.' 表示当前目录,默认 '.'"}},
           []),
  ]


TOOL_FUNCS = {t.name: t.func for t in TOOLS}
OPENAI_TOOLS = [t.to_openai() for t in TOOLS]


messages = [
      {"role": "system", "content":
          "你是一个能读写文件、列目录、查天气、算数的助手。"
          "收到任务后自己判断需要调用哪些工具,一步步完成,最后给出清晰的结果。"},
  ]

# ---------- 3. 核心:agent 循环 ----------
def run_agent(user_input: str, max_turns: int = 8):
    # 只把新问题追加进去,不清空历史
    messages.append({"role": "user", "content": user_input})


    for turn in range(1, max_turns + 1):
        print(f"\n===== 第 {turn} 轮 =====")
        # 把当前对话 + 工具清单一起发给模型
        resp = client.chat.completions.create(
            model=MODEL, messages=messages, tools=OPENAI_TOOLS)
        msg = resp.choices[0].message

        if msg.tool_calls:
            # 模型说:"我想调用工具" -> 我们去真正执行它
            messages.append(msg)  # 先记下模型这轮说的话(含工具调用请求)
            for tc in msg.tool_calls:
                name = tc.function.name
                args = json.loads(tc.function.arguments)
                print(f"  [工具] 模型想调用工具: {name}({args})")

                try:
                    result = TOOL_FUNCS[name](**args)  # <-- 真正跑 Python 函数
                except Exception as e:
                    result = f"工具调用出错: {e}"  # 不崩,把报错信息当结果喂回给模型
                print(f"      -> 执行结果: {result!r}")

                # 把执行结果作为一条 tool 消息塞回对话,喂给模型
                messages.append({
                    "role": "tool",
                    "tool_call_id": tc.id,
                    "content": str(result),
                })
            continue  # 结果已喂回,再走一轮,让模型决定下一步
        else:
            # 模型不给工具调用了 -> 这就是最终答案
            messages.append(msg)  # 最终回答也记进历史,下一轮才接得上
            print(f"  [回答] 最终回答: {msg.content}")
            return msg.content

    print("  [警告] 达到最大轮数仍未结束")
    return None


if __name__ == "__main__":
    # 一个问题里同时逼模型做两件事:算数 + 查天气,你会看到循环转好几轮
    run_agent("看看当前目录下有哪些文件")
