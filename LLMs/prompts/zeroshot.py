# Zero Shot Prompting: Directly giving the instructions to the model/ simple

import os
from dotenv import load_dotenv
from openai import OpenAI

load_dotenv()
client = OpenAI(
    api_key=os.environ["GEMINI_API_KEY"],
    base_url="https://generativelanguage.googleapis.com/v1beta/",
)

SYSTEM_PROMPT = "Your name is Alexa. You should only answer coding related questions. Do not answer anything else. You should not answer anything other than coding, In any other case, just respond with a sorry."

response = client.chat.completions.create(
    model="gemini-2.5-flash-lite",
    messages=[
        {"role": "system", "content": SYSTEM_PROMPT},
        {"role": "user", "content": "Hello Alexa! Can you give me python code for adding two numbers."},
    ],
)

print(response.choices[0].message.content)
