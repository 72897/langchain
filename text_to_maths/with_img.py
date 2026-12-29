import os

import pytesseract
import streamlit as st
from dotenv import load_dotenv
from calculator import calculator
from langchain.agents import create_agent
from langchain_community.tools import WikipediaQueryRun
from langchain_community.utilities import WikipediaAPIWrapper
from langchain_groq import ChatGroq
from PIL import Image

load_dotenv()

st.set_page_config(page_title="Maths Problem Solver")

st.title("Text/Image to Maths Problem Solver using Groq")

groq_api_key = os.getenv("GROQ_API_KEY")
if not groq_api_key:
    st.info("Please set GROQ_API_KEY in your .env file")
    st.stop()

llm = ChatGroq(model_name="openai/gpt-oss-20b", groq_api_key=groq_api_key)

# Wikipedia Tool
wikipedia_tool = WikipediaQueryRun(api_wrapper=WikipediaAPIWrapper())

assistant_agent = create_agent(
    llm,
    [wikipedia_tool, calculator],
    system_prompt=(
        "You solve maths problems. Use the calculator for every sum, explain the solution "
        "step by step, and finish with the answer on its own line."
    ),
)

# Chat Session
if "messages" not in st.session_state:
    st.session_state["messages"] = [
        {"role": "assistant", "content": "Hello! I can solve math problems from text or image."}
    ]

for msg in st.session_state.messages:
    st.chat_message(msg["role"]).write(msg["content"])

# File Uploader for Image
uploaded_image = st.file_uploader("Or upload a math problem image", type=["png", "jpg", "jpeg"])

extracted_question = ""
if uploaded_image:
    st.image(uploaded_image, caption="Uploaded Image", width="stretch")
    image = Image.open(uploaded_image)

    # OCR using pytesseract
    extracted_question = pytesseract.image_to_string(image)
    st.write("**Extracted Text:**", extracted_question)

# Text Input
text_question = st.text_area("Or enter your question:", extracted_question or "I have 3 mangoes and 2 apples, how many fruits do I have?")

# Solve the problem
if st.button("Find the answer"):
    final_question = text_question.strip()
    if final_question:
        with st.spinner("Solving the problem..."):
            st.session_state.messages.append({"role": "user", "content": final_question})
            st.chat_message("user").write(final_question)

            result = assistant_agent.invoke({"messages": st.session_state.messages})
            response = result["messages"][-1].text

            st.session_state.messages.append({"role": "assistant", "content": response})
            st.write("#### Response:")
            st.success(response)
    else:
        st.warning("Please provide a question or upload an image.")
