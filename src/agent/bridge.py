# mastra_agent.py
import aiohttp
import logging
from typing import AsyncGenerator
from vocode.streaming.agent.base_agent import RespondAgent, GeneratedResponse # type: ignore
from vocode.streaming.models.agent import AgentConfig # type: ignore
from vocode.streaming.models.message import BaseMessage # type: ignore


logger = logging.getLogger(__name__)

class MastraAgentConfig(AgentConfig):
    mastra_endpoint: str = "http://127.0.0.1:4111/api/agent/generate"

class MastraAgent(RespondAgent[MastraAgentConfig]):
    def __init__(self, agent_config: MastraAgentConfig):
        super().__init__(agent_config)
        self.endpoint = agent_config.mastra_endpoint
        logger.info(f"MastraAgent initialized with endpoint: {self.endpoint}")

    async def generate_response(
        self,
        human_input: str,
        conversation_id: str,
        is_interrupt: bool = False,
        bot_was_in_medias_res: bool = False,
    ) -> AsyncGenerator[GeneratedResponse, None]:
        logger.info(f"Generating response for conversation {conversation_id}: {human_input}")
        
        try:
            async with aiohttp.ClientSession() as session:
                payload = {"prompt": human_input, "caller_id": conversation_id}
                async with session.post(self.endpoint, json=payload) as resp:
                    if resp.status == 200:
                        data = await resp.json()
                        response_text = data.get("response")
                        logger.info(f"Agent response received: {response_text}")
                        yield GeneratedResponse(
                            message=BaseMessage(text=response_text),
                            is_interruptible=True
                        )
                    else:
                        logger.warning(f"Agent endpoint returned status {resp.status}")
                        yield GeneratedResponse(
                            message=BaseMessage(text="Error connecting to Mastra brain."),
                            is_interruptible=True
                        )
        except Exception as e:
            logger.exception(f"Failed to generate response: {e}")
            yield GeneratedResponse(
                message=BaseMessage(text="Sorry, the connection failed."),
                is_interruptible=True
            )