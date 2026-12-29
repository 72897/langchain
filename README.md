# LangChain projects

Small AI apps built with LangChain: chat with documents, a database, the web and more, together with my learning notebooks.

## The problem it solves

A language model alone does not know your documents, cannot look into your database, is bad at arithmetic and forgets the last question. Each app here adds one of the missing parts.

**What users run into**

- Answers sound right but have no source
- Long PDFs, videos and pages take too long to read
- Asking a database a question means knowing SQL
- Chatbots get simple sums wrong

## Features

- **PDF chat** (`q_n_a_chat_bot/rag_pdf.py`): questions about your PDFs, with chat history
- **Search chat** (`q_n_a_chat_bot/search_engine.py`): answers with web search, Wikipedia and arXiv
- **Database chat** (`sqlite/app.py`): questions in plain English to an SQL database
- **Summaries** (`text_summarization/app.py`): YouTube videos and web pages
- **Maths solver** (`text_to_maths/app.py`): word problems, worked out by a real calculator
- **Simple chatbots** with OpenAI, Gemini and Ollama (`q_n_a_chat_bot/`)
- **API** (`1langchian/LCEL/appapi.py`): a translation chain behind FastAPI
- **Notebooks** (`1langchian/`): loading, splitting, embeddings, vector stores and chains

## Built with

- Python and LangChain 1
- Streamlit and FastAPI
- Groq, Google Gemini, OpenAI or a local model with Ollama
- FAISS and Chroma

## How to run it

1. Install [Python](https://www.python.org/downloads/) 3.10 or newer. On Windows, tick "Add python.exe to PATH" in the installer.

2. On this page, click the green **Code** button, then **Download ZIP**. Extract the ZIP file.

3. Open the extracted folder. On Windows, click the address bar, type `cmd` and press Enter. A black window opens in this folder.

4. Install the libraries. They are about 1 GB, which takes 10 to 30 minutes on most connections.

   Windows:

   ```bat
   python -m venv venv
   venv\Scripts\activate
   pip install -r requirements.txt
   ```

   Linux and Mac:

   ```bash
   python3 -m venv venv
   source venv/bin/activate
   pip install -r requirements.txt
   ```

5. Get a free key at https://console.groq.com/keys. Create the settings file, open `.env` with a text editor and put your key after `GROQ_API_KEY=`.

   Windows:

   ```bat
   copy .env.example .env
   ```

   Linux and Mac:

   ```bash
   cp .env.example .env
   ```

6. Start the app you want.

   | App | Command |
   | --- | --- |
   | PDF chat | `streamlit run q_n_a_chat_bot/rag_pdf.py` |
   | Search chat | `streamlit run q_n_a_chat_bot/search_engine.py` |
   | Database chat | `streamlit run sqlite/app.py` |
   | Summaries | `streamlit run text_summarization/app.py` |
   | Maths solver | `streamlit run text_to_maths/app.py` |

7. Open http://localhost:8501 in your browser.

To stop the app, press Ctrl + C in the black window. Next time, open the black window in the folder again and only run `venv\Scripts\activate` (Linux and Mac: `source venv/bin/activate`) and the start command.

The chatbots ask for the API key on the page. The other apps read it from `.env`.

## Settings

| Name | Meaning |
| --- | --- |
| `GROQ_API_KEY` | Groq models |
| `GEMINI_API_KEY` | Google Gemini |
| `OLLAMA_MODEL` | Local model for the Ollama apps |
| `LANGCHAIN_API_KEY, LANGCHAIN_PROJECT, LANGCHAIN_TRACING_V2` | LangSmith tracing, optional |

Put them in a `.env` file and never commit it.

## Author

Kunal Singh, [github.com/72897](https://github.com/72897)
