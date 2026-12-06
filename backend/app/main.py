"""Lolopolo V0.2 API: Father AI, specialist colony and provenance store."""
import asyncio
from contextlib import asynccontextmanager
from fastapi import FastAPI, HTTPException
from fastapi.middleware.cors import CORSMiddleware
from pydantic import BaseModel, Field
from .agents import AgentRegistry
from .config import settings
from .knowledge import KnowledgeStore
from .llm import ModelUnavailable, ollama
from .training import TrainingStudio

registry = AgentRegistry(max_agents=12)
knowledge = KnowledgeStore()
training = TrainingStudio()

@asynccontextmanager
async def lifespan(app: FastAPI):
    yield

app = FastAPI(title=settings.app_name, version=settings.version, lifespan=lifespan)
app.add_middleware(CORSMiddleware, allow_origins=settings.allowed_origins, allow_credentials=False,
                   allow_methods=["GET","POST","DELETE","OPTIONS"], allow_headers=["Content-Type","Authorization"])

class ChatRequest(BaseModel):
    message: str = Field(min_length=1, max_length=12000)
    language: str | None = Field(default=None, max_length=40)

class AgentRequest(BaseModel):
    role: str
    name: str | None = Field(default=None, max_length=80)

class TrainingQuestionRequest(BaseModel):
    topic: str = Field(default="general", min_length=1, max_length=120)

class TrainingAnswerRequest(BaseModel):
    topic: str = Field(default="general", min_length=1, max_length=120)
    question: str = Field(min_length=5, max_length=3000)
    answer: str = Field(min_length=10, max_length=12000)

class TrainingReviewRequest(BaseModel):
    status: str = Field(pattern="^(approved|rejected|candidate)$")

class KnowledgeRequest(BaseModel):
    statement: str = Field(min_length=3, max_length=5000)
    source: str | None = Field(default=None, max_length=2000)
    confidence: float = Field(default=0.5, ge=0, le=1)
    status: str = Field(default="unverified", pattern="^(unverified|candidate|verified|rejected)$")
    metadata: dict = Field(default_factory=dict)

@app.get("/")
async def root():
    return {"name": settings.app_name, "version": settings.version, "docs": "/docs"}

@app.get("/health")
async def health():
    model = await ollama.health()
    return {"status": "ok" if model["reachable"] and model["model_available"] else "degraded",
            "service": settings.app_name, "version": settings.version, "inference": model,
            "agent_count": len(registry.list()), "knowledge_store": "ready"}

@app.post("/api/chat")
async def father_chat(request: ChatRequest):
    system = ("You are Father AI, the coordinating intelligence of Lolopolo AI. Be helpful, precise, multilingual when asked, "
              "and honest about uncertainty. Do not claim to browse, execute tools, train yourself, or verify facts unless it happened. "
              "Do not invent specialist-agent results.")
    if request.language:
        system += f" Respond in this language when possible: {request.language}."
    try:
        reply = await ollama.chat([{"role":"system","content":system},{"role":"user","content":request.message}])
    except ModelUnavailable as exc:
        raise HTTPException(status_code=503, detail={"code":"model_unavailable","message":str(exc),
            "hint":"Install and start Ollama, then pull the configured model. See backend/README.md."}) from exc
    return {"reply":reply,"model":ollama.model,"runtime":"ollama"}

@app.get("/api/agents")
async def list_agents():
    return {"agents":registry.list(),"capacity":registry.max_agents}

@app.post("/api/agents")
async def create_agent(request: AgentRequest):
    try:
        agent = registry.create(request.role, request.name)
    except ValueError as exc:
        raise HTTPException(status_code=422, detail=str(exc)) from exc
    except RuntimeError as exc:
        raise HTTPException(status_code=409, detail=str(exc)) from exc
    return {"agent":agent.__dict__}

@app.delete("/api/agents/{agent_id}")
async def retire_agent(agent_id: str):
    if not registry.retire(agent_id):
        raise HTTPException(status_code=404, detail="Agent not found")
    return {"retired":agent_id}

@app.post("/api/colony/debate")
async def colony_debate(request: ChatRequest):
    try:
        team = registry.ensure_debate_team()
    except RuntimeError as exc:
        raise HTTPException(status_code=409, detail=str(exc)) from exc
    async def run_agent(agent):
        return await ollama.chat([{"role":"system","content":agent.system_prompt+" Participate in a structured review; be concise."},
                                  {"role":"user","content":request.message}], temperature=0.3)
    try:
        outputs = await asyncio.gather(*(run_agent(agent) for agent in team))
    except ModelUnavailable as exc:
        raise HTTPException(status_code=503, detail={"code":"model_unavailable","message":str(exc)}) from exc
    return {"topic":request.message,"participants":[{"id":a.id,"name":a.name,"role":a.role} for a in team],
            "contributions":[{"role":a.role,"response":answer} for a,answer in zip(team,outputs)],
            "note":"Independent specialist perspectives are not proof or a majority-vote verdict."}

@app.post("/api/knowledge")
async def add_knowledge(request: KnowledgeRequest):
    item = knowledge.add(request.statement,request.source,request.confidence,request.status,request.metadata)
    return {"item":item}

@app.get("/api/knowledge")
async def list_knowledge(limit: int = 50):
    if not 1 <= limit <= 200:
        raise HTTPException(status_code=422,detail="limit must be between 1 and 200")
    return {"items":knowledge.list(limit)}


@app.post("/api/training/question")
async def training_question(request: TrainingQuestionRequest):
    """Generate a guided teaching question without requiring an external AI model."""
    return training.question(request.topic, training.stats()["total"])

@app.post("/api/training/answer")
async def training_answer(request: TrainingAnswerRequest):
    example = training.add(request.topic, request.question, request.answer)
    item = knowledge.add(request.answer, "human_training:" + example["id"], 0.5, "candidate",
                         {"topic": request.topic, "question": request.question, "training_example_id": example["id"]})
    return {"example": example, "knowledge_item": item,
            "message": "Saved as a candidate. Review it before including it in a training dataset."}

@app.get("/api/training/examples")
async def training_examples(limit: int = 100):
    if not 1 <= limit <= 500:
        raise HTTPException(status_code=422, detail="limit must be between 1 and 500")
    return {"examples": training.list(limit)}

@app.post("/api/training/examples/{example_id}/review")
async def review_training_example(example_id: str, request: TrainingReviewRequest):
    item = training.review(example_id, request.status)
    if item is None:
        raise HTTPException(status_code=404, detail="Training example not found")
    return {"example": item}

@app.get("/api/training/stats")
async def training_stats():
    return training.stats()

@app.get("/api/training/dataset")
async def training_dataset():
    """Export approved examples for a future independent training run."""
    examples = [x for x in training.list(500) if x["status"] == "approved"]
    return {"format": "jsonl-compatible-records", "count": len(examples),
            "examples": [{"instruction": x["question"], "input": x["topic"], "output": x["answer"]}
                         for x in examples],
            "note": "Dataset export only; model weights change only during a separate training run."}
