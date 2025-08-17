import os

import streamlit as st
from dotenv import load_dotenv
from langchain.agents import Tool, initialize_agent
from langchain.agents.agent_types import AgentType
from langchain.callbacks import StreamlitCallbackHandler
from langchain.chains import LLMChain, LLMMathChain
from langchain.prompts import PromptTemplate
from langchain_community.utilities import WikipediaAPIWrapper
from langchain_groq import ChatGroq

load_dotenv()


st.set_page_config(page_title="Maths Problem Solver")
st.title("Text to maths probrlm solver using Google Gemma 2")

groq_api_key = os.getenv("GROQ_API_KEY")


llm = ChatGroq(model_name = "Gemma2-9b-It", groq_api_key = groq_api_key)


#initialize the maths tool

wikipedia_wrapper =WikipediaAPIWrapper()
wikipedia_tool = Tool(
  name="Wikipedia",
  func=wikipedia_wrapper.run,
  description="A tool for searching the internet to find various information"
)


#initialize the maths tool
maths_chain =LLMMathChain.from_llm(llm = llm)
calculator = Tool(
  name="Calculator",
  func=maths_chain.run,
  description="A tool used for calculator"
)


prompt ="""
You are a agent tasked for user mathematical questions. Logically arrive at the solution and provide detailed explaination and display it point wise for the quesiton below
Question:{question}
Answer:
"""

prompt_templates = PromptTemplate(
  input_variables=["question"],
  template=prompt
)


#combine all the tools
chain = LLMChain(llm=llm, prompt = prompt_templates)


reasoning_tool = Tool(
  name="Reasoning",
  func=chain.run,
  description="A tool for ansering logic based and reasoning"
)

assistant_agent =initialize_agent(
    tools=[wikipedia_tool,calculator,reasoning_tool],
    llm=llm,
    agent=AgentType.ZERO_SHOT_REACT_DESCRIPTION,
    verbose =False,
    handle_parsing_error = True,
)


if "messages" not in st.session_state:
  st.session_state["messages"] =[
    {"role":"assistant", "content":"Hello, I am a Maths chatbot who can answer all your questions"}
  ]


for msg in st.session_state.messages:
  st.chat_message(msg["role"]).write(msg["content"])


def generate_response(question):
  response = assistant_agent.invoke({"input":{question}})
  return response

question = st.text_area("Enter the question: ", "I  have 5 banana and 7 grapes, How many fruits do I have?")

if st.button("Find the answer"):
        if question:
            with st.spinner("Generating response.........."):
              st.session_state.messages.append({"role":"user", "content":question})
              st.chat_message("user").write(question)

              st_cb=StreamlitCallbackHandler(st.container(),expand_new_thoughts=False)
              response = assistant_agent.run(st.session_state.messages, callbacks=[st_cb])

              st.session_state.messages.append({"role":"assistant","content":response})
              st.write("####Response.....")
              st.success(response)

        else:
           st.warning("Please enter the question")
