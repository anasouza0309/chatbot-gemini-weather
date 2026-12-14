import os

import streamlit as st
from google import genai
from google.genai import types

from services.weather_service import get_weather


def get_gemini_api_key() -> str:
    try:
        return st.secrets["GOOGLE_API_KEY"]
    except (KeyError, FileNotFoundError):
        return os.getenv("GOOGLE_API_KEY", "")


def create_chat(api_key: str):
    client = genai.Client(api_key=api_key)
    chat = client.chats.create(
        model="gemini-3.5-flash-lite",
        config=types.GenerateContentConfig(
            system_instruction="You are a helpful assistant. When requested, provide the current weather for a city using the get_weather tool.",
            tools=[get_weather],
            temperature=0.7,
        ),
    )
    return client, chat


st.set_page_config(page_title="Weather App", page_icon="🌤️")
st.title("Chatbot with Weather Forecast")

if "mensagens" not in st.session_state:
    st.session_state.mensagens = []

for msg in st.session_state.mensagens:
    with st.chat_message(msg["role"]):
        st.markdown(msg["content"])

api_key = get_gemini_api_key()

if not api_key:
    st.warning(
        "Configure GOOGLE_API_KEY in `.streamlit/secrets.toml` or as an environment variable."
    )

if ("chat" not in st.session_state or "gemini_client" not in st.session_state) and api_key:
    try:
        st.session_state.gemini_client, st.session_state.chat = create_chat(api_key)
    except Exception as exc:
        st.error(f"Could not start the chatbot: {exc}")

if prompt := st.chat_input("Type a message or ask for the weather..."):
    if not api_key:
        st.chat_message("assistant").error("Configure the API key before sending messages.")
    elif "chat" not in st.session_state:
        st.chat_message("assistant").error("The chatbot is unavailable right now.")
    else:
        st.session_state.mensagens.append({"role": "user", "content": prompt})
        with st.chat_message("user"):
            st.markdown(prompt)

        with st.chat_message("assistant"):
            with st.spinner("Thinking..."):
                try:
                    response = st.session_state.chat.send_message(prompt)
                    content = response.text or "I could not generate a response."
                except Exception:
                    try:
                        st.session_state.gemini_client, st.session_state.chat = create_chat(api_key)
                        response = st.session_state.chat.send_message(prompt)
                        content = response.text or "I could not generate a response."
                    except Exception as exc:
                        content = None
                        st.error(f"Communication error: {exc}")

                if content:
                    st.markdown(content)
                    st.session_state.mensagens.append(
                        {"role": "assistant", "content": content}
                    )


