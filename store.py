import os
import json
from pathlib import Path
from typing import Optional
import httpx



class AgentStore:
    def __init__(self, path: str = None):

        self.model = ''
        self.capabilities = ["chat.completion", "summarization"]
        self.supports_streaming = True
        self.max_concurrency = 1
        self.running_jobs = 0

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
        # data = self.load()
        return {
            "model": self.model,
            "capabilities": self.capabilities,
            "supports_streaming": self.supports_streaming,
            "max_concurrency": self.max_concurrency,
            "running_jobs": self.running_jobs
        }

    def save_credentials(self, agent_id: str, secret_key: str) -> None:
        data = self.load()
        data["AGENT_ID"] = agent_id
        data["SECRET_KEY"] = secret_key
        self.save(data)

    async def save_model_config(self,):
        try:
            async with httpx.AsyncClient() as client:
                response = await client.get("http://localhost:8080/v1/models", timeout=10.0)
                response.raise_for_status()
                data = response.json()
                model_full_name = data['data'][0]["id"]
                clean_model_name = os.path.splitext(model_full_name)[0]
                self.model = clean_model_name
        except httpx.HTTPStatusError as e:
            print(f"HTTP error: {e.response.status_code}")
        except httpx.RequestError:
            print("Error when connecting to model")
        except (KeyError, IndexError, TypeError):
            print("The response layout is not reachable")
        except Exception as e:
            print(e)