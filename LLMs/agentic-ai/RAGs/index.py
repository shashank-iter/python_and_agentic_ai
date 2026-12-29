# Indexing the documents
import os
from pathlib import Path

# this code works in synchronous mode and this is not how its done in production
from dotenv import load_dotenv
from langchain_community.document_loaders import PyPDFLoader
from langchain_openai import AzureOpenAIEmbeddings
from langchain_qdrant import QdrantVectorStore
from langchain_text_splitters import RecursiveCharacterTextSplitter
from pydantic import SecretStr

load_dotenv()
pdf_path = Path(__file__).parent / "pdf-node.pdf"

# load this file into python program
loader = PyPDFLoader(file_path=pdf_path)
docs = loader.load()

# split the text
text_splitter = RecursiveCharacterTextSplitter(chunk_size=1000, chunk_overlap=400)
chunks = text_splitter.split_documents(documents=docs)

# create vector embedding using Azure OpenAI
embedding_model = AzureOpenAIEmbeddings(
    azure_endpoint=os.environ["AZURE_OPENAI_ENDPOINT"],
    api_key=SecretStr(os.environ["AZURE_OPENAI_API_KEY"]),
    api_version="2024-12-01-preview",
    azure_deployment=os.environ["AZURE_OPENAI_EMBEDDING_DEPLOYMENT"],
)

vector_store = QdrantVectorStore.from_documents(
    documents=chunks,
    embedding=embedding_model,
    url="http://localhost:6333",
    collection_name="pdf-node",
)

print("Indexing Done!")
