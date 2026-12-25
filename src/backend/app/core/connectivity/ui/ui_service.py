""" 
    Main service managing connection between the frontend UI and this API backend
"""

import asyncio
from typing import Optional
import json


class UIService:
    """ manages connection between this FastAPI project and the frontend """
    def __init__(self):
        self.clients: list[asyncio.Queue] = set()


    async def broadcast_sse(self, event: str, message: str):
        """ broadcast a server-sent event to all UI clients """

        for client in self.clients:
            if client.full():
                client.get_nowait()
            await client.put((event, message))
        return {"status": "broadcasted", "event": event, "message": message}



# Singleton instance for application-wide event bus
_ui_service: Optional[UIService] = None


def get_ui_service() -> UIService:
    """Get the global UIService instance"""
    global _ui_service
    if _ui_service is None:
        _ui_service = UIService()
    return _ui_service