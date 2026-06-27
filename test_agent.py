import asyncio
import os
from google.adk.runners import InMemoryRunner
from google.adk.events import Event
from app.agent import app

async def main():
    runner = InMemoryRunner(app=app)
    events = runner.run(
        user_id="test_user",
        session_id="test_session",
        events=[Event(content="Why my potato plant is not growing")]
    )
    async for event in events:
        print(f"[{event.author}]: {event.content}")

if __name__ == "__main__":
    asyncio.run(main())
