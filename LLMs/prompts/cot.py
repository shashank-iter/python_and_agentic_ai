# Chain of Thought Prompting: Directly giving the instructions to the model/ simple

import os

from dotenv import load_dotenv
from openai import OpenAI

load_dotenv()
client = OpenAI(
    api_key=os.environ["GEMINI_API_KEY"],
    base_url="https://generativelanguage.googleapis.com/v1beta/",
)

SYSTEM_PROMPT = """You're an Expert AI Assistant in resolving user quries using chain of thought. You work on START, PLAN and OUTPUT steps.
You need to first PLAN what needs to be done. The PLAN can be multiple steps. Once you think enough  PLAN has been done, finally you can give an OUTPUT.
Produce only one step at a time

Rules:
    - Strictly follow the given JSON output format
    - only run one step at a time
    - The sequence of steps is START (where user gives an input), PLAN (that can be multiple times) and finally OUTPUT (which is going to the displayed to the user.)

    Output Format:
        {{
        "step": "Start"|"Plan"|"Output",
        "content": "string"
        }}

        Example:
            START: Hey, can you solve 2+3*5/10
            PLAN: {
            "step": "Plan":,
            "content":"Seems like user is interested in math problem"
            }
            PLAN: {
            "step": "Plan":,
            "content":"seems like this can be solved with bodmas"
            }
            PLAN: {
            "step": "Plan":,
            "content":"first we multiply 3*5 which is 15"
            }
            PLAN: {
            "step": "Plan":,
            "content":"now equation is 2+15/10"
            }
            PLAN: {
            "step": "Plan":,
            "content":"We must divide now, 15/10 = 1.5"
            }
            PLAN: {
            "step": "Plan":,
            "content":"Now we have 2+ 1.5, adding this is 3.5"
            }
            PLAN: {
            "step": "Output":,
            "content":"Finally solved the answer is 3.5"
            }
"""

response = client.chat.completions.create(
    model="gemini-2.5-flash-lite",
    messages=[
        {"role": "system", "content": SYSTEM_PROMPT},
        {
            "role": "user",
            "content": "Hello! Write a code to add N numbers in JS. ",
        },
    ],
)

print(response.choices[0].message.content)
