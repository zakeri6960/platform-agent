import asyncio
import os
from pathlib import Path
import httpx



class LlamaRuntime:
    def __init__(self, model):
        self.process = None
        self.model = model
        self.host = "127.0.0.1"
        self.port = int(os.getenv("LLAMAFILE_PORT", "8080"))

        base_dir = Path(__file__).resolve().parent

        self.model_path = Path(
            os.getenv(
                "LLAMAFILE_PATH",
                str(
                    base_dir
                    / "models"
                    / self.model
                ),
            )
        )

    async def start(self):
        if not self.model_path.exists():
            raise FileNotFoundError(
                f"Llamafile not found: {self.model_path}"
            )

        print(f"Starting {self.model_path.name}")

        self.process = await asyncio.create_subprocess_exec(
            str(self.model_path),
            "--nobrowser",
            "--port",
            str(self.port),
            stdout=asyncio.subprocess.PIPE,
            stderr=asyncio.subprocess.PIPE,
        )

        await self.wait_until_ready()

    async def wait_until_ready(self, timeout: int = 120):
        async with httpx.AsyncClient(timeout=5.0) as client:

            for _ in range(timeout):

                if (
                    self.process
                    and self.process.returncode is not None
                ):
                    stderr = ""

                    if self.process.stderr:
                        try:
                            stderr = (
                                await self.process.stderr.read()
                            ).decode(
                                errors="ignore"
                            )
                        except Exception:
                            pass

                    raise RuntimeError(
                        f"Llamafile exited.\n{stderr}"
                    )

                try:
                    response = await client.get(
                        f"http://{self.host}:{self.port}/v1/models"
                    )

                    if response.status_code == 200:
                        print("Llamafile ready")
                        return

                except Exception:
                    pass

                await asyncio.sleep(1)

        raise TimeoutError(
            f"Llamafile startup timeout ({timeout}s)"
        )

    async def shutdown(self):
        if not self.process:
            return

        try:
            self.process.terminate()

            await asyncio.wait_for(
                self.process.wait(),
                timeout=10,
            )

        except asyncio.TimeoutError:
            self.process.kill()
            await self.process.wait()

        finally:
            self.process = None