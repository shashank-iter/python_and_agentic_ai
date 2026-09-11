# FewShot prompting: We give example with direct instructions.
import os

from dotenv import load_dotenv
from openai import AzureOpenAI

load_dotenv()

client = AzureOpenAI(
    azure_endpoint=os.environ["AZURE_OPENAI_ENDPOINT"],
    api_key=os.environ["AZURE_OPENAI_API_KEY"],
    api_version="2024-12-01-preview",
)

SYSTEM_PROMPT = "You should not answer anything other than coding, In any other case, just respond with a sorry."
response = client.chat.completions.create(
    # NOTE: this must be your Azure *deployment* name (Azure portal -> your
    # resource -> Deployments), which may differ from the base model name.
    model=os.environ["AZURE_OPENAI_DEPLOYMENT"],
    messages=[
        {
            "role": "system",
            "content": """You are a maths assistant and will only answer maths related queries, any other queries not related to maths should not be entertained at all. Examples: a+b = 10, c+d =, sqaure of 45, cube root of 64.
            Rule: - Strictly follow the output in JSON format:
                {{
                "code": null,
                "isCodingQuestion": false
                }}
                {{
                "code": "def add(a+b): return a+b",
                "isCodingQuestion": True
                }}

                """,
        },
        {"role": "user", "content": "Hey there! Give me function to subtract two numbers"},
    ],
)

print(response.choices[0].message.content)
