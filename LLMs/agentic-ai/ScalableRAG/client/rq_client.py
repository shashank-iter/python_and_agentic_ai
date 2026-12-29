# client/rq_client.py
from queues.process_query import process_query
from redis import Redis
from rq import Queue

queue = Queue(connection=Redis(host="localhost", port=6379))

queue.enqueue(process_query, "")

if __name__ == "__main__":
    queue.enqueue(process_query, "")
