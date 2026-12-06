import os

import streamlit as st
from dotenv import load_dotenv
from langchain.agents import AgentType, initialize_agent
from langchain.callbacks import StreamlitCallbackHandler
from langchain_community.tools import (ArxivQueryRun, DuckDuckGoSearchRun,
                                       WikipediaQueryRun)
from langchain_community.utilities import ArxivAPIWrapper, WikipediaAPIWrapper
from langchain_groq import ChatGroq

load_dotenv()

api_wrapper_wiki = WikipediaAPIWrapper(top_k_results=1, doc_content_chars_max=250)
wiki = WikipediaQueryRun(api_wrapper=api_wrapper_wiki)

api_wrapper_arxiv = ArxivAPIWrapper(top_k_results=1, doc_content_chars_max=250)
arxiv = ArxivQueryRun(api_wrapper=api_wrapper_arxiv)


search = DuckDuckGoSearchRun(name="Search")

st.title("langchian-chat with search ")

st.sidebar.title("Settings")
api_key = st.sidebar.text_input("enter the key", type= "password")
groq_api_key = api_key or os.getenv("GROQ_API_KEY")


if "messages" not in st.session_state:
  st.session_state["messages"] = [
    {
      "role": "assistant",
      "content": "Hello, I am a chatbot, who can search the web, How can I help you today?"
    }
  ]

for msg in st.session_state.messages:
  st.chat_message(msg["role"]).write(msg['content'])

if prompt:=st.chat_input(placeholder="what is Machine Learning"):
  if not groq_api_key:
    st.warning("Please enter your Groq API key in the sidebar")
    st.stop()

  st.session_state.messages.append({"role":"user", "content":prompt})
  st.chat_message("user").write(prompt)

  llm = ChatGroq(groq_api_key = groq_api_key, model_name = "openai/gpt-oss-20b", streaming=True)
  tools = [search,arxiv,wiki]

  search_agent = initialize_agent(tools, llm, agent = AgentType.ZERO_SHOT_REACT_DESCRIPTION, handle_parsing_errors = True)

  with st.chat_message("assistant"):
    st_cb = StreamlitCallbackHandler(st.container(), expand_new_thoughts=False )
    response = search_agent.run(prompt, callbacks=[st_cb])
    st.session_state.messages.append({"role":"assistant", "content":response})
    st.write(response)




