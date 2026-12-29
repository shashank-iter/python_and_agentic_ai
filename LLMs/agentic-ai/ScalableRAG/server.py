# C:\Users\shaspandey\Desktop\python_and_agentic_ai\LLMs\agentic-ai\ScalableRAG\server.py
from client.rq_client import queue
from dotenv import load_dotenv
from fastapi import FastAPI, Query
from queues.process_query import process_query  # importing function not the file

load_dotenv()

app = FastAPI()


@app.get("/")
def root():
    return {"status": "Server healthy"}


@app.post("/chat")
def chat(query: str = Query(..., description="chat query of user")):
    job = queue.enqueue(process_query, query)
    return {"status": "queued", "job_id": job.id}  # puts the job in the queue


@app.get("/get-result")
def get_result(job_id: str = Query(..., description="Job ID")):
    job = queue.fetch_job(job_id=job_id)
    print(job)
    result = job.return_value()
    return {"result": result}
