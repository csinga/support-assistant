"""Optional loopback API for the offline support example."""
import json
from pathlib import Path
from typing import Literal
from fastapi import FastAPI
from pydantic import BaseModel, Field
from assistant import HelpDesk

app = FastAPI(title="Bilingual support example")
desk = HelpDesk(json.loads(Path(__file__).with_name("example.json").read_text(encoding="utf8")))


class Request(BaseModel):
    query: str = Field(max_length=1000)
    language: Literal["en","fr"]


@app.post("/answer")
def answer(request: Request):
    return desk.answer(request.query,request.language)
