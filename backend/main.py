import requests
import json
from dotenv import load_dotenv
import os
from fastapi import FastAPI, HTTPException, Depends, Header
from fastapi.responses import JSONResponse
from typing import Annotated
from langchain_openai import ChatOpenAI
from langchain_core.messages import HumanMessage

# from device.transcript import transcript as run_transcript

load_dotenv()

OMI_API_KEY = os.getenv("OMI_API_KEY") or ""
OPENAI_API_KEY = os.getenv("OPENAI_API_KEY") or ""
API_KEY = os.getenv("API_KEY") or ""


def fetch_transcript(api_key: str):
    """Fetch transcript from OMI API."""
    # API endpoint
    url = "https://api.omi.me/v1/dev/user/transcript"

    # Authorization header
    headers = {
        "Authorization": f"Bearer {api_key}"
    }


def fetch_omi_memories(api_key: str):
    """Fetch memories from OMI API."""
    # API endpoint
    url = "https://api.omi.me/v1/dev/user/memories"

    # Authorization header
    headers = {
        "Authorization": f"Bearer {api_key}"
    }

    # Make the GET request
    response = requests.get(url, headers=headers)
    response.raise_for_status()  # Raise an exception for bad status codes
    return response.json()


# Create FastAPI app
app = FastAPI()


def verify_api_key(x_api_key: Annotated[str, Header(alias="X-API-Key")]):
    """Verify the API key from request headers."""
    if x_api_key != API_KEY:
        raise HTTPException(
            status_code=401,
            detail="Invalid API key"
        )
    return x_api_key


@app.get("/memories")
async def get_memories(api_key: str = Depends(verify_api_key)):
    """Endpoint to fetch and return OMI memories."""
    memories = fetch_omi_memories(OMI_API_KEY)
    return JSONResponse(content=memories)


@app.get("/summarize")
async def summarize(api_key: str = Depends(verify_api_key)):
    """Endpoint to summarize the memories from OMI."""
    # Fetch memories from OMI
    memories = fetch_omi_memories(OMI_API_KEY)

    # Create prompt for summarization
    PROMPT = f"""You are a helpful assistant that summarizes conversation memories.

Analyze the following memories data and provide a concise, well-structured summary.

Memories Data:
{json.dumps(memories, indent=2)}

Please provide a summary that includes:
1. Key topics discussed
2. Important events or moments
3. Main themes or patterns
4. Any notable insights

Format your response as clear, readable text."""

    # Create OpenAI model using LangChain
    model = ChatOpenAI(api_key=OPENAI_API_KEY)

    # Pass the PROMPT to the model (ChatOpenAI expects messages)
    message = HumanMessage(content=PROMPT)
    result = model.invoke([message])

    # Return the summarized result
    return JSONResponse(content={"summary": result.content})


@app.get("/transcript")
async def transcript_endpoint(api_key: str = Depends(verify_api_key)):
    """Endpoint to transcribe the memories from OMI."""
    # Transcribe the memories from OMI
    # await run_transcript()
    return JSONResponse(content={"status": "transcription started"})


@app.get("/generate-insights")
async def generate_insights(api_key: str = Depends(verify_api_key)):
    """Endpoint to generate insights from the memories."""
    # Fetch memories from OMI
    memories = fetch_omi_memories(OMI_API_KEY)

    # Create prompt for insights generation
    PROMPT = f"""You are an analytical assistant that generates deep insights from conversation data.

Analyze the following memories and provide meaningful insights:

Memories Data:
{json.dumps(memories, indent=2)}

Please generate insights that include:
1. Behavioral patterns observed
2. Communication style analysis
3. Relationship dynamics
4. Emotional undertones
5. Actionable recommendations

Format your response as structured insights with clear sections."""

    # Create OpenAI model using LangChain
    model = ChatOpenAI(api_key=OPENAI_API_KEY)

    # Pass the PROMPT to the model (ChatOpenAI expects messages)
    message = HumanMessage(content=PROMPT)
    result = model.invoke([message])

    # Return the generated insights
    return JSONResponse(content={"insights": result.content})


@app.get("/index-memories")
async def index_memories(api_key: str = Depends(verify_api_key)):
    """Endpoint to index the memories from OMI."""
    # Fetch memories from OMI
    memories = fetch_omi_memories(OMI_API_KEY)

    # Create prompt for indexing
    PROMPT = f"""You are a data indexing assistant.

Analyze the following memories data and create a structured index:

Memories Data:
{json.dumps(memories, indent=2)}

Please create an index that includes:
1. Chronological timeline of events
2. Key topics and themes
3. Participants and their roles
4. Important dates and timestamps
5. Metadata tags for searchability

Format your response as a structured index."""

    # Store the transcripts on vector db
    # Query the vector db for the memories

TALK_RATIO_PROMPT = """
SYSTEM ROLE:
You are a Conversation Analyst. You estimate participation levels based on transcript text length and turn-taking frequency. Explain your reasoning in the output JSON.

TASK:
1. Identify the speaker (me).
2. Compare the volume of text spoken by the speaker vs. All Other Speakers.
3. Calculate the approximate percentage of the conversation dominated by the speaker.
4. Assess the participation pattern as one of: "Domineering", "Balanced", or "Passive".

OUTPUT JSON FORMAT:
{
    "user_talk_percentage": string,
    "assessment": string,
    "reasoning": string
}

Transcript Data:    
"""

EGO_TRIGGER_PROMPT = """
SYSTEM ROLE:
You are a Behavioral Psychologist specializing in defensive mechanisms. Explain your reasoning in the output JSON.

TASK:
Scan the transcript for moments where the speaker (me) is asked a question or challenged (e.g., "Why did you do that?", "I disagree").
Check the speaker's immediate response. If the tone shifts to aggressive, dismissive, or justifying, flag it as a Trigger.

OUTPUT JSON FORMAT:
{
    "trigger_count": integer,
    "reasoning": string
}

Transcript Data:
"""

INTEGRITY_GAPS_PROMPT = """
SYSTEM ROLE:
You are an Integrity Auditor. You look for logical inconsistencies. Explain your reasoning in the output JSON.

TASK:
1. Extract "Value Statements" where the speaker (me) claims to care about something (e.g., "I value focus," "I want to be healthy").
2. Extract "Action Statements" where the speaker (me) describes what they actually did.
3. Flag any contradictions.

OUTPUT JSON FORMAT:
{
    "gap_count": integer,
    "reasoning": string
}

Transcript Data:
"""


@app.get("/radar")
async def radar(api_key: str = Depends(verify_api_key)):

    return JSONResponse(content={"energy": "70", "velocity": "80", "control": "75"})


@app.get("/mirror")
async def mirror(api_key: str = Depends(verify_api_key)):
    # Read transcript from file instead of fetching memories
    memories = str(fetch_omi_memories(OMI_API_KEY))
    model = ChatOpenAI(api_key=OPENAI_API_KEY)

    talk_ratio = model.invoke(
        [HumanMessage(content=TALK_RATIO_PROMPT + memories)])
    ego_trigger = model.invoke(
        [HumanMessage(content=EGO_TRIGGER_PROMPT + memories)])
    integrity_gaps = model.invoke(
        [HumanMessage(content=INTEGRITY_GAPS_PROMPT + memories)])

    return JSONResponse(content={"talk_ratio": talk_ratio.content, "ego_trigger": ego_trigger.content, "integrity_gaps": integrity_gaps.content, "memories": memories})
