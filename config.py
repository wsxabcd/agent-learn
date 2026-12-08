# -*- coding: utf-8 -*-
"""全局配置:密钥加载、LLM 客户端、常量。"""
import os
from openai import OpenAI
from openai import AsyncOpenAI

def _load_env(path):
    """极简 .env 解析:把 KEY=VALUE 读进 os.environ(不覆盖已存在的)。"""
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
TAVILY_API_KEY = os.getenv("TAVILY_API_KEY")  # Tavily 联网搜索 key

async_client = AsyncOpenAI(
    api_key=os.getenv("DASHSCOPE_API_KEY"),
    base_url=os.getenv("DASHSCOPE_BASE_URL", "https://dashscope.aliyuncs.com/compatible-mode/v1"),
)
# 常量
MAX_HISTORY_CHARS = 1500    # 历史字符数超过这个就触发压缩
MEMORY_FILE = "memory.txt"  # 长期记忆文件:跨运行都记得

SYSTEM_PROMPT = ("你是一个能读写文件、列目录、查天气、算数的助手。"
                 "收到任务后自己判断需要调用哪些工具,一步步完成,最后给出清晰的结果。")
