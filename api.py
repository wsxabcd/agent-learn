from fastapi import FastAPI
from pydantic import BaseModel
from config import SYSTEM_PROMPT
from tools import TOOLS
from agent import Agent

app = FastAPI(title="我的 Personal Agent API")

# 一个全局 agent(注意:这样所有请求共享同一份记忆)
agent = Agent("个人助手", SYSTEM_PROMPT, TOOLS)

sessions = {}


def get_agent(session_id: str) -> Agent:
    """按 session_id 取 agent,没有就新建一个"""
    if session_id not in sessions:
        sessions[session_id] = Agent("个人助手", SYSTEM_PROMPT, TOOLS)
    return sessions[session_id]


class ChatRequest(BaseModel):
    session_id: str  # 谁在问(区分不同用户/会话)
    message: str


class ChatResponse(BaseModel):
    reply: str


@app.post("/chat")
async def chat(req: ChatRequest):
    agent = get_agent(req.session_id)
    reply = await agent.run(req.message)
    return ChatResponse(reply=reply)


@app.get("/health")
async def health():
    return {"status": "ok", "活跃会话数": len(sessions)}