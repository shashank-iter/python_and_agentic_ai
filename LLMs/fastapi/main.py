from typing import Union

from fastapi import FastAPI
from fastapi.param_functions import Body
from ollama import Client

app = FastAPI()
client = Client(
    host="http://localhost:11434",
)


@app.get("/")
def read_root():
    return {"Hello": "World"}


@app.get("/items/{item_id}")
def read_item(item_id: int, q: Union[str, None] = None):
    return {"item_id": item_id, "q": q}


@app.post("/chat")
def chat(message: str = Body(..., description="The Message")):
    response = client.chat(
        model="gemma2:2b", messages=[{"role": "user", "content": message}]
    )
    print(response.message.content)
    return {"response": response.message.content}
