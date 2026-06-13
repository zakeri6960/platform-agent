import psutil


class AgentMetadataBuilder:
    def build(self, credentials, config):
        return {
            "agentId": credentials["agent_id"],
            "secretKey": credentials["secret_key"],
            "model": config.get("model", "gemma3"),
            "capabilities": config.get("capabilities", []),
            "supportsStreaming": config.get("supports_streaming", True),
            "status": "ONLINE",
            "maxConcurrency": config.get("max_concurrency", 1),
            "runningJobs": config.get("running_jobs", 0),
            "resources": {
                "cpuCores": psutil.cpu_count(),
                "ramGb": round(psutil.virtual_memory().total / 1024**3, 2),
            },
        }
