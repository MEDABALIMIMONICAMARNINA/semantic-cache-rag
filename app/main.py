from fastapi import FastAPI
from pydantic import BaseModel
from app.pipeline import answer

app = FastAPI()


class Ask(BaseModel):
    question: str


@app.post("/ask")
def ask(body: Ask):
    return answer(body.question)
