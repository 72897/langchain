import os

import openai
import streamlit as st
from dotenv import load_dotenv
from langchain_core.output_parsers import StrOutputParser
from langchain_core.prompts import ChatPromptTemplate
from langchain_openai import ChatOpenAI


load_dotenv()

os.environ["LANGCHAIN_API_KEY"] = os.getenv("LANGCHAIN_API_KEY")
os.environ["LANGCHAIN_TRACING_V2"] = "true"
os.environ["LANGCHAIN_PROJECT"] = "Q&A Chatbot With OpenAI"


prompt = ChatPromptTemplate.from_messages([
    ("system", "You are a helpful assistant. Please help the user for his queries."),
    ("user", "Question: {question}")
])

def generate_response(question, api_key, temperature, max_token, llm_model):
    openai.api_key = api_key
    llm = ChatOpenAI(
        model=llm_model,
        temperature=temperature,
        max_tokens=max_token,
        openai_api_key=api_key
    )
    output_parser = StrOutputParser()
    chain = prompt | llm | output_parser
    answer = chain.invoke({"question": question})
    return answer


st.title(" QA Chatbot with OpenAI")

st.sidebar.title("Settings")
api_key = st.sidebar.text_input(" Enter your OpenAI API Key:", type="password")

llm_model = st.sidebar.selectbox(" Select the model", ["gpt-4o", "gpt-4-turbo", "gpt-4"])
temperature = st.sidebar.slider(" Temperature", min_value=0.0, max_value=1.0, value=0.7)
max_token = st.sidebar.slider(" Max Tokens", min_value=10, max_value=300, value=150)

user_input = st.text_input(" Ask your question:")

if user_input:
    if api_key:
        response = generate_response(user_input, api_key, temperature, max_token, llm_model)
        st.markdown(" Response:")
        st.write(response)
    else:
        st.warning("Please enter your OpenAI API Key in the sidebar.")
else:
    st.info(" Ask a question to get started!")
