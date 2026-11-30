# -*- coding: utf-8 -*-
"""记忆管理:向量检索(embedding)+ 上下文压缩。"""
import math
from config import client, MODEL


def _msg_content(m):
    """从 dict 或 pydantic 消息对象里取出文本内容。"""
    if isinstance(m, dict):
        return str(m.get("content") or "")
    return str(getattr(m, "content", None) or "")


def embed(text: str):
    """把文字变成向量(一串数字)。"""
    resp = client.embeddings.create(model="text-embedding-v3", input=text)
    return resp.data[0].embedding


def cosine_similarity(a, b):
    """两个向量夹角的余弦,越接近 1 越相似。"""
    dot = sum(x * y for x, y in zip(a, b))
    norm_a = math.sqrt(sum(x * x for x in a))
    norm_b = math.sqrt(sum(x * x for x in b))
    return dot / (norm_a * norm_b)


def compress_messages(messages, max_chars=1500):
    """历史太长时,把整个历史压成一段摘要;否则原样返回。"""
    total = sum(len(_msg_content(m)) for m in messages)
    if total < max_chars:
        return messages  # 还短,不压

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
    print(f"  [压缩] 历史 {total} 字符 → 摘要 {len(summary)} 字符")
    return [system, {"role": "system", "content": f"[之前的对话摘要] {summary}"}]
