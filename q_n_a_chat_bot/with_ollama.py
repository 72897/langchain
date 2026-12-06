import os

import streamlit as st
from dotenv import load_dotenv
from langchain_community.llms import Ollama
from langchain_core.output_parsers import StrOutputParser
from langchain_core.prompts import ChatPromptTemplate

load_dotenv()

if os.getenv("LANGCHAIN_API_KEY"):
    os.environ["LANGCHAIN_TRACING_V2"] = "true"
    os.environ["LANGCHAIN_PROJECT"] = "Q&A Chatbot With Ollama"


prompt = ChatPromptTemplate.from_messages([
    ("system", "You are a helpful assistant. Please help the user for his queries."),
    ("user", "Question: {question}")
])

def generate_response(question, engine, temperature, max_token):

    llm = Ollama(model=engine, temperature=temperature, num_predict=max_token)
    output_parser = StrOutputParser()
    chain = prompt | llm | output_parser
    answer = chain.invoke({"question": question})
    return answer


st.title(" QA Chatbot with Ollama")

st.sidebar.title("Settings")


engine = st.sidebar.selectbox(" Select the model", ["gemma:2b"])
temperature = st.sidebar.slider(" Temperature", min_value=0.0, max_value=1.0, value=0.7)
max_token = st.sidebar.slider(" Max Tokens", min_value=10, max_value=300, value=150)

user_input = st.text_input(" Ask your question:")

if user_input:

        response = generate_response(user_input, engine, temperature, max_token)
        st.markdown(" Response:")
        st.write(response)

else:
    st.info(" Ask a question to get started!")
