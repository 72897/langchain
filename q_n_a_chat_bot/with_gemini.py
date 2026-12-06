import os

import google.generativeai as genai
import streamlit as st
from dotenv import load_dotenv

load_dotenv()

genai_api_key = os.getenv("GEMINI_API_KEY")

st.title("QA Chatbot with Google Gemini")



st.sidebar.title("Settings")
temperature = st.sidebar.slider("Temperature", min_value=0.0, max_value=1.0, value=0.7)
model_choice = st.sidebar.selectbox("Select the model", ["gemini-2.5-flash"])
max_token = st.sidebar.slider("Max Tokens", min_value=10, max_value=1024, value=300)

user_input = st.text_input("Ask your question:")

def generate_response(question, genai_api_key, temperature, model_choice, max_token):
    genai.configure(api_key=genai_api_key)

    model = genai.GenerativeModel(model_choice)

    try:
        response = model.generate_content(
            question,
            generation_config={
                "temperature": temperature,
                "top_p": 1.0,
                "top_k": 1,
                "max_output_tokens": max_token
            }
        )
        return response.text
    except Exception as e:
        return e


if user_input:
    if genai_api_key:
        reply = generate_response(user_input, genai_api_key, temperature, model_choice, max_token)
        st.write(reply)
    else:
        st.warning("Please set GEMINI_API_KEY")

else:
    st.info("Ask a question to get start")
