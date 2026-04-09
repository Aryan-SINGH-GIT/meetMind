from fastapi import FastAPI, UploadFile, File, BackgroundTasks
from fastapi.middleware.cors import CORSMiddleware
import os
from dotenv import load_dotenv
from groq import Groq

# Import existing LangGraph pipeline
from multi_agent_system import build_meetmind_pipeline

load_dotenv()

app = FastAPI(title="MeetMind API", version="1.0.0")

# Setup CORS for the mobile app or browser clients
app.add_middleware(
    CORSMiddleware,
    allow_origins=["*"],
    allow_credentials=True,
    allow_methods=["*"],
    allow_headers=["*"],
)

# Initialize Groq client purely for Audio transcription
# We use LangChain Groq for the main pipeline as defined in multi_agent_system.py
groq_client = Groq(api_key=os.getenv("GROQ_API_KEY"))

# Pre-build pipeline
pipeline = build_meetmind_pipeline()

@app.get("/")
def read_root():
    return {"message": "MeetMind FastAPI Server is running."}

@app.post("/api/upload-audio")
async def process_audio_endpoint(file: UploadFile = File(...)):
    print(f"Received audio file: {file.filename}")
    
    # Read the audio bytes directly into memory
    audio_bytes = await file.read()
    
    # 1. Transcribe audio using Groq Whisper API
    try:
        print("Transcribing audio via Groq Whisper...")
        transcription_res = groq_client.audio.transcriptions.create(
            file=(file.filename, audio_bytes),
            model="whisper-large-v3-turbo",
            response_format="json",
            language="en",
        )
        transcript_text = transcription_res.text
        print("Transcription complete:", transcript_text[:100], "...")
    except Exception as e:
        print(f"Error in transcription: {e}")
        return {"error": str(e)}
        
    # 2. Run the LangGraph Phase 4 multi-agent pipeline
    try:
        print("Running LangGraph pipeline...")
        initial_state = {"transcript": transcript_text}
        result = pipeline.invoke(initial_state)
        
        return {
            "status": "success",
            "transcript": transcript_text,
            "report": result["final_report"]
        }
    except Exception as e:
        print(f"Error in processing LangGraph pipeline: {e}")
        return {"error": str(e), "transcript": transcript_text}

if __name__ == "__main__":
    import uvicorn
    # Make sure to run on 0.0.0.0 so the mobile app on the same network can access it
    uvicorn.run(app, host="0.0.0.0", port=8000)
