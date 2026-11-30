# agent-learn

一个从零手写的 **Agent Harness 教学项目**：用最少的代码,把「LLM + 工具 + 记忆 + 编排 + 评测」这套 agent 系统的每个零件亲手实现一遍。

不使用 LangChain / LangGraph 等框架,直接用 OpenAI 兼容 SDK 手写核心循环,目的是**知其所以然**。

## 项目结构

```
├── config.py   # 全局配置:密钥加载、LLM 客户端、常量
├── memory.py   # 记忆管理:向量检索(embedding)+ 上下文压缩
├── tools.py    # 工具:Tool 类 + 工具函数 + TOOLS 列表
├── agent.py    # Agent 类:核心循环(ReAct)+ 记忆 + 压缩
├── eval.py     # 评测:eval harness(测试集 + LLM 判分)
├── skills.py   # 技能与规划:SKILLS + Planning
├── main.py     # 入口:多 agent 调度演示
├── mcp_server.py / mcp_client.py  # MCP 演示(跨进程工具调用)
```

## 已实现的能力

| 概念 | 实现 |
|------|------|
| Agent Loop | `agent.py` 的 `Agent.run()`(ReAct 循环) |
| Tool use | `tools.py`:11 个工具 + JSON Schema(含真实联网搜索 Tavily) |
| Memory | 短期(messages)/ 压缩(`compress_messages`)/ 长期(`memory.txt`)+ 向量 RAG(`embed` + `cosine_similarity`) |
| 容错 | 工具调用 try/except,报错喂回模型自纠 |
| Planning | `skills.py` 的 `make_plan`(先规划再执行) |
| Skills | `skills.py` 的 `SKILLS`(固定流程套餐) |
| Multi-agent | `main.py` 的 `dispatch`(调度员 + 数学/文件专员) |
| 评测 | `eval.py` 的 `run_eval`(测试集 + LLM-as-judge) |
| MCP | `mcp_server.py` / `mcp_client.py`(跨进程工具调用) |

## 快速开始

```bash
pip install -r requirements.txt
# 配置好 .env 里的 DASHSCOPE_API_KEY(DashScope 通义千问)
python main.py
```

## 设计取舍

- **工具单一来源**:每个工具在 `tools.py` 里只定义一次(`Tool` 类),`tool_funcs`/`openai_tools` 自动派生,避免"名字、函数、schema"三处不同步。
- **Agent 是对象**:每个 agent 有自己的 `system_prompt`、`tools`、`messages`,互不干扰,这是多 agent 的基础。
- **评测用 LLM 判分**:简单题用关键词、开放题用另一个 LLM 判分(LLM-as-judge)。
