from pathlib import Path
import json

BASE_DIR = Path(__file__).resolve().parent.parent
DATA = BASE_DIR / "data"

VACANCIES = json.loads(
    (DATA / "vacancies.json").read_text(encoding="utf-8")
)

RESUME = (DATA / "resume.md").read_text(encoding="utf-8")


APPLICATIONS = []

def short_salary(v: dict) -> str:
    sign = {"RUB": "₽", "USD": "$", "EUR": "€"}[v["currency"]]
    return f"{v['salary_from']:,}–{v['salary_to']:,} {sign}".replace(",", " ")



