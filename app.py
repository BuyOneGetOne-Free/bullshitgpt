# app.py — 最小化 ChatGPT 風（模型切換 + 單純聊天，預設爆長）
import streamlit as st
from core.chat import generate_reply
from core.models import LANGUAGE_MODELS

st.set_page_config(page_title="ShitGPT-plus", page_icon="💬", layout="wide")

left, right = st.columns([1, 2])
with left:
    st.markdown("#  Welcum to ShitGPT")
with right:
    model = st.selectbox(
        "選擇模型（使用openai官方模型）",
        list(LANGUAGE_MODELS.keys()),
        index=0
    )

st.divider()

if "chat" not in st.session_state:
    st.session_state.chat = []

# 歷史
for m in st.session_state.chat:
    with st.chat_message(m["role"]):
        st.markdown(m["content"])

# 輸入
user_text = st.chat_input("想說什麼？（Enter 發送）")
if user_text:
    st.session_state.chat.append({"role": "user", "content": user_text})
    with st.chat_message("user"):
        st.markdown(user_text)

    # 預設爆長
    bot_text = generate_reply(user_text=user_text, lm_name=model)
    st.session_state.chat.append({"role": "assistant", "content": bot_text})
    with st.chat_message("assistant"):
        st.markdown(bot_text)

# 小工具
c1, c2 = st.columns(2)
with c1:
    if st.button("🧹 清空對話"):
        st.session_state.chat = []
        st.rerun()
with c2:
    if st.session_state.chat:
        txt = "\n\n".join(
            (("你" if m["role"] == "user" else "機器") + "：\n" + m["content"])
            for m in st.session_state.chat
        )
        st.download_button("⬇️ 下載對話 TXT", txt.encode("utf-8"), "chat_log.txt")
