import json
import time

from fastapi import FastAPI
from fastapi.staticfiles import StaticFiles
from openai import OpenAI
from dotenv import load_dotenv
from typing import Literal

from fastapi import Response
from fastapi import HTTPException

from openai import OpenAI, APIError
import os
from pydantic import BaseModel
from starlette.responses import StreamingResponse
from pathlib import Path
load_dotenv(override=True)

from dotenv import load_dotenv
SYSTEM = """Отвечай как строгий тимлид на Код ревью"""
MODEL = os.getenv("VLLM_MODEL")
DATA = Path("data")
VACANCIES = json.loads((DATA/"vacancies.json").read_text(encoding="utf-8"))
RESUME = (DATA/"resume.md").read_text(encoding="utf-8")
client = OpenAI(
    base_url=os.getenv("VLLM_BASE_URL"),
    api_key=os.getenv("VLLM_API_KEY"),
    max_retries=3
)
app = FastAPI()
def short_salary(v: dict) -> str:
    sign = {"RUB": "₽", "USD": "$", "EUR": "€"}[v["currency"]]
    return f"{v['salary_from']:,}–{v['salary_to']:,} {sign}".replace(",", " ")

def event(data:dict)->str:
    return f"data: {json.dumps(data, ensure_ascii=False)}\n\n"

class ChatRequest(BaseModel):
    messages:list[dict]

@app.post("/api/chat")
def chat(req:ChatRequest):
    def events():
        try:
            with client.responses.stream(
                    model=MODEL,
                    max_output_tokens=10240,
                    instructions=SYSTEM,
                    input=req.messages,
            ) as stream:
                for chunk in stream:
                    if chunk.type == "response.output_text.delta":
                        yield event({
                            "type": "text",
                            "text": chunk.delta
                        })
                        time.sleep(0.1)
        except APIError as e:
            yield event({"type":"error", "message":f"Ошибка модели {e.message}"})
        yield event({"type":"done"})
    return StreamingResponse(events(),media_type="text/event-stream")

@app.get("/api/vacancies")
def list_vacancies():
    return [
        {
            "id": v["id"],
            "title": v["title"],
            "company": v["company"],
            "city": v["city"],
            "format": v["format"],
            "salary": short_salary(v)
        }
        for v in VACANCIES
    ]
@app.get("/api/resume")
def get_resume():
    return {"text": RESUME}

@app.get("/api/vacancies/{vacancy_id}")
def get_vacancy(vacancy_id: int):
    for v in VACANCIES:
        if v["id"] == vacancy_id:
            return v

    raise HTTPException(
        status_code=404,
        detail="Вакансия не найдена"
    )
class Match(BaseModel):
    score: int
    strengths: list[str]
    gaps: list[str]
    questions:list[str]


class VacancyAnalysis(BaseModel):
    title: str
    company: str
    salary_from: int | None
    salary_to: int | None
    currency: str | None
    format: str | None
    skills: list[str]
    match: Match
    seniority: Literal["junior", "middle", "senior", "lead"] | None
class AnalyzeRequest(BaseModel):
    text:str
@app.post("/api/vacancies/analyze")
def analyze_vacancy(req: AnalyzeRequest) -> VacancyAnalysis:
    response = client.responses.parse(
        model=MODEL,
        max_output_tokens=10240,
        instructions=SYSTEM,
        input=[
            {
                "role": "user",
                "content": (
                    "Разбери вакансию и сравни с резюме. "
                    "Оценку score ставь честно.\n\n"
                    f"<vacancy>\n{req.text}\n</vacancy>\n\n"
                    f"<resume>\n{RESUME}\n</resume>"
                )
            }
        ],
        text_format=VacancyAnalysis
    )
    return response.output_parsed

app.mount("/", StaticFiles(directory="web", html=True), name="web")


