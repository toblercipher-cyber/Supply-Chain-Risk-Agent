import os
import hashlib

from langchain_community.document_loaders import (
    PyPDFLoader,
    CSVLoader,
    JSONLoader,
    TextLoader,
)
from langchain_text_splitters import RecursiveCharacterTextSplitter
from langchain_chroma import Chroma

from utils.errors import handle_rag_errors, UnsupportedFileTypeError
from services.embeddings import embedding_model


# ---- Loader map: pdf, csv, json, txt ----
LOADER_MAP = {
    ".pdf": PyPDFLoader,
    ".csv": CSVLoader,
    ".json": lambda path: JSONLoader(path, jq_schema=".", text_content=False),
    ".txt": TextLoader,
}

CHROMA_PERSIST_DIR = "chroma_store"


@handle_rag_errors("build_retriever")
def build_retriever(file_path: str):
    """
    Builds a retriever for the given file. Called at runtime per-request,
    NOT at module load time, because we don't know the file path in advance.
    Uses a unique collection name per file to avoid accumulation.
    """
    ext = os.path.splitext(file_path)[1].lower()
    loader_class = LOADER_MAP.get(ext)

    if loader_class is None:
        raise UnsupportedFileTypeError(f"Unsupported file type: {ext}")

    loader = loader_class(file_path)
    document = loader.load()

    splitter = RecursiveCharacterTextSplitter(chunk_size=800, chunk_overlap=100)
    chunks = splitter.split_documents(document)

    # Unique collection name based on file path hash
    file_hash = hashlib.md5(file_path.encode()).hexdigest()[:12]
    collection_name = f"doc_{file_hash}"

    vectorstore = Chroma.from_documents(
        documents=chunks,
        embedding=embedding_model,
        persist_directory=CHROMA_PERSIST_DIR,
        collection_name=collection_name,
    )

    return vectorstore.as_retriever(search_kwargs={"k": 4})