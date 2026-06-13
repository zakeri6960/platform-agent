import json
from pathlib import Path
from typing import Optional



class AgentStore:
    def __init__(self, path: str = None):
        if path is None:
            self.path = Path(__file__).parent / "data" / "agent.json"
        else:
            self.path = Path(path)
            
        self.path.parent.mkdir(parents=True, exist_ok=True)

    def exists(self) -> bool:
        return self.path.exists()

    def load(self) -> dict:
        if not self.exists():
            return {}
        return json.loads(self.path.read_text())

    def save(self, data: dict) -> None:
        self.path.write_text(json.dumps(data, indent=2))

    def load_credentials(self):
        data = self.load()
        return {
            "agent_id":data.get("AGENT_ID"),
            "secret_key":data.get("SECRET_KEY"),
        }

    def load_config(self):
        data = self.load()
        return {
            "model":data.get("MODEL_NAME", "Gemma3"),
            "capabilities":data.get(
                "CAPABILITIES",
                ["chat.completion", "summarization"],
            ),
            "supports_streaming":data.get("SUPPORTS_STREAMING", True),
            "max_concurrency":data.get("MAX_CONCURRENCY", 1),
            "running_jobs":data.get("RUNNING_JOBS", 0),
        }

    def save_credentials(self, agent_id: str, secret_key: str) -> None:
        data = self.load()
        data["AGENT_ID"] = agent_id
        data["SECRET_KEY"] = secret_key
        self.save(data)
