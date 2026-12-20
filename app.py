import time
import streamlit as st
from google.genai import types
import agent

st.set_page_config(page_title="My AI Agent", page_icon="🤖")
st.title("🤖 My Personal AI Agent")
st.caption("I can open websites and apps, take screenshots, save notes and remember you.")

# Keep the chat alive between clicks
if "chat" not in st.session_state:
    st.session_state.chat = agent.client.chats.create(
        model=agent.MODEL,
        config=types.GenerateContentConfig(
            system_instruction=agent.instruction,
            tools=agent.TOOLS,
        ),
    )
    st.session_state.messages = []

# Show the old messages
for msg in st.session_state.messages:
    with st.chat_message(msg["role"]):
        st.markdown(msg["content"])

# Chat box at the bottom
user_input = st.chat_input("Type a command, for example: Open YouTube")

if user_input:
    st.session_state.messages.append({"role": "user", "content": user_input})
    with st.chat_message("user"):
        st.markdown(user_input)

    with st.chat_message("assistant"):
        with st.spinner("Thinking..."):
            reply = ""
            for attempt in range(1, 4):
                try:
                    response = st.session_state.chat.send_message(user_input)
                    reply = response.text
                    break
                except Exception as e:
                    if "503" in str(e) and attempt < 3:
                        time.sleep(8)
                    else:
                        reply = f"ERROR: {e}"
                        break
        st.markdown(reply)

    st.session_state.messages.append({"role": "assistant", "content": reply})