from pydantic import BaseModel
from typing import List

class AnalyzeRequest(BaseModel):
    ticker: str
    date: str
    selected_analysts: List[str] = ["market", "social", "news", "fundamentals"]
    research_depth: str = "medium"
    llm_provider: str = "openai"
    llm_model: str = "gpt-5.5"

