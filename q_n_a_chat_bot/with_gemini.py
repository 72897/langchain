import os

import streamlit as st
from dotenv import load_dotenv
from google import genai
from google.genai import types

load_dotenv()

genai_api_key = os.getenv("GEMINI_API_KEY")

st.title("QA Chatbot with Google Gemini")



st.sidebar.title("Settings")
temperature = st.sidebar.slider("Temperature", min_value=0.0, max_value=1.0, value=0.7)
model_choice = st.sidebar.selectbox("Select the model", ["gemini-3.5-flash-lite", "gemini-3.6-flash"])
max_token = st.sidebar.slider("Max Tokens", min_value=10, max_value=1024, value=300)

user_input = st.text_input("Ask your question:")

def generate_response(question, genai_api_key, temperature, model_choice, max_token):
    client = genai.Client(api_key=genai_api_key)
    try:
        response = client.models.generate_content(
            model=model_choice,
            contents=question,
            config=types.GenerateContentConfig(temperature=temperature, max_output_tokens=max_token),
        )
        return response.text or "The model gave no answer. Try a higher token limit."
    except Exception as e:
        return f"Could not get an answer: {e}"


if user_input:
    if genai_api_key:
        reply = generate_response(user_input, genai_api_key, temperature, model_choice, max_token)
        st.write(reply)
    else:
        st.warning("Please set GEMINI_API_KEY")

else:
    st.info("Ask a question to get start")
