import json

from nats.aio.client import Client as NATS
from nats.js.api import (
    ConsumerConfig,
    DeliverPolicy,
    AckPolicy,
)


class NatsClient:
    def __init__(self, agent_id):
        self.nc = NATS()

        self.js = None
        self.subscription = None

        self.agent_id = agent_id

    async def on_disconnect(self):
        print("Disconnected from NATS")

    async def on_reconnect(self):
        print(
            f"Reconnected to NATS: "
            f"{self.nc.connected_url}"
        )

    async def on_closed(self):
        print("NATS connection closed")

    async def on_error(self, e):
        print(f"NATS error: {e}")

    async def connect(self):
        await self.nc.connect(
            servers=["nats://163.5.94.5:4222"],
            disconnected_cb=self.on_disconnect,
            reconnected_cb=self.on_reconnect,
            closed_cb=self.on_closed,
            error_cb=self.on_error,
        )

        self.js = self.nc.jetstream()

        print("Connected to NATS")

        consumer_name = self.agent_id

        subject = (
            f"jobs.execute.{self.agent_id}"
        )

        try:
            await self.js.consumer_info(
                "JOBS",
                consumer_name,
            )

            print(
                f"Consumer already exists: "
                f"{consumer_name}"
            )

        except Exception:
            print(
                f"Creating consumer: "
                f"{consumer_name}"
            )

            await self.js.add_consumer(
                stream="JOBS",
                config=ConsumerConfig(
                    durable_name=consumer_name,
                    filter_subject=subject,
                    deliver_policy=DeliverPolicy.LAST,
                    ack_policy=AckPolicy.EXPLICIT,
                ),
            )

        self.subscription = (
            await self.js.pull_subscribe(
                subject=subject,
                durable=consumer_name,
                stream="JOBS",
            )
        )

        print(
            f"Consumer ready: "
            f"{consumer_name}"
        )

    async def publish(
        self,
        subject: str,
        payload: dict,
    ):
        await self.nc.publish(
            subject,
            json.dumps(payload).encode(),
        )

    async def subscribe(
        self,
        subject: str,
        callback,
    ):
        await self.nc.subscribe(
            subject,
            cb=callback,
        )

    async def fetch_jobs(
        self,
        batch: int = 1,
        timeout: int = 5,
    ):
        if not self.subscription:
            raise RuntimeError(
                "Subscription not initialized"
            )

        try:
            messages = await self.subscription.fetch(
                batch=batch,
                timeout=timeout,
            )

            return messages

        except Exception:
            return []

    async def close(self):
        try:
            await self.nc.drain()
        finally:
            await self.nc.close()

        print("NATS connection closed")