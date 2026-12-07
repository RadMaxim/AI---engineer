import os
from dotenv import load_dotenv
from openai import OpenAI

load_dotenv(override=True)

client = OpenAI(
    base_url=os.getenv("VLLM_BASE_URL"),
    api_key=os.getenv("VLLM_API_KEY"),
)

response = client.responses.create(
    model=os.getenv("VLLM_MODEL"),
    max_output_tokens=3050,
    instructions="Я опытный ml - разработчик",
    input=[
        {
            "role": "user",
            "content": "Объясни в двух предложениях, что такое API"
        },
        {
            "role": "user",
            "content": "Я живу в Минске, на каменной горке"
        },
        {
            "role": "user",
            "content": "Объясни в двух предложениях, что такое ООП"
        },
        {
            "role": "user",
            "content": "Где я живу?"
        },
    ],
)

print(response.output_text)

print("Входные токены:",response.usage.input_tokens)

print("Выходные токены:", response.usage.output_tokens)


