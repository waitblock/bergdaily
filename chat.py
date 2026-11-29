import os

import streamlit as st
from dotenv import load_dotenv
from groq import APIError, Groq

load_dotenv()

watch_chat_height = st.components.v2.component(
    "bergdaily_chat_height",
    js="""
    export default function ({ data, parentElement, setStateValue }) {
        const viewport = window.visualViewport;
        let currentHeight = data;
        let resizeTimer;

        function updateHeight() {
            const bottom = viewport ? viewport.offsetTop + viewport.height : window.innerHeight;
            const top = parentElement.host.getBoundingClientRect().bottom;
            const promptSpace = 96;
            const available = Math.floor((bottom - top - promptSpace) / 8) * 8 - 40;
            const height = Math.max(120, available);
            if (height !== currentHeight) {
                currentHeight = height;
                setStateValue("height", height);
            }
        }

        function onResize() {
            window.clearTimeout(resizeTimer);
            resizeTimer = window.setTimeout(updateHeight, 150);
        }

        updateHeight();
        window.addEventListener("resize", onResize);
        viewport?.addEventListener("resize", onResize);
        return () => {
            window.clearTimeout(resizeTimer);
            window.removeEventListener("resize", onResize);
            viewport?.removeEventListener("resize", onResize);
        };
    }
    """,
)


def render_chat():
    api_key = os.getenv("GROQ_API_KEY")
    if not api_key:
        st.info("Set GROQ_API_KEY to enable chat.")
        return

    if "messages" not in st.session_state:
        st.session_state.messages = []
    messages = st.session_state.messages

    chat = st.container()
    with chat:
        size = watch_chat_height(
            key="chat_size",
            data=st.session_state.get("chat_size", {}).get("height", 320),
            default={"height": 320},
            on_height_change=lambda: None,
            height=0,
        )
    history = chat.container(height=size.height, border=False, autoscroll=True, key="chat_history")
    for message in messages:
        with history.chat_message(message["role"]):
            st.write(message["content"])

    prompt = chat.chat_input("Ask a question")
    if prompt:
        messages.append({"role": "user", "content": prompt})
        with history.chat_message("user"):
            st.write(prompt)

        with history.chat_message("assistant"):
            with st.spinner("Thinking..."):
                try:
                    completion = Groq(api_key=api_key).chat.completions.create(
                        model="openai/gpt-oss-20b",
                        messages=[
                            {"role": "system", "content": "You are a helpful assistant."},
                            *messages,
                        ],
                    )
                    answer = completion.choices[0].message.content or "No response returned."
                except APIError as exc:
                    st.error(f"Groq request failed: {exc}")
                else:
                    messages.append({"role": "assistant", "content": answer})
                    st.write(answer)
