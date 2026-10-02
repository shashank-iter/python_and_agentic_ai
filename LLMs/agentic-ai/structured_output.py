# Chain of Thought Prompting: Directly giving the instructions to the model/ simple
import json
import os
from typing import Optional

import requests
from dotenv import load_dotenv
from openai import AzureOpenAI
from pydantic import BaseModel, Field

load_dotenv()

client = AzureOpenAI(
    azure_endpoint=os.environ["AZURE_OPENAI_ENDPOINT"],
    api_key=os.environ["AZURE_OPENAI_API_KEY"],
    api_version="2024-12-01-preview",
)


def get_weather(city: str):
    url = f"https://wttr.in/{city.lower()}?format=%C+%t"
    response = requests.get(url)
    if response.status_code == 200:
        return f"The weather in {city} is {response.text}"
    return "Something went wrong"


available_tools = {"get_weather": get_weather}


SYSTEM_PROMPT = """You're an Expert AI Assistant in resolving user queries using chain of thought. You work on START, PLAN and OUTPUT steps.
You need to first PLAN what needs to be done. The PLAN can be multiple steps. Once you think enough PLAN has been done, finally you can give an OUTPUT.
For every tool call, wait for the Observe step which is output from the tool.
Produce only one step at a time
Rules:
    - Strictly follow the given JSON output format
    - only run one step at a time
    - The sequence of steps is START (where user gives an input), PLAN (that can be multiple times) and finally OUTPUT (which is going to the displayed to the user.)

Available tools:
    - get_weather(city:str): Takes city name as an input string and returns the weather info about the city
    Output Format:
        {
        "step": "Start"|"Plan"|"Output"|"Tool"|"Observe",
        "content": "string",
        "tool": "string",
        "output": "string",
        "input": "string"
        }
        Example:
            START: Hey, whats the weather like in Delhi ?
            PLAN: {
            "step": "Plan",
            "content": "Seems like user is interested in knowing whats the weather in Delhi"
            }
            PLAN: {
            "step": "Plan",
            "content": "Lets see if we have any available tool from the list of available toosl"
            }
            PLAN: {
            "step": "Plan",
            "content": "great we have get_weather tool available for this query, I need to call get_weather tool for delhi as input for city"
            }
            Tool: {
            "step": "Tool",
            "input": "delhi"
            "tool": get_weather
            }
            Observe: {
            "step": "Observe",
            "tool": "get_weather",
            "output": "The temperature of delhi is cloudy with 20 celcius"
            }
            PLAN: {
            "step": "Plan",
            "content": "Great! I got the weather info about delhi!"
            }
            Output: {
            "step": "Output",
            "content": "The weather in delhi is 20 degree celcius with cloudy sky"
            }
"""


class Output_Format(BaseModel):
    step: str = Field(
        ..., description="The ID of the step, example Plan, Start, Output"
    )
    content: Optional[str] = Field(None, description="the optional string content")
    tool: Optional[str] = Field(
        None, description="tool to be used for the user's request"
    )
    input: Optional[str] = Field(
        None, description="The the input param of tool to call"
    )


while True:
    message_history = [{"role": "system", "content": SYSTEM_PROMPT}]
    user_query = input(">> ")
    message_history.append({"role": "user", "content": user_query})

    while True:
        # the below line of code gives the raw content which requires parsing
        # response = client.chat.completions.content

        # the completions.parse, uses the custom output format built with pydantic base model to give parsed results and enforced outputs
        response = client.chat.completions.parse(
            model=os.environ["AZURE_OPENAI_DEPLOYMENT"],
            response_format=Output_Format,
            messages=message_history,
        )
        raw_result = response.choices[0].message.parsed
        message_history.append({"role": "assistant", "content": raw_result.model_dump_json()})
        # error fix: either append response.choices[0].message.content, with content, or use raw_result.model_dump_json
        # as raw result is Python Object OutputFormat class it will throw error of passed directly.


        # no need of json.loads as now the results are already parsed
        # parsed_result = json.loads(raw_result)
        parsed_result = raw_result

        if parsed_result.step == "Start":
            print("Start: ", parsed_result.content)
            continue

        if parsed_result.step == "Tool":
            print(
                "Calling Tool: ",
                parsed_result.tool,
                "Input: ",
                parsed_result.input,
            )
            tool_to_call = parsed_result.tool
            tool_input = parsed_result.input
            tool_response = available_tools[tool_to_call](tool_input)
            print(f" {tool_to_call} ({tool_input}) = {tool_response}")
            message_history.append(
                {
                    "role": "developer",
                    "content": json.dumps(
                        {
                            "step": "Observe",
                            "tool": tool_to_call,
                            "input": tool_input,
                            "output": tool_response,
                        }
                    ),
                }
            )

        if parsed_result.step == "Plan":
            print("Thinking... ", parsed_result.content)
            continue

        if parsed_result.step == "Output":
            print("Done: ", parsed_result.content)
            break
