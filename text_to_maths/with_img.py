import os

import pytesseract
import streamlit as st
from dotenv import load_dotenv
from langchain.agents import Tool, initialize_agent
from langchain.agents.agent_types import AgentType
from langchain.callbacks import StreamlitCallbackHandler
from langchain.chains import LLMChain, LLMMathChain
from langchain.prompts import PromptTemplate
from langchain_community.utilities import WikipediaAPIWrapper
from langchain_groq import ChatGroq
from PIL import Image

load_dotenv()

st.set_page_config(page_title="Maths Problem Solver")

st.title("Text/Image to Maths Problem Solver using Google Gemma 2")

groq_api_key = os.getenv("GROQ_API_KEY")
llm = ChatGroq(model_name="Gemma2-9b-It", groq_api_key=groq_api_key)

# Wikipedia Tool
wikipedia_wrapper = WikipediaAPIWrapper()
wikipedia_tool = Tool(
    name="Wikipedia",
    func=wikipedia_wrapper.run,
    description="Search the internet for various information."
)

# Calculator Tool
maths_chain = LLMMathChain.from_llm(llm=llm)
calculator = Tool(
    name="Calculator",
    func=maths_chain.run,
    description="Solve mathematical calculations."
)

# Reasoning Tool
prompt = """
You are an agent tasked with solving mathematical questions. Logically arrive at the solution and provide a step-by-step explanation:
Question: {question}
Answer:
"""
prompt_template = PromptTemplate(
    input_variables=["question"],
    template=prompt
)
reasoning_chain = LLMChain(llm=llm, prompt=prompt_template)
reasoning_tool = Tool(
    name="Reasoning",
    func=reasoning_chain.run,
    description="Handles logical and reasoning-based math problems."
)

# Initialize the Agent
assistant_agent = initialize_agent(
    tools=[wikipedia_tool, calculator, reasoning_tool],
    llm=llm,
    agent=AgentType.ZERO_SHOT_REACT_DESCRIPTION,
    verbose=False,
    handle_parsing_error=True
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
    st.image(uploaded_image, caption="Uploaded Image", use_container_width=True)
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

            st_cb = StreamlitCallbackHandler(st.container(), expand_new_thoughts=False)
            response = assistant_agent.run(final_question, callbacks=[st_cb])

            st.session_state.messages.append({"role": "assistant", "content": response})
            st.write("#### Response:")
            st.success(response)
    else:
        st.warning("Please provide a question or upload an image.")
