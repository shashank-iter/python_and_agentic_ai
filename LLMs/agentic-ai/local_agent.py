import json

import requests
from ollama import Client

client = Client(
    host="http://localhost:11434",
)

# small model hence not that effective in handling this task, tool calling fine but results are bad 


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
            "content": "Lets see if we have any available tool from the list of available tools"
            }
            PLAN: {
            "step": "Plan",
            "content": "great we have get_weather tool available for this query, I need to call get_weather tool for delhi as input for city"
            }
            Tool: {
            "step": "Tool",
            "input": "delhi",
            "tool": "get_weather"
            }
            Observe: {
            "step": "Observe",
            "tool": "get_weather",
            "output": ""
            }
            PLAN: {
            "step": "Plan",
            "content": "Great! I got the weather info about delhi!"
            }
            Output: {
            "step": "Output",
            "content": "Weather in hyderabad received in Observe step output."
            }
"""
message_history = [{"role": "system", "content": SYSTEM_PROMPT}]
user_query = input(">> ")
message_history.append({"role": "user", "content": user_query})


while True:
    response = client.chat(
        model="gemma2:2b",
        messages=message_history,
        format="json",
    )
    raw_result = response.message.content
    message_history.append({"role": "assistant", "content": raw_result})

    if not raw_result:
        print("Model returned an empty response. Full response object:", response)
        break

    try:
        parsed_result = json.loads(raw_result)
    except json.JSONDecodeError:
        print("Model returned non-JSON content:", repr(raw_result))
        break

    if parsed_result.get("step") == "Start":
        print("Start: ", parsed_result.get("content"))
        continue

    if parsed_result.get("step") == "Tool":
        print(
            "Calling Tool: ",
            parsed_result.get("tool"),
            "Input: ",
            parsed_result.get("input"),
        )
        tool_to_call = parsed_result.get("tool")
        tool_input = parsed_result.get("input")
        tool_response = available_tools[tool_to_call](tool_input)
        print(f" {tool_to_call} ({tool_input}) = {tool_response}")
        message_history.append(
            {
                "role": "tool",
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
        continue

    if parsed_result.get("step") == "Plan":
        print("Thinking... ", parsed_result.get("content"))
        continue

    if parsed_result.get("step") == "Output":
        print("Done: ", parsed_result.get("content"))
        break
