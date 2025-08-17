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

groq_api_key = os.getenv("GROQ_API_KEY")

api_wrapper_wiki = WikipediaAPIWrapper(top_k_results=1, doc_content_chars_max=250)
wiki = WikipediaQueryRun(api_wrapper=api_wrapper_wiki)

api_wrapper_arxiv = ArxivAPIWrapper(top_k_results=1, doc_content_chars_max=250)
arxiv = ArxivQueryRun(api_wrapper=api_wrapper_arxiv)


search = DuckDuckGoSearchRun(name="Search")

st.title("langchian-chat with search ")

st.sidebar.title("Settings")
api_key = st.sidebar.text_input("enter the key", type= "password")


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
  st.session_state.messages.append({"role":"user", "content":prompt})
  st.chat_message("user").write(prompt)

  llm = ChatGroq(groq_api_key = groq_api_key, model_name = "Llama3-8b-8192", streaming=True)
  tools = [search,arxiv,wiki]

  search_agent = initialize_agent(tools, llm, agent = AgentType.ZERO_SHOT_REACT_DESCRIPTION, handling_parsing_error = True)

  with st.chat_message("assistant"):
    st_cb = StreamlitCallbackHandler(st.container(), expand_new_thoughts=False )
    response = search_agent.run(st.session_state.messages, callbacks=[st_cb])
    st.session_state.messages.append({"role":"assistant", "content":response})
    st.write(response)




