# -*- coding: utf-8 -*-
"""Web 界面:基于 Gradio 的聊天 UI(自定义主题 + 样式)。"""
import gradio as gr
from config import SYSTEM_PROMPT
from tools import TOOLS
from agent import Agent

# 关键:agent 在函数外创建一次,它的记忆(messages)会跨轮保留
agent = Agent("个人助手", SYSTEM_PROMPT, TOOLS)


# 自定义 CSS:居中、限宽、隐藏默认页脚
CSS = """
.gradio-container {
    max-width: 880px !important;
    margin: auto !important;
    font-family: -apple-system, "Segoe UI", "PingFang SC", "Microsoft YaHei", sans-serif;
}
#app-subtitle { text-align: center; color: #9ca3af; }
footer { display: none !important; }
"""

# 自定义主题:浅色 + 靛蓝/紫罗兰渐变
THEME = gr.themes.Soft(
    primary_hue=gr.themes.colors.indigo,
    secondary_hue=gr.themes.colors.violet,
    neutral_hue=gr.themes.colors.slate,
).set(body_background_fill="*neutral_50")


async def respond(message, chat_history):
    """收到消息 → 调 agent → 追加到聊天记录。"""
    chat_history = chat_history or []
    reply = await agent.run(message)
    chat_history.append({"role": "user", "content": message})
    chat_history.append({"role": "assistant", "content": reply})
    return "", chat_history


with gr.Blocks(title="我的 Personal Agent") as demo:
    gr.Markdown(
        "# 🤖 我的 Personal Agent\n"
        "### 一个带记忆、工具、联网搜索的智能助手"
    )
    gr.Markdown(
        "它能记得你、算数、读写文件、联网搜索。直接输入问题,或点下面的示例试试。",
        elem_id="app-subtitle",
    )

    chatbot = gr.Chatbot(height=480, placeholder="对话会显示在这里…")
    msg = gr.Textbox(
        placeholder="输入消息,回车发送…",
        show_label=False,
        container=False,
        autofocus=True,
    )
    msg.submit(respond, [msg, chatbot], [msg, chatbot])

    gr.Examples(
        examples=[
            "帮我算 35 乘以 8 再减去 100",
            "查一下今天北京的天气",
            "记住:我喜欢喝咖啡",
            "列出当前目录有哪些文件",
        ],
        inputs=msg,
        label="试试这样问",
    )


if __name__ == "__main__":
    demo.launch(theme=THEME, css=CSS)
