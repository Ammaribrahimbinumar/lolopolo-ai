from fastapi.testclient import TestClient
from app.main import app
from app.knowledge import KnowledgeStore

client = TestClient(app)

def test_root_and_health_contract():
    assert client.get("/").status_code == 200
    result = client.get("/health")
    assert result.status_code == 200 and "inference" in result.json()

def test_dynamic_agent_lifecycle():
    created = client.post("/api/agents",json={"role":"critic"})
    assert created.status_code == 200
    agent_id = created.json()["agent"]["id"]
    assert client.delete(f"/api/agents/{agent_id}").status_code == 200
    assert client.delete(f"/api/agents/{agent_id}").status_code == 404

def test_unknown_agent_role_rejected():
    assert client.post("/api/agents",json={"role":"wizard"}).status_code == 422

def test_knowledge_store_provenance(tmp_path):
    store = KnowledgeStore(str(tmp_path/"test.sqlite3"))
    item = store.add("Earth orbits the Sun.","fixture",0.9,"candidate",{"kind":"test"})
    assert item["source"] == "fixture" and item["confidence"] == 0.9
    assert store.list()[0]["metadata"] == {"kind":"test"}

def test_chat_validates_empty_message():
    assert client.post("/api/chat",json={"message":""}).status_code == 422


def test_training_studio_collects_and_reviews_examples(tmp_path):
    from app.training import TrainingStudio
    studio = TrainingStudio(str(tmp_path/"training.sqlite3"))
    question = studio.question("physics", 0)
    example = studio.add("physics", question["question"], "Energy is conserved in an isolated system.")
    assert studio.stats()["candidate"] == 1
    approved = studio.review(example["id"], "approved")
    assert approved["status"] == "approved"
    assert studio.stats()["approved"] == 1
