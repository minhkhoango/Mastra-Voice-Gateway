# mock_mastra.py
# Run this with: uvicorn mock_mastra:app --port 4111 --reload
import logging
import os
from fastapi import FastAPI
from openai.types.chat.chat_completion import ChatCompletion
from pydantic import BaseModel
from openai import AsyncOpenAI
from dotenv import load_dotenv


logging.basicConfig(
    level=logging.DEBUG,
    format="%(asctime)s - %(name)s - %(levelname)s - %(message)s",
    handlers=[
        logging.FileHandler("debug.log")
    ]
)
logger = logging.getLogger(__name__)

load_dotenv()
client = AsyncOpenAI(api_key=os.getenv("OPENAI_API_KEY"))

app = FastAPI()


class AgentRequest(BaseModel):
    prompt: str
    caller_id: str = "unknown"

@app.post("/api/agent/generate")
async def generate_response(request: AgentRequest):
    logger.info(f"Agent request from {request.caller_id}: {request.prompt}")

    try:
        completion: ChatCompletion = await client.chat.completions.create(
            model="gpt-4o-mini",
            messages=[
                {"role": "system", "content": "You are a helpful hotel assistant. Keep your answers briefly, under 2 sentences. Conversational style."},
                {"role": "user", "content": request.prompt}
            ],
            max_tokens=60,
        )
        ai_response = completion.choices[0].message.content
    except Exception as e:
        logger.error(f"OpenAI error: {e}")
        ai_response = "I'm sorry, my brain is experiencing some latency. Could you repeat that?"

    logger.info(f"Agent response: {ai_response}")
    return {"response": ai_response}