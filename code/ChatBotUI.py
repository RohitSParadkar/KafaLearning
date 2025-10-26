import streamlit as st
import pandas as pd
import tempfile
import os
import requests
from langchain_text_splitters import RecursiveCharacterTextSplitter
from langchain_ollama import OllamaEmbeddings,OllamaLLM
from langchain_community.vectorstores import Chroma
from langchain_classic.chains import retrieval_qa

# --- CONFIG ---
MODEL_NAME = "llama3.2"
OLLAMA_BASE_URL = "http://localhost:11434"
CHROMA_DB_DIR = "./chroma_store"
EMBEDDING_MODEL = "nomic-embed-text"
SMALL_CSV_THRESHOLD = 10  # Rows below this are considered "small"
# ---------------

st.set_page_config(page_title="Llama 3.2 Chatbot (CSV + General Chat)", layout="centered")
st.title("Llama 3.2 Local Chatbot")

# --- SESSION STATE ---
if "vectorstore" not in st.session_state:
    st.session_state.vectorstore = None
if "csv_loaded" not in st.session_state:
    st.session_state.csv_loaded = False
if "messages" not in st.session_state:
    st.session_state.messages = []

# --- SIDEBAR FILE UPLOAD ---
uploaded_file = st.sidebar.file_uploader("📎 Upload CSV file", type=["csv"])

# --- PROCESS CSV ---
if uploaded_file and not st.session_state.csv_loaded:
    with st.spinner("Processing CSV..."):
        df = pd.read_csv(uploaded_file)
        num_rows = len(df)
        csv_text = df.to_csv(index=False)

        # --- SMALL CSV: bypass Chroma ---
        if num_rows <= SMALL_CSV_THRESHOLD:
            st.session_state.csv_text = csv_text  # store text directly
            st.session_state.csv_mode = "small"
            st.session_state.csv_loaded = True
            st.sidebar.success("Small CSV loaded. Direct LLM mode enabled!")

        # --- LARGE CSV: embed + Chroma ---
        else:
            # Split the CSV text into chunks
            splitter = RecursiveCharacterTextSplitter(chunk_size=2000, chunk_overlap=200)
            chunks = splitter.split_text(csv_text)

            # Create embeddings and persist Chroma
            embedder = OllamaEmbeddings(model=EMBEDDING_MODEL, base_url=OLLAMA_BASE_URL)
            vectorstore = Chroma.from_texts(chunks, embedding=embedder, persist_directory=CHROMA_DB_DIR)
            vectorstore.persist()

            st.session_state.vectorstore = vectorstore
            st.session_state.csv_mode = "large"
            st.session_state.csv_loaded = True
            st.sidebar.success("Large CSV indexed with Chroma successfully!")

# --- LLM SETUP ---
llm = OllamaLLM(model=MODEL_NAME, base_url=OLLAMA_BASE_URL)

# --- CHAT UI ---
st.divider()


# Display previous messages
for msg in st.session_state.messages:
    with st.chat_message(msg["role"]):
        st.markdown(msg["content"])

# Chat input
prompt = st.chat_input("Ask me something...")

if prompt:
    st.session_state.messages.append({"role": "user", "content": prompt})
    with st.chat_message("user"):
        st.markdown(prompt)

    # --- SMALL CSV MODE ---
    if st.session_state.csv_loaded and st.session_state.csv_mode == "small":
        with st.chat_message("assistant"):
            with st.spinner("Answering from CSV text..."):
                full_prompt = f"Here is the CSV data:\n{st.session_state.csv_text}\n\nAnswer the question: {prompt}"
                payload = {"model": MODEL_NAME, "prompt": full_prompt, "stream": False}
                try:
                    res = requests.post(f"{OLLAMA_BASE_URL}/api/generate", json=payload, timeout=120)
                    res.raise_for_status()
                    data = res.json()
                    answer = data.get("response") or data.get("output") or "No response"
                except Exception as e:
                    answer = f"⚠️ Error: {e}"
                st.markdown(answer)
                st.session_state.messages.append({"role": "assistant", "content": answer})

    # --- LARGE CSV MODE ---
    elif st.session_state.csv_loaded and st.session_state.csv_mode == "large":
        with st.chat_message("assistant"):
            with st.spinner("Searching your CSV..."):
                try:
                    retriever = st.session_state.vectorstore.as_retriever(search_kwargs={"k": 3})
                    qa_chain = retrieval_qa.from_chain_type(llm=llm, retriever=retriever, chain_type="stuff")
                    answer = qa_chain.run(prompt)
                except Exception as e:
                    answer = f"Error while running QA chain: {e}"
                st.markdown(answer)
                st.session_state.messages.append({"role": "assistant", "content": answer})

    # --- GENERAL CHAT MODE ---
    else:
        with st.chat_message("assistant"):
            with st.spinner("Thinking..."):
                payload = {"model": MODEL_NAME, "prompt": prompt, "stream": False}
                try:
                    res = requests.post(f"{OLLAMA_BASE_URL}/api/generate", json=payload, timeout=120)
                    res.raise_for_status()
                    data = res.json()
                    response_text = data.get("response") or data.get("output") or "No response"
                except Exception as e:
                    response_text = f"Error: {e}"
                st.markdown(response_text)
                st.session_state.messages.append({"role": "assistant", "content": response_text})
