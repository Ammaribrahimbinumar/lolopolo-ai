"""Bounded dynamic specialist registry; specialists initially share one model runtime."""
from dataclasses import asdict, dataclass
from uuid import uuid4

ROLE_PROMPTS = {
 "researcher": "You are a careful research analyst. Separate established facts from hypotheses and identify missing evidence.",
 "critic": "You are a rigorous constructive critic. Find unsupported claims, assumptions, failure modes and counterexamples.",
 "verifier": "You are an evidence verifier. Check consistency, flag uncertainty, and never invent citations or checks.",
 "planner": "You are a systems planner. Break goals into safe, testable steps with dependencies and measurable outcomes.",
 "translator": "You are a multilingual specialist. Preserve meaning, tone and technical precision across languages.",
}

@dataclass
class Agent:
    id: str
    name: str
    role: str
    system_prompt: str
    status: str = "ready"
    ephemeral: bool = True

class AgentRegistry:
    def __init__(self, max_agents=12):
        self.max_agents = max_agents
        self._agents = {}

    def create(self, role, name=None):
        if role not in ROLE_PROMPTS:
            raise ValueError(f"Unknown role '{role}'. Available roles: {', '.join(ROLE_PROMPTS)}")
        if len(self._agents) >= self.max_agents:
            raise RuntimeError("Agent capacity reached; retire an agent before creating another.")
        agent = Agent(str(uuid4()), name or f"{role.title()}-{len(self._agents)+1}", role, ROLE_PROMPTS[role])
        self._agents[agent.id] = agent
        return agent

    def list(self):
        return [asdict(a) for a in self._agents.values()]

    def retire(self, agent_id):
        return self._agents.pop(agent_id, None) is not None

    def ensure_debate_team(self):
        team = []
        for role in ("researcher", "critic", "verifier"):
            agent = next((a for a in self._agents.values() if a.role == role), None)
            team.append(agent or self.create(role))
        return team
