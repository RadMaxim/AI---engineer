import json
from app.store import APPLICATIONS, RESUME, VACANCIES, short_salary

TOOLS = [{
    "name":"filter_vacancies",
    "descriptions":"Отфильтровать вакансии из базы по точным условиям: минимальная зарплата",
    "input_schema":{
        "type":"object",
        "properties":{
            "min_salary":{"type":"integer", "description":"Нижняя граница зарплаты"},
            "currency":{"type":"string", "enum":["RUB", "USD", "EUR"]},
            "format":{"type":"string", "enum":["удаленно", "гибрид", "офис"]},
                "keyword":{"type":"string", "description":"Слово которое должно быть в названии или тексте"}
            }
        }

}]

def filter_vacancies(min_salary=None, currency=None, format=None, keyword=None):
    result =[]
    for v in VACANCIES:
        if min_salary is not None and v["salary_to"]<min_salary:
            continue
        if currency and v["currency"] != currency:
            continue
        if format and v["format"] != format:
            continue
        if keyword and keyword.lower() not in (v["tittle"]+v["text"]).lower():
            continue
        result.append({"id":v["id"], "tittle":v["tittle"], "company":v["company"], "format":v["format"], "salary":short_salary(v)})
    return result

FUNCTIONS = {
    "filter_vacancies":filter_vacancies
}

def run_tool(name:str, args:dict)->str:
    result = FUNCTIONS[name](**args)
    return result if isinstance(result, str) else json.dumps(result, ensure_ascii=False)