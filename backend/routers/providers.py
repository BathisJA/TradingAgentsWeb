import os
from fastapi import APIRouter

try:
    from tradingagents.llm_clients.api_key_env import PROVIDER_API_KEY_ENV
    from tradingagents.llm_clients.model_catalog import MODEL_OPTIONS
except ImportError:
    PROVIDER_API_KEY_ENV = {}
    MODEL_OPTIONS = {}

router = APIRouter()

@router.get("/providers")
async def get_providers():
    providers_list = []
    for provider, env_var in PROVIDER_API_KEY_ENV.items():
        if provider not in MODEL_OPTIONS:
            continue
            
        has_key = True
        if env_var:
            has_key = bool(os.environ.get(env_var))
            
        models = []
        for name, model_id in MODEL_OPTIONS[provider].get("deep", []):
            models.append({"id": model_id, "name": name})
            
        providers_list.append({
            "id": provider,
            "name": provider.capitalize() if provider != "openai" else "OpenAI",
            "has_key": has_key,
            "models": models
        })
    return {"providers": providers_list}
