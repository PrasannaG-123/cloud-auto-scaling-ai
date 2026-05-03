import logging

logging.basicConfig(level=logging.INFO)

from fastapi import FastAPI
from models.schema import InputData
from services.logic import process_value
import logging
import boto3
import json

# logging setup
logging.basicConfig(level=logging.INFO)

app = FastAPI()

# AWS Lambda client
lambda_client = boto3.client('lambda')

@app.get("/")
def home():
    return {"message": "Backend is working"}

@app.post("/predict")
def predict(data: InputData):
    try:
        logging.info(f"Received data: CPU={data.cpu}, Memory={data.memory}, Requests={data.requests}")

        result = process_value(data.cpu, data.memory, data.requests)

        logging.info(f"Decision: {result}")

        return {
            "cpu": data.cpu,
            "memory": data.memory,
            "requests": data.requests,
            "decision": result
        }

    except Exception as e:
        logging.error(f"Error in predict: {str(e)}")
        return {"error": str(e)}
@app.post("/invoke-lambda")
def invoke_lambda(data: InputData):
    try:
        response = lambda_client.invoke(
            FunctionName="cloud-auto-scale",
            InvocationType="RequestResponse",
            Payload=json.dumps({
                "cpu": data.cpu,
                "memory": data.memory,
                "requests": data.requests
            })
        )

        response_payload = json.loads(response['Payload'].read())

        body = json.loads(response_payload['body'])

        return {
            "lambda_decision": body
        }

    except Exception as e:
        return {"error": str(e)}
import random

@app.get("/simulate")
def simulate():
    cpu = random.randint(10, 100)
    memory = random.randint(20, 90)
    requests = random.randint(100, 2000)

    result = process_value(cpu, memory, requests)

    return {
        "cpu": cpu,
        "memory": memory,
        "requests": requests,
        "decision": result
    }
from fastapi.responses import StreamingResponse
import time

def event_stream():
    while True:
        cpu = random.randint(10, 100)
        memory = random.randint(20, 90)
        requests = random.randint(100, 2000)

        try:
            response = lambda_client.invoke(
                FunctionName="cloud-auto-scale",
                InvocationType="RequestResponse",
                Payload=json.dumps({
                    "cpu": cpu,
                    "memory": memory,
                    "requests": requests
                })
            )

            response_payload = json.loads(response['Payload'].read())
            body = json.loads(response_payload['body'])

            yield f"data: {json.dumps({
                'cpu': cpu,
                'memory': memory,
                'requests': requests,
                'decision': body['decision']
            })}\n\n"

        except Exception as e:
            yield f"data: {json.dumps({'error': str(e)})}\n\n"

        time.sleep(2)

@app.get("/stream")
def stream():
    return StreamingResponse(event_stream(), media_type="text/event-stream")
from fastapi.middleware.cors import CORSMiddleware

app.add_middleware(
    CORSMiddleware,
    allow_origins=["http://localhost:3000"],  # frontend origin
    allow_credentials=True,
    allow_methods=["*"],
    allow_headers=["*"],
)