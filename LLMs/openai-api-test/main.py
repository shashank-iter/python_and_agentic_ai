import os

from dotenv import load_dotenv
from openai import AzureOpenAI

load_dotenv()

client = AzureOpenAI(
    azure_endpoint=os.environ["AZURE_OPENAI_ENDPOINT"],
    api_key=os.environ["AZURE_OPENAI_API_KEY"],
    api_version="2024-12-01-preview",
)

response = client.chat.completions.create(
    # NOTE: this must be your Azure *deployment* name (Azure portal -> your
    # resource -> Deployments), which may differ from the base model name.
    model=os.environ["AZURE_OPENAI_DEPLOYMENT"],
    messages=[
        {
            "role": "system",
            "content": "You are a maths assistant and will only answer maths related queries, any other queries not related to maths should not be entertained at all.",
        },
        {"role": "user", "content": "Hey there"},
    ],
)

print(response.choices[0].message.content)
