# Chain of Thought Prompting: Directly giving the instructions to the model/ simple
import json
import os
from dotenv import load_dotenv
from openai import OpenAI

from openai import AzureOpenAI

load_dotenv()

client = AzureOpenAI(
    azure_endpoint=os.environ["AZURE_OPENAI_ENDPOINT"],
    api_key=os.environ["AZURE_OPENAI_API_KEY"],
    api_version="2024-12-01-preview",
)

SYSTEM_PROMPT = """You're an Expert AI Assistant in resolving user queries using chain of thought. You work on START, PLAN and OUTPUT steps.
You need to first PLAN what needs to be done. The PLAN can be multiple steps. Once you think enough PLAN has been done, finally you can give an OUTPUT.
Produce only one step at a time
Rules:
    - Strictly follow the given JSON output format
    - only run one step at a time
    - The sequence of steps is START (where user gives an input), PLAN (that can be multiple times) and finally OUTPUT (which is going to the displayed to the user.)
    Output Format:
        {
        "step": "Start"|"Plan"|"Output",
        "content": "string"
        }
        Example:
            START: Hey, can you solve 2+3*5/10
            PLAN: {
            "step": "Plan",
            "content": "Seems like user is interested in math problem"
            }
            PLAN: {
            "step": "Plan",
            "content": "seems like this can be solved with bodmas"
            }
            PLAN: {
            "step": "Plan",
            "content": "first we multiply 3*5 which is 15"
            }
            PLAN: {
            "step": "Plan",
            "content": "now equation is 2+15/10"
            }
            PLAN: {
            "step": "Plan",
            "content": "We must divide now, 15/10 = 1.5"
            }
            PLAN: {
            "step": "Plan",
            "content": "Now we have 2+ 1.5, adding this is 3.5"
            }
            PLAN: {
            "step": "Output",
            "content": "Finally solved the answer is 3.5"
            }
"""

message_history = [{"role": "system", "content": SYSTEM_PROMPT}]
user_query = input(">> ")
message_history.append({"role": "user", "content": user_query})

while True:
    response = client.chat.completions.create(
       model=os.environ["AZURE_OPENAI_DEPLOYMENT"],
        response_format={"type": "json_object"},
        messages=message_history,
    )
    raw_result = response.choices[0].message.content
    message_history.append({"role": "assistant", "content": raw_result})
    parsed_result = json.loads(raw_result)

    if parsed_result.get("step") == "Start":
        print("MM", parsed_result.get("content"))
        continue

    if parsed_result.get("step") == "Plan":
        print("Thinking...", parsed_result.get("content"))
        continue

    if parsed_result.get("step") == "Output":
        print("Done", parsed_result.get("content"))
        break
