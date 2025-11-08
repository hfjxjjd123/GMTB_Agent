import aiohttp
import asyncio
from typing import Any
import os

class PredictionTool:
    def __init__(self):
        self.prediction_server_url = os.getenv("PREDICTION_SERVER_URL")

    async def get_position(self) -> dict[str, Any]:
        return await self._retry_async(self._get_next_position)
    
    async def _get_next_position(self) -> dict[str, Any]:
        try:
            async with aiohttp.ClientSession() as session:
                async with session.get(f"{self.prediction_server_url}/predict") as response:
                    if response.status == 200:
                        data = await response.json()
                        return data
                    else:
                        print(f"Error getting next position: {response.status}")
                        return None
        except Exception as e:
            print(f"Error getting next position: {e}")
            raise e
    
    async def _retry_async(self, func, max_retries: int = 3, delay: int = 5, *args, **kwargs):
        for attempt in range(max_retries):
            try:
                return await func(*args, **kwargs)
            except Exception as e:
                if attempt == max_retries - 1:
                    raise e
                print(f"재시도 {attempt + 1}/{max_retries}: {e}")
                await asyncio.sleep(delay)
        return None