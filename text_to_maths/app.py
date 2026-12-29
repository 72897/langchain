import os

import streamlit as st
from dotenv import load_dotenv
from calculator import calculator
from langchain.agents import create_agent
from langchain_community.tools import WikipediaQueryRun
from langchain_community.utilities import WikipediaAPIWrapper
from langchain_groq import ChatGroq

load_dotenv()


st.set_page_config(page_title="Maths Problem Solver")
st.title("Text to maths problem solver using Groq")

groq_api_key = os.getenv("GROQ_API_KEY")


if not groq_api_key:
    st.info("Please set GROQ_API_KEY in your .env file")
    st.stop()

llm = ChatGroq(model_name = "openai/gpt-oss-20b", groq_api_key = groq_api_key)


#initialize the maths tool

wikipedia_tool = WikipediaQueryRun(api_wrapper=WikipediaAPIWrapper())


assistant_agent = create_agent(
    llm,
    [wikipedia_tool, calculator],
    system_prompt=(
        "You solve maths problems. Use the calculator for every sum, explain the solution "
        "step by step, and finish with the answer on its own line."
    ),
)


if "messages" not in st.session_state:
  st.session_state["messages"] =[
    {"role":"assistant", "content":"Hello, I am a Maths chatbot who can answer all your questions"}
  ]


for msg in st.session_state.messages:
  st.chat_message(msg["role"]).write(msg["content"])


question = st.text_area("Enter the question: ", "I  have 5 banana and 7 grapes, How many fruits do I have?")

if st.button("Find the answer"):
        if question:
            with st.spinner("Generating response.........."):
              st.session_state.messages.append({"role":"user", "content":question})
              st.chat_message("user").write(question)

              result = assistant_agent.invoke({"messages": st.session_state.messages})
              response = result["messages"][-1].text

              st.session_state.messages.append({"role":"assistant","content":response})
              st.write("#### Response.....")
              st.success(response)

        else:
           st.warning("Please enter the question")
