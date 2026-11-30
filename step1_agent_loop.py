# -*- coding: utf-8 -*-

import json
import math
import os
from datetime import datetime
from fastmcp import FastMCP
from openai import OpenAI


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


mcp = FastMCP("我的工具")


@mcp.tool()
def add(a: int, b: int) -> int:
    """两数相加"""
    return a + b


mcp.run()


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


def embed(text: str):
    """把文字变成向量(一串数字)"""
    resp = client.embeddings.create(model="text-embedding-v3", input=text)
    return resp.data[0].embedding


def cosine_similarity(a, b):
    """两个向量夹角的余弦,越接近 1 越相似"""
    dot = sum(x * y for x, y in zip(a, b))
    norm_a = math.sqrt(sum(x * x for x in a))
    norm_b = math.sqrt(sum(x * x for x in b))
    return dot / (norm_a * norm_b)


def recall(query: str) -> str:
    """从长期记忆里检索和 query 语义最相关的记忆(向量版)"""
    if not os.path.exists(MEMORY_FILE):
        return "(还没有长期记忆)"
    with open(MEMORY_FILE, encoding="utf-8") as f:
        facts = [line.strip() for line in f if line.strip()]

    q_vec = embed(query)  # 问题的向量
    scored = []
    for fact in facts:
        score = cosine_similarity(q_vec, embed(fact))
        scored.append((score, fact))
    scored.sort(reverse=True)  # 按相似度从高到低排

    print("  [检索] 相关度排名:")  # 给人看的排名
    for score, fact in scored:
        print(f"    {score:.3f}  {fact}")

    return scored[0][1]  # 只把最相关的那条给模型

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
      Tool("remember", remember,
           "把一条重要事实写入长期记忆,程序下次运行也记得。当用户说'记住…'时调用",
           {"fact": {"type": "string", "description": "要长期记住的事实"}},
           ["fact"]),
      Tool("recall", recall,
             "从长期记忆里检索相关信息。当用户问到需要回忆的事实(名字、偏好、之前说过的话)时,先调用它",
             {"query": {"type": "string", "description": "要回忆的话题或问题"}},
             ["query"]),
  ]


TOOL_FUNCS = {t.name: t.func for t in TOOLS}
OPENAI_TOOLS = [t.to_openai() for t in TOOLS]


class Agent:
    """一个 agent = 名字 + 人设 + 工具 + 记忆"""

    def __init__(self, name, system_prompt, tools):
        self.name = name
        self.system_prompt = system_prompt
        self.tools = tools
        self.tool_funcs = {t.name: t.func for t in tools}
        self.openai_tools = [t.to_openai() for t in tools]
        self.messages = [{"role": "system", "content": system_prompt}]

    def run(self, user_input, max_turns=6):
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
                    self.messages.append({"role": "tool", "tool_call_id": tc.id, "content": str(result)})
                continue
            else:
                self.messages.append(msg)
                return msg.content
        return "(未完成)"


MATH_TOOLS = [t for t in TOOLS if t.name in ("add", "multiply", "divide", "double")]
FILE_TOOLS = [t for t in TOOLS if t.name in ("read_file", "write_file", "list_files")]

math_agent = Agent("数学专员", "你是数学专员,只负责算数。", MATH_TOOLS)
file_agent = Agent("文件专员", "你是文件专员,只负责读写文件。", FILE_TOOLS)


def dispatch(task: str):
    """调度员:判断任务该派给哪个专员"""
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

SYSTEM_PROMPT = ("你是一个能读写文件、列目录、查天气、算数的助手。"
                   "收到任务后自己判断需要调用哪些工具,一步步完成,最后给出清晰的结果。")

messages = [{"role": "system", "content": SYSTEM_PROMPT}]




TEST_CASES = [
      ("3 加 4 等于多少?",      "7"),
      ("5 乘以 6 等于多少?",    "30"),
      ("北京今天天气怎么样?",   "晴"),
      ("10 除以 2 等于多少?",   "5"),
  ]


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



def reset_memory():
    """清空记忆,回到只有系统提示词的初始状态(评测每题都要用)"""
    global messages
    messages = [{"role": "system", "content": SYSTEM_PROMPT}]




def run_eval():
    """跑一遍评测:每题独立记忆,最后报通过率"""
    total = len(TEST_CASES)
    passed = 0
    for i, (question, expected) in enumerate(TEST_CASES, 1):
        reset_memory()  # 关键:每题都用干净记忆
        print(f"\n========== 评测第 {i} 题: {question} ==========")
        answer = run_agent(question) or ""
        ok = judge(question, answer, expected)
        passed += 1 if ok else 0
        print(f"  >>> 判分: {'通过' if ok else '失败'}")
    print(f"\n========== 评测结果: {passed}/{total} 通过 ==========")


MAX_HISTORY_CHARS = 1500  # 历史字符数超过这个就触发压缩
MEMORY_FILE = "memory.txt"  # 长期记忆文件:跨运行都记得


def _msg_content(m):
    """从 dict 或 pydantic 消息对象里取出文本内容"""
    if isinstance(m, dict):
        return str(m.get("content") or "")
    return str(getattr(m, "content", None) or "")


def dump_messages():
    """透视镜:打印 messages 里每一条的角色和内容开头"""
    print("\n===== messages 里现在有什么 =====")
    for i, m in enumerate(messages):
        role = m["role"] if isinstance(m, dict) else getattr(m, "role", "?")
        preview = _msg_content(m)[:40].replace("\n", " ")
        print(f"  [{i}] {role:10} | {preview}")


def compress_history():
    """历史太长时,把整个历史压成一段摘要,清空重来"""
    global messages  # 因为要"重新赋值"messages,必须声明 global
    total = sum(len(_msg_content(m)) for m in messages)
    if total < MAX_HISTORY_CHARS:
        return  # 还短,不压

    system = messages[0]
    old_text = "\n".join(_msg_content(m) for m in messages[1:])
    r = client.chat.completions.create(
        model=MODEL,
        messages=[
            {"role": "system", "content": "把下面的对话历史压缩成 150 字以内的摘要,只保留关键事实。"},
            {"role": "user", "content": old_text},
        ],
    )
    summary = r.choices[0].message.content
    messages = [system, {"role": "system", "content": f"[之前的对话摘要] {summary}"}]
    print(f"  [压缩] 历史 {total} 字符 → 摘要 {len(summary)} 字符")




# ---------- 3. 核心:agent 循环 ----------
def run_agent(user_input: str, max_turns: int = 8):
    # 只把新问题追加进去,不清空历史
    compress_history()  # 先检查历史是否太长
    messages.append({"role": "user", "content": user_input})


    for turn in range(1, max_turns + 1):
        print(f"\n===== 第 {turn} 轮 =====")
        # 把当前对话 + 工具清单一起发给模型
        resp = client.chat.completions.create(
            model=MODEL, messages=messages, tools=OPENAI_TOOLS)
        msg = resp.choices[0].message
        u = resp.usage
        print(f"  [用量] 发送 {u.prompt_tokens} tokens(上下文)/ 回复 {u.completion_tokens} tokens")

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
            dump_messages()  # 每次回答完,展示一下 messages 现在长啥样
            return msg.content

    print("  [警告] 达到最大轮数仍未结束")
    return None


def judge(question: str, answer: str, expected: str) -> bool:
    """用另一个 LLM 当判分员,判断回答是否正确"""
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


def make_plan(task: str) -> str:
    """第一步:让模型为任务生成一个分步计划"""
    resp = client.chat.completions.create(
        model=MODEL,
        messages=[
            {"role": "system", "content": "你是任务规划者。把任务拆解成分步计划,每步一行,用 1. 2. 3."
                                          "编号, 只输出计划本身, 不要执行。"},
            {"role": "user", "content": task},
    ],
    )
    return resp.choices[0].message.content


def run_planned_agent(task: str, max_turns: int = 12):
    """第二步:先规划,再带着计划执行"""
    plan = make_plan(task)
    print(f"\n===== 【计划】 =====\n{plan}\n===== 【开始执行】 =====")
    reset_memory()
    messages.append({"role": "system", "content": f"你的执行计划如下,请严格按照计划逐步完成:\n{plan}"})
    return run_agent(task)


def run_skill(skill_name: str, task: str = ""):
    """按技能里预写的固定流程执行任务"""
    skill = SKILLS[skill_name]
    reset_memory()
    messages.append({"role": "system", "content":
        f"你正在执行技能「{skill_name}」。严格按照以下步骤操作,不要遗漏:\n{skill['steps']}"})
    return run_agent(task or skill["description"])


if __name__ == "__main__":
    print("答案:", dispatch("帮我算 3 加 4"))
    print("答案:", dispatch("帮我看看当前目录有哪些文件"))