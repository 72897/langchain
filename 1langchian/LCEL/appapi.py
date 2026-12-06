import os

from dotenv import load_dotenv
from fastapi import FastAPI
from langchain_core.output_parsers import StrOutputParser
from langchain_core.prompts import ChatPromptTemplate
from langchain_groq import ChatGroq
from langserve import add_routes

load_dotenv()


groq_api_key = os.getenv("GROQ_API_KEY")

model = ChatGroq(model="openai/gpt-oss-20b",groq_api_key=groq_api_key)


#add template

promt = ChatPromptTemplate.from_messages([
  ("system", "translate the following into {language}"),
  ("user", "{text}")
])

parser = StrOutputParser()

chain = promt | model |parser

app = FastAPI(
  title = "Langchain Server",
  description = "A simple Langchain server using Groq",
  version = "1.0",
)

add_routes(
  app,
chain,
path="/chain"
)


if __name__ == "__main__":
  import uvicorn
  uvicorn.run(app,host="localhost",port=8000)





## to run use appname serve.py
