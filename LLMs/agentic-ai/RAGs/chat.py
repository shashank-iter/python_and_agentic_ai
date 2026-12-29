import os

# this code works in synchronous mode and this is not how its done in production
from dotenv import load_dotenv
from langchain_openai import AzureOpenAIEmbeddings
from langchain_qdrant import QdrantVectorStore
from openai import AzureOpenAI
from pydantic import SecretStr

load_dotenv()

embedding_model = AzureOpenAIEmbeddings(
    azure_endpoint=os.environ["AZURE_OPENAI_ENDPOINT"],
    api_key=SecretStr(os.environ["AZURE_OPENAI_API_KEY"]),
    api_version="2024-12-01-preview",
    azure_deployment=os.environ["AZURE_OPENAI_EMBEDDING_DEPLOYMENT"],
)

vector_store = QdrantVectorStore.from_existing_collection(
    embedding=embedding_model,
    url="http://localhost:6333",
    collection_name="pdf-node",
)

# Take User Input
user_query = input("Ask something...")

# revelant chunks from the vector DB
search_results = vector_store.similarity_search(query=user_query)

context = "\n\n\n".join(
    [
        f"Page Content: {result.page_content} \n Page Number: {result.metadata['page_label']}\nFile Location: {result.metadata['source']}"
        for result in search_results
    ]
)

SYSTEM_PROMPT = f"""Your are an helpful AI assistant, which answers the user query based on the available context retrieved from a pdf file along with page_contents and page_number. You should only answer the user based on the following context and navigate the user to open the right page number to know more.
Context:
    {context}
"""
client = AzureOpenAI(
    azure_endpoint=os.environ["AZURE_OPENAI_ENDPOINT"],
    api_key=os.environ["AZURE_OPENAI_API_KEY"],
    api_version="2024-12-01-preview",
)

response = client.chat.completions.create(
    model=os.environ["AZURE_OPENAI_DEPLOYMENT"],
    messages=[
        {"role": "system", "content": SYSTEM_PROMPT},
        {"role": "user", "content": user_query},
    ],
)

print("> ", response.choices[0].message.content)
