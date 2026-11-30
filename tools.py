# -*- coding: utf-8 -*-
"""工具定义:Tool 类 + 所有工具函数 + TOOLS 列表。"""
import os
from datetime import datetime
from config import MEMORY_FILE
from memory import embed, cosine_similarity


class Tool:
    """一个工具 = 名字 + 函数 + 说明书 + 参数,全部写在一处。"""
    def __init__(self, name, func, description, properties, required):
        self.name = name
        self.func = func
        self.description = description
        self.properties = properties
        self.required = required

    def to_openai(self):
        """转成 OpenAI 要的 JSON 格式。"""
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


# ---------- 工具函数 ----------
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


def remember(fact: str) -> str:
    """把一条重要事实写入长期记忆文件,程序下次运行也记得"""
    with open(MEMORY_FILE, "a", encoding="utf-8") as f:
        f.write(fact + "\n")
    return f"已记住: {fact}"


def recall(query: str) -> str:
    """从长期记忆里检索和 query 语义最相关的记忆(向量版)"""
    if not os.path.exists(MEMORY_FILE):
        return "(还没有长期记忆)"
    with open(MEMORY_FILE, encoding="utf-8") as f:
        facts = [line.strip() for line in f if line.strip()]

    q_vec = embed(query)
    scored = []
    for fact in facts:
        score = cosine_similarity(q_vec, embed(fact))
        scored.append((score, fact))
    scored.sort(reverse=True)  # 按相似度从高到低排

    print("  [检索] 相关度排名:")
    for score, fact in scored:
        print(f"    {score:.3f}  {fact}")

    return scored[0][1]  # 只把最相关的那条给模型


# ---------- TOOLS 列表(单一来源,自动派生下面两个) ----------
TOOLS = [
    Tool("add", add, "两数相加,返回 a+b",
         {"a": {"type": "number"}, "b": {"type": "number"}}, ["a", "b"]),
    Tool("multiply", multiply, "两数相乘,返回 a*b",
         {"a": {"type": "number"}, "b": {"type": "number"}}, ["a", "b"]),
    Tool("get_weather", get_weather, "查询某个城市今天的天气",
         {"city": {"type": "string"}}, ["city"]),
    Tool("double", double, "把一个数翻倍,返回 x*2",
         {"x": {"type": "number"}}, ["x"]),
    Tool("get_current_time", get_current_time, "获取当前日期和时间",
         {"fmt": {"type": "string", "description": "时间格式,如 %H:%M:%S"}}, []),
    Tool("divide", divide, "a 除以 b",
         {"a": {"type": "number"}, "b": {"type": "number"}}, ["a", "b"]),
    Tool("read_file", read_file, "读取一个文本文件的内容",
         {"path": {"type": "string", "description": "文件路径"}}, ["path"]),
    Tool("write_file", write_file, "把内容写入文本文件,会覆盖已有内容",
         {"path": {"type": "string", "description": "文件路径"},
          "content": {"type": "string", "description": "要写入的内容"}}, ["path", "content"]),
    Tool("list_files", list_files,
         "列出指定目录下的文件名和子文件夹,每行一个。只看有哪些文件时用它,看文件内容用 read_file",
         {"directory": {"type": "string", "description": "目录路径(文件夹),例如 '.' 表示当前目录,默认 '.'"}},
         []),
    Tool("remember", remember,
         "把一条重要事实写入长期记忆,程序下次运行也记得。当用户说'记住…'时调用",
         {"fact": {"type": "string", "description": "要长期记住的事实"}}, ["fact"]),
    Tool("recall", recall,
         "从长期记忆里检索相关信息。当用户问到需要回忆的事实(名字、偏好、之前说过的话)时,先调用它",
         {"query": {"type": "string", "description": "要回忆的话题或问题"}}, ["query"]),
]
