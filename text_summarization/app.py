import os

import streamlit as st
import validators
from dotenv import load_dotenv
from langchain_community.document_loaders import (UnstructuredURLLoader,
                                                  YoutubeLoader)
from langchain_core.output_parsers import StrOutputParser
from langchain_core.prompts import PromptTemplate
from langchain_groq import ChatGroq

load_dotenv()


st.set_page_config(page_title="Summarize text from youtube and website", page_icon="🐦‍⬛🐦‍⬛")
st.title("🐦‍⬛🐦‍⬛ Summarize text from youtube and website")

st.subheader("Summarize Url")

with st.sidebar:
  groq_api_key = os.getenv("GROQ_API_KEY")

generic_url =st.text_input("URL" , label_visibility="collapsed")



if not groq_api_key:
    st.info("Please set GROQ_API_KEY in your .env file")
    st.stop()

llm = ChatGroq(groq_api_key = groq_api_key, model_name = "openai/gpt-oss-120b")

prompt_template = """
Provide the summary of the following content in not more than 300 words
Content:{text}

"""

prompt = PromptTemplate(input_variables=["text"], template=prompt_template)




if st.button("Summarize the content from youtube or Website"):

  if not generic_url.strip():
    st.error("Please provide the information to get started")

  elif not validators.url(generic_url):
    st.error("Please provide a valid url")

  else:

    try:
      with st.spinner("Waiting.."):
        if "youtube.com" in generic_url or "youtu.be" in generic_url:
          loader = YoutubeLoader.from_youtube_url(generic_url, add_video_info = False)
        else:
          loader = UnstructuredURLLoader(urls=[generic_url],headers = {"User-Agent": "Mozilla/5.0 (Macintosh; Intel Mac OS X 13_5_1) AppleWebKit/537.36 (KHTML, like Gecko) Chrome/116.0.0.0 Safari/537.36"})

        docs =loader.load()

        text = "\n\n".join(doc.page_content for doc in docs).strip()
        if not text:
          st.error("No readable text was found on this page.")
          st.stop()
        # Keep very long pages inside what the model accepts
        chain = prompt | llm | StrOutputParser()
        output_summary = chain.invoke({"text": text[:60000]})

        st.success(output_summary)

    except Exception as e:
      st.error(f"Could not summarize this page: {e}")
