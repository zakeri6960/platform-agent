import json
from datetime import datetime, timezone

from providers.openai_compatible_provider import (
    OpenAICompatibleProvider,
)


class Worker:
    def __init__(
        self,
        nats_client,
        metadata,
    ):
        self.nats = nats_client
        self.metadata = metadata
        self.provider = OpenAICompatibleProvider()

    async def start(self):
        subject = (
            f"jobs.execute.{self.metadata["agent_id"]}"
        )

        print(f"Listening on {subject}")

        while True:
            try:
                messages = await self.nats.fetch_jobs(
                    batch=1,
                    timeout=5,
                )

                if not messages:
                    continue

                print(
                    f"Received {len(messages)} message(s)"
                )

                for msg in messages:
                    await self.handle_job(msg)

            except Exception as e:
                print(
                    f"Worker loop error: {e}"
                )

    async def handle_job(self, msg):
        data = None
        job_id = None
        request_id = None
        attempt = None

        try:
            data = json.loads(
                msg.data.decode()
            )

            print(
                f"Job received: "
                f"{data.get('eventId')}"
            )

            payload = data["data"]

            job_id = payload["jobId"]
            request_id = payload["requestId"]
            attempt = payload["attempt"]

            messages = (
                payload["payload"]["messages"]
            )

            sequence = 0

            async for token in (
                self.provider.stream_chat(messages)
            ):
                sequence += 1

                await self.nats.publish(
                    "jobs.progress",
                    {
                        "eventId": (
                            f"{job_id}:{sequence}"
                        ),
                        "eventType":
                            "jobs.progress",
                        "timestamp":
                            datetime.now(
                                timezone.utc
                            ).isoformat(),
                        "data": {
                            "jobId": job_id,
                            "requestId":
                                request_id,
                            "attempt": attempt,
                            "agentId":
                                self.metadata["agent_id"],
                            "sequence":
                                sequence,
                            "delta": token,
                            "done": False,
                        },
                    },
                )

            await self.nats.publish(
                "jobs.completed",
                {
                    "eventId":
                        f"{job_id}:completed",
                    "eventType":
                        "jobs.completed",
                    "timestamp":
                        datetime.now(
                            timezone.utc
                        ).isoformat(),
                    "data": {
                        "jobId": job_id,
                        "requestId":
                            request_id,
                        "attempt": attempt,
                        "agentId":
                            self.metadata["agent_id"],
                        "result": {
                            "finishReason":
                                "stop",
                        },
                    },
                },
            )

            await msg.ack()

            print(
                f"Job completed: {job_id}"
            )

        except Exception as e:
            print(
                f"Job failed: {e}"
            )

            try:
                if (
                    job_id is not None
                    and request_id is not None
                ):
                    await self.nats.publish(
                        "jobs.failed",
                        {
                            "eventId":
                                f"{job_id}:failed",
                            "eventType":
                                "jobs.failed",
                            "timestamp":
                                datetime.now(
                                    timezone.utc
                                ).isoformat(),
                            "data": {
                                "jobId":
                                    job_id,
                                "requestId":
                                    request_id,
                                "attempt":
                                    attempt,
                                "agentId":
                                    self.metadata.agent_id,
                                "error":
                                    str(e),
                            },
                        },
                    )
            except Exception as publish_error:
                print(
                    "Failed to publish "
                    f"failure event: "
                    f"{publish_error}"
                )

            try:
                await msg.ack()
            except Exception as nak_error:
                print(
                    f"NAK failed: "
                    f"{nak_error}"
                )