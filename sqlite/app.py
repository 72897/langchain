import os
import sqlite3
from pathlib import Path

import streamlit as st
from dotenv import load_dotenv
from langchain.agents import create_agent
from langchain_community.agent_toolkits import SQLDatabaseToolkit
from langchain_community.utilities import SQLDatabase
from langchain_groq import ChatGroq
from sqlalchemy import URL, create_engine

load_dotenv()

st.set_page_config(page_title="Langchain- Chat with SQL DB", page_icon="🐦‍⬛")
st.title("🐦‍⬛ Langchian-Chat with Sql DB")


LOCALDB = "USE_LOCALDB"
MYSQL ="USE_MYSQL"

radio_opt  =["Use SQLLite3 Database - Student.db", "Connect your SQL Database"]
selected_opt = st.sidebar.radio("Choose the DB which you want to select", options=radio_opt)

if selected_opt == "Connect your SQL Database":
    db_uri = MYSQL
    mysql_host = st.sidebar.text_input("Provide MYSQL Host")
    mysql_user = st.sidebar.text_input("MYSQL User")
    mysql_password = st.sidebar.text_input("MYSQL Password", type="password")
    mysql_db = st.sidebar.text_input("MYSQL Database")
else:
    db_uri = LOCALDB

api_key = os.getenv("GROQ_API_KEY")

if not db_uri:
    st.info("Please enter the database URI and information")

if not api_key:
    st.info("Please set GROQ_API_KEY in your .env file")
    st.stop()

@st.cache_resource(ttl="2h")
def configure_db(db_uri, mysql_host=None, mysql_user=None, mysql_password=None, mysql_db=None):
    if db_uri == LOCALDB:
        dbfilepath = (Path(__file__).parent / "student.db").absolute()
        creator = lambda: sqlite3.connect(f"file:{dbfilepath}?mode=ro", uri=True)
        return SQLDatabase(create_engine("sqlite:///", creator=creator))
    elif db_uri == MYSQL:
        if not (mysql_host and mysql_user and mysql_password and mysql_db):
            st.error("Please provide all SQL connection details")
            st.stop()
        return SQLDatabase(create_engine(URL.create(
            "mysql+mysqlconnector", username=mysql_user, password=mysql_password, host=mysql_host, database=mysql_db
        )))


if db_uri == MYSQL:
    db = configure_db(db_uri, mysql_host, mysql_user, mysql_password, mysql_db)
else:
    db = configure_db(db_uri)

llm = ChatGroq(groq_api_key=api_key, model_name="openai/gpt-oss-20b", streaming=True)
toolkit = SQLDatabaseToolkit(db=db, llm=llm)

agent = create_agent(
    llm,
    toolkit.get_tools(),
    system_prompt=(
        f"You answer questions about a {db.dialect} database. Look at the tables first, then run a query. "
        "Only read data: never use INSERT, UPDATE, DELETE, DROP or any other statement that changes it."
    ),
)

if "messages" not in st.session_state or st.sidebar.button("Clear message history"):
    st.session_state["messages"] = [{"role": "assistant", "content": "How can I help you?"}]

for msg in st.session_state["messages"]:
    st.chat_message(msg["role"]).write(msg["content"])

user_query = st.chat_input(placeholder="Ask anything from the database")

if user_query:
    st.session_state["messages"].append({"role": "user", "content": user_query})
    st.chat_message("user").write(user_query)
    with st.chat_message("assistant"):
        try:
            with st.spinner("Looking in the database..."):
                result = agent.invoke({"messages": st.session_state["messages"]})
        except Exception as e:
            st.error(f"Could not answer that: {e}")
            st.stop()
        for message in result["messages"]:
            for call in getattr(message, "tool_calls", None) or []:
                if call["name"] == "sql_db_query":
                    st.code(call["args"].get("query", ""), language="sql")
        response = result["messages"][-1].text
        st.session_state["messages"].append({"role": "assistant", "content": response})
        st.write(response)
