import os
import logging
from fastapi import FastAPI
from contextlib import asynccontextmanager 
from dotenv import load_dotenv

from vocode.streaming.telephony.server.base import TelephonyServer, TwilioInboundCallConfig
from vocode.streaming.telephony.config_manager.in_memory_config_manager import InMemoryConfigManager
from vocode.streaming.models.telephony import TwilioConfig
from vocode.streaming.models.transcriber import DeepgramTranscriberConfig, PunctuationEndpointingConfig
from vocode.streaming.models.synthesizer import AzureSynthesizerConfig
from vocode.streaming.models.message import BaseMessage
from vocode.streaming.agent.abstract_factory import AbstractAgentFactory
from vocode.streaming.models.agent import AgentConfig

from src.logging_config import setup_logging
from src.agent.bridge import MastraAgent, MastraAgentConfig


load_dotenv()
setup_logging()
logger = logging.getLogger(__name__)


@asynccontextmanager
async def lifespan(app: FastAPI):
    # Startup
    logger.info("Application startup complete")
    yield
    # Shutdown
    logger.info("Application shutdown")


app = FastAPI(docs_url=None, lifespan=lifespan)

# --- 1. Factory Pattern ---
class MastraAgentFactory(AbstractAgentFactory):
    def create_agent(
        self, agent_config: AgentConfig, 
    ):
        # Use print() to avoid any logger configuration issues for now
        
        if isinstance(agent_config, MastraAgentConfig):
            return MastraAgent(agent_config=agent_config)
            
        raise Exception("Unknown agent config type")

# --- 2. Configuration & Server Setup ---
BASE_URL = os.getenv("BASE_URL")  # ngrok URL (without https://)

if not BASE_URL:
    raise ValueError("BASE_URL environment variable must be set (e.g., 'your-ngrok.ngrok-free.app')")

telephony_server = TelephonyServer(
    base_url=BASE_URL,
    config_manager=InMemoryConfigManager(),
    inbound_call_configs=[
        TwilioInboundCallConfig(
            url="/inbound_call",
            agent_config=MastraAgentConfig(
                initial_message=BaseMessage(text="Hello, this is the No Walls AI hotel assistant. How can I help you?"),
                generate_responses=True,
            ),
            # I manually set sampling_rate to 8000 (int) to avoid the Enum serialization bug (fix DEFAULT_SAMPLING_RATE)
            transcriber_config=DeepgramTranscriberConfig.from_telephone_input_device(
                endpointing_config=PunctuationEndpointingConfig(),
                api_key=os.getenv("DEEPGRAM_API_KEY", ""),
            ),
            synthesizer_config=AzureSynthesizerConfig.from_telephone_output_device(
                azure_speech_key=os.getenv("AZURE_SPEECH_KEY", ""),
                azure_speech_region=os.getenv("AZURE_SPEECH_REGION", ""),
            ),
            twilio_config=TwilioConfig(
                account_sid=os.getenv("TWILIO_ACCOUNT_SID", ""),
                auth_token=os.getenv("TWILIO_AUTH_TOKEN", ""),
            ),
        )
    ],
    agent_factory=MastraAgentFactory(),
)
logger.info("TelephonyServer initialized")

app.include_router(telephony_server.get_router())

if __name__ == "__main__":
    import uvicorn
    uvicorn.run(app, host="0.0.0.0", port=3000)