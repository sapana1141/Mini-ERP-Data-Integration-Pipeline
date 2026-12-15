"""Shared settings for the integration scripts (middleman, receiver API, worker).

Everything comes from environment variables / .env. Nothing secret lives in code.
"""
import os

from dotenv import load_dotenv

load_dotenv()


def require(name: str) -> str:
    value = os.getenv(name)
    if not value:
        raise RuntimeError(f"Missing required environment variable {name} (see .env.example)")
    return value


# Redis queue
REDIS_HOST = os.getenv("REDIS_HOST")
REDIS_PORT = int(os.getenv("REDIS_PORT"))
QUEUE_NAME = os.getenv("QUEUE_NAME")
PROCESSING_QUEUE = f"{QUEUE_NAME}:processing"  # messages currently being handled
DEAD_LETTER_QUEUE = f"{QUEUE_NAME}:dead"       # messages that failed permanently
