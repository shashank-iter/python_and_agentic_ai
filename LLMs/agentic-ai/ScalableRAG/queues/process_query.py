# C:\Users\shaspandey\Desktop\python_and_agentic_ai\LLMs\agentic-ai\ScalableRAG\queues\process_query.py
import os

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

client = AzureOpenAI(
    azure_endpoint=os.environ["AZURE_OPENAI_ENDPOINT"],
    api_key=os.environ["AZURE_OPENAI_API_KEY"],
    api_version="2024-12-01-preview",
)

vector_store = QdrantVectorStore.from_existing_collection(
    embedding=embedding_model,
    url="http://localhost:6333",
    collection_name="pdf-node",
)


# this is the main function processing the query, this is similar to chat.py file only
def process_query(query):
    print(f"Searching for {query} in Database")
    search_results = vector_store.similarity_search(query=query)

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
    response = client.chat.completions.create(
        model=os.environ["AZURE_OPENAI_DEPLOYMENT"],
        messages=[
            {"role": "system", "content": SYSTEM_PROMPT},
            {"role": "user", "content": query},
        ],
    )

    # print("> ", response.choices[0].message.content)
    return response.choices[0].message.content
