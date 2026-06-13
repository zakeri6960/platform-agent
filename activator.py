import os
import requests


class AgentActivator:
    def __init__(self, base_url: str | None = None):
        self.base_url = base_url or os.getenv("PLATFORM_URL", "http://localhost:3000")

    def activate(self, registration_key: str):
        response = requests.post(
            f"{self.base_url}/agents/activate",
            json={"registrationKey": registration_key},
            timeout=30,
        )
        response.raise_for_status()
        return response.json()
