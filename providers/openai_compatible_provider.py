import json
import httpx


class OpenAICompatibleProvider:
    def __init__(
        self,
        base_url: str = "http://127.0.0.1:8080",
    ):
        self.base_url = base_url.rstrip("/")

    async def stream_chat(self, messages: list):

        timeout = httpx.Timeout(
            connect=10.0,
            read=None,
            write=10.0,
            pool=10.0,
        )

        async with httpx.AsyncClient(
            timeout=timeout
        ) as client:

            async with client.stream(
                "POST",
                f"{self.base_url}/v1/chat/completions",
                json={
                    "messages": messages,
                    "stream": True,
                },
            ) as response:

                response.raise_for_status()

                async for line in response.aiter_lines():

                    if not line:
                        continue

                    if not line.startswith("data:"):
                        continue

                    data = line[5:].strip()

                    if data == "[DONE]":
                        return

                    try:
                        payload = json.loads(data)

                        if payload.get("error"):
                            raise RuntimeError(
                                payload["error"]
                            )

                        delta = (
                            payload["choices"][0]
                            .get("delta", {})
                            .get("content")
                        )

                        if delta:
                            yield delta

                    except json.JSONDecodeError:
                        continue