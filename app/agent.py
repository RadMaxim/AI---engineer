from openai import OpenAI
import os

from app.tools import TOOLS

SYSTEM = """Ты — карьерный ассистент разработчика. Помогаешь искать работу в IT.
Умеешь: сравнивать вакансию с резюме пользователя, искать вакансии в базе,
писать сопроводительные письма и добавлять отклики в трекер.

Правила:
- Про резюме и вакансии отвечай только по данным из инструментов, не выдумывай.
- Когда называешь вакансию из базы, указывай её id в формате #12.
- Добавляй отклик в трекер, только если пользователь прямо попросил.
- Пиши по-русски, коротко и по делу."""
MODEL = os.getenv("VLLM_MODEL")

client = OpenAI(
    base_url=os.getenv("VLLM_BASE_URL"),
    api_key=os.getenv("VLLM_API_KEY"),
    max_retries=3
)


MAX_STEPS = 8


def run_agent(msg:list[dict]):
    msg = list(msg)
    for _ in range(MAX_STEPS):
        with client.responses.stream(
                model=MODEL,
                max_output_tokens=10240,
                instructions=SYSTEM,
                input=msg,
                tools=TOOLS
        ) as stream:
            for text in stream.text_stream:
                yield {"type":"text", "text":text}
            response= stream.get_final_response()
            if response.stop_reason != "tool_use":
                return 
