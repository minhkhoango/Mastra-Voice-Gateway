# Mastra Voice Gateway

A bridge connecting Twilio (PSTN) to the Mastra AI Agent via Vocode. 

### Prerequisites
- ngrok
- API Keys: Twilio, Deepgram, Azure Speech, OpenAI (for the mock brain)

### Installation
```bash
poetry install # pip install . may fail
source .venv/bin/activate
```

Copy the example env and fill in your keys:

```bash
cp .env.example .env
```

### Running the Stack

#### Terminal 1: Mock Mastra
Runs a local FastAPI server simulating the Mastra Agent.

```bash
uvicorn mock_brain.server:app --port 4111 --reload
```

#### Terminal 2: The Tunnel
```bash
ngrok http 3000
```

Update Twilio Console/Develop/Configure with/ with the newly created free.app url

![URL Setup](assets/URL_setup.png)

#### Terminal 3: Vocode Bridge
Runs the telephony server.

```bash
export BASE_URL="your-ngrok-url.ngrok-free.app" # Remove https://
python -m src.main
```


## Technical Decisions & Fixes

### Deepgram Enum Serialization Patch
**Location:** `src/main.py line 64`.
The "DeepgramTranscriberConfig.from_telephone_input_device" function serializes the sampling rate using Enum class by default, causing immediate WebSocket closure (immediate phone call drop). So, I explicitly set DEFAULT_SAMPLING_RATE = int(8000).