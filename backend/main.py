import sys
import os
from fastapi import FastAPI
from fastapi.middleware.cors import CORSMiddleware
from dotenv import load_dotenv

# Load environment variables from the parent directory
load_dotenv(os.path.join(os.path.dirname(os.path.dirname(__file__)), ".env"))

# Apply stdout/stderr redirection for agent logging
from utils import ThreadLocalStdout
sys.stdout = ThreadLocalStdout(sys.stdout)
sys.stderr = ThreadLocalStdout(sys.stderr)

from routers.providers import router as providers_router
from routers.analyze import router as analyze_router

app = FastAPI(title="TradingAgents Web API")

app.add_middleware(
    CORSMiddleware,
    allow_origins=["*"],
    allow_credentials=True,
    allow_methods=["*"],
    allow_headers=["*"],
)

# Include Modular Routers
app.include_router(providers_router, prefix="/api", tags=["Providers"])
app.include_router(analyze_router, prefix="/api", tags=["Analysis"])

@app.get("/")
async def root():
    return {"message": "TradingAgents Web API is running!"}
