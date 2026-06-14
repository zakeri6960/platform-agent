from pathlib import Path
import json
import shutil

class CheckIfAgentExists:
    def __init__(self):
        self.path = Path(__file__).parent / "data" / "agent.json"

    def check(self):
        if self.path.exists():
            data = json.loads(self.path.read_text())
            agent_id = data.get("AGENT_ID")
            if not agent_id:
                shutil.rmtree(Path(__file__).parent / "data")
                print("Agent id was not exist and and the data folder deleted")