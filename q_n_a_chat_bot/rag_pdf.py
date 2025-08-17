import os

import streamlit as st
from dotenv import load_dotenv
from langchain.chains.combine_documents import create_stuff_documents_chain
from langchain.chains.history_aware_retriever import \
    create_history_aware_retriever
from langchain.chains.retrieval import create_retrieval_chain
from langchain_chroma import Chroma
from langchain_community.chat_message_histories import ChatMessageHistory
from langchain_community.document_loaders import PyPDFLoader
from langchain_core.chat_history import BaseChatMessageHistory
from langchain_core.prompts import ChatPromptTemplate, MessagesPlaceholder
from langchain_core.runnables.history import RunnableWithMessageHistory
from langchain_groq import ChatGroq
from langchain_huggingface import HuggingFaceEmbeddings
from langchain_text_splitters import RecursiveCharacterTextSplitter

load_dotenv()


os.environ["HF_TOKEN"] = os.getenv("HF_TOKEN")
embeddings = HuggingFaceEmbeddings(model_name="all-MiniLM-L6-v2")


st.title("Conversational RAG and PDF uploads with chat history")
st.write("Upload Pdf's and chat with their content")


api_key =st.text_input("Enter your GROQ API key", type="password")

if api_key:
    llm = ChatGroq(groq_api_key = api_key, model="Gemma2-9b-It")

    #chat interface
    session_id =st.text_input("Session ID", value="default_session")

      # chat manage

    if "store" not in st.session_state:
        st.session_state.store = {}

    upload_files =st.file_uploader("Choose A Pdf file",type="pdf",  accept_multiple_files=True)
    #process uploaded pdf

    if upload_files:
        document=[]
        for upload_files in upload_files:
            temppdf = f"./temp.pdf"
            with open("temp.pdf","wb") as file:
                file.write(upload_files.getvalue())
                file_name  = upload_files.name

                loader = PyPDFLoader(temppdf)
                docs = loader.load()
                document.extend(docs)

                #split and create embedings

        text_spiltter =RecursiveCharacterTextSplitter(chunk_size = 5000, chunk_overlap = 500)
        splits =text_spiltter.split_documents(document)
        vector_store = Chroma.from_documents(documents=splits, embedding=embeddings)
        retriever = vector_store.as_retriever()


        contextualize_q_system_promt =(
            "Given a chat history and lastest user questions"
            "which might reference context in the chat hsitory"
            "formulate a standalone question which can be understood"
            "without the chat history do not answer the question"
            "just reformulate it if needed and otherwise run it as is"
        )

        contextualize_q_promt =ChatPromptTemplate.from_messages(
            [
                ("system", contextualize_q_system_promt),
                MessagesPlaceholder("chat_history"),
                ("human", "{input}")
            ]
        )


        history_aware_retriever = create_history_aware_retriever(llm, retriever, contextualize_q_promt)

        #answer question

        system_promt =(
            "You are an assistent for question answering task"
            "Use the following pieces of retrieved context to answer"
            "the question. If you don't know the answer say that you"
            " don't know. Use three sentence maximum and keep the"
            "answer concise"
            "\n\n"
            "{context}"
        )

        qa_promt =ChatPromptTemplate.from_messages(
            [
                ("system", system_promt),
                MessagesPlaceholder("chat_history"),
                ("human","{input}")
            ]
        )

        question_answer_chian =create_stuff_documents_chain(llm, qa_promt)
        rag_chain = create_retrieval_chain(history_aware_retriever,question_answer_chian)

        def get_session_history(session:str)-> BaseChatMessageHistory:
            if session_id not in st.session_state.store:
                st.session_state.store[session_id] =ChatMessageHistory()

            return st.session_state.store[session_id]


        conversational_rag_chain = RunnableWithMessageHistory(
            rag_chain,get_session_history,
            input_messages_key="input",
            history_messages_key="chat_history",
            output_messages_key="answer",
        )


        user_input  =st.text_input("enter your question")
        if user_input:
            session_history = get_session_history(session_id)
            response =conversational_rag_chain.invoke(
                {"input":user_input},
                config={"configurable":{"session_id" : session_id}}
            )

            st.write(st.session_state.store)
            st.write("Assistant", response["answer"])
            st.write("chat_history: ", session_history.messages)
