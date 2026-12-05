import streamlit as st
from google import genai
from google.genai import types
from groq import Groq
from openai import OpenAI

from core.config import config


def run_llm(provider, model_name, messages, reasoning_effort="minimal", max_tokens=1000):
    """Send the chat history straight to the chosen provider and return the reply text."""
    if provider == "Google":
        client = genai.Client(api_key=config.GOOGLE_API_KEY)

        # Gemini takes the system prompt separately and calls the assistant role "model".
        system_prompt = "\n".join(m["content"] for m in messages if m["role"] == "system")
        contents = [
            types.Content(
                role="model" if m["role"] == "assistant" else "user",
                parts=[types.Part(text=m["content"])],
            )
            for m in messages
            if m["role"] != "system"
        ]
        return client.models.generate_content(
            model=model_name,
            contents=contents,
            config=types.GenerateContentConfig(
                system_instruction=system_prompt or None,
                max_output_tokens=max_tokens,
            ),
        ).text

    elif provider == "Groq":
        client = Groq(api_key=config.GROQ_API_KEY)
        # Groq does not accept reasoning_effort="minimal", so it is not sent here.
        return client.chat.completions.create(
            model=model_name,
            messages=messages,
            max_completion_tokens=max_tokens,
        ).choices[0].message.content

    else:
        client = OpenAI(api_key=config.OPENAI_API_KEY)
        return client.chat.completions.create(
            model=model_name,
            messages=messages,
            max_completion_tokens=max_tokens,
            reasoning_effort=reasoning_effort,
        ).choices[0].message.content


## Lets create a sidebar with a dropdown for the model list and providers
with st.sidebar:
    st.title("Settings")

    #Dropdown for model
    provider = st.selectbox("Provider", ["OpenAI", "Groq", "Google"])
    if provider == "OpenAI":
        model_name = st.selectbox("Model", ["gpt-5-nano", "gpt-5-mini"])
    elif provider == "Groq":
        model_name = st.selectbox("Model", ["openai/gpt-oss-20b", "openai/gpt-oss-120b", "qwen/qwen3.8-27b"])
    else:
        model_name = st.selectbox("Model", ["gemini-3.5-flash", "gemini-3.5-flash-lite"])

    # Save provider and model to session state
    st.session_state.provider = provider
    st.session_state.model_name = model_name


if "messages" not in st.session_state:
    st.session_state.messages = [{"role": "assistant", "content": "Hello! How can I assist you today?"}]


for message in st.session_state.messages:
    with st.chat_message(message["role"]):
        st.markdown(message["content"])


if prompt := st.chat_input("Hello! How can I assist you today?"):
    st.session_state.messages.append({"role": "user", "content": prompt})
    with st.chat_message("user"):
        st.markdown(prompt)

    with st.chat_message("assistant"):
        try:
            with st.spinner("Thinking..."):
                answer = run_llm(
                    st.session_state.provider,
                    st.session_state.model_name,
                    st.session_state.messages,
                )
            st.markdown(answer)
            st.session_state.messages.append({"role": "assistant", "content": answer})
        except Exception as e:
            # Show the error but keep it out of the chat history.
            st.error(f"{st.session_state.provider} error: {e}")
