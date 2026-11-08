from agents import Agent, Runner, SQLiteSession
from fastapi import FastAPI
from typing import Literal
from pydantic import BaseModel, Field

class Usage(BaseModel):
    input_tokens: int
    output_tokens: int
    total_tokens: int

class AIMessage(BaseModel):
    model: str
    type: str
    reasoning_effort: str

    created_at: int
    input: str
    output: str

    contextID: int
    messageID: int
    userID: int
    channelID: int

    inference_time_ms: int
    usage: Usage
    status: str
    used_tool: bool
app = FastAPI()

@app.get("/v1/input")
async def input(data: AIMessage):
    if not(data.contextID):
        pass
    

