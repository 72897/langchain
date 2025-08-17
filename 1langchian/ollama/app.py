import os

from dotenv import load_dotenv

load_dotenv()

import streamlit as st
from langchain_community.llms import Ollama
from langchain_core.output_parsers import StrOutputParser
from langchain_core.prompts import ChatPromptTemplate

os.environ["LANGCHIAN_API_KEY"] = os.getenv("LANGCHAIN_API_KEY")
os.environ["LANGCHIAN_TRACING_V2"] = "true"
os.environ["LANGCHIAN_PROJECT"] = os.getenv("LANGCHAIN_PROJECT")


###promt template
promt =  ChatPromptTemplate.from_messages(
  [
    ("system","You are a helpful assistant.Please respond with your task."),
    ("user","{question}")
  ]
)

##streamli framerwork

st.title("Ollama LLM Chatbot")
st.write("This is a simple chatbot using Ollama LLM.")
input_text = st.text_input("Enter your question:")


##call the llm

llm = Ollama(model="gemma:2b")
output_parser = StrOutputParser()
chain = promt | llm | output_parser

if input_text:
    st.write(chain.invoke({"question": input_text}))
