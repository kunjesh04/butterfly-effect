# load_dotenv MUST run before any other imports so os.environ is fully
# populated for LangSmith, LangChain, and any SDK that reads env vars at import time.
from dotenv import load_dotenv
load_dotenv(override=False)

from contextlib import asynccontextmanager

from fastapi import FastAPI
from fastapi.responses import FileResponse
from fastapi.staticfiles import StaticFiles

from backend.endpoints.router import api_router
from backend.logger import get_logger
from config.settings import settings

log = get_logger(__name__)


@asynccontextmanager
async def lifespan(_app: FastAPI):
    log.info("=" * 60)
    log.info("Butterfly Effect starting up")
    log.info("Provider : %s", settings.llm_provider)
    log.info("Model    : %s", settings.model_id)
    log.info("Debug    : %s", settings.debug)
    log.info("LangSmith: %s", settings.langsmith_tracing)
    log.info("=" * 60)
    yield
    log.info("Butterfly Effect shutting down")


app = FastAPI(title="Butterfly Effect", version="1.0.0", lifespan=lifespan)

app.include_router(api_router, prefix="/api")
app.mount("/static", StaticFiles(directory="ui"), name="static")


@app.get("/")
async def serve_ui():
    return FileResponse("ui/index.html")
