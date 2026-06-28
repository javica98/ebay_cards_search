import os

from anthropic import Anthropic
from dotenv import load_dotenv

load_dotenv()


def get_client() -> Anthropic:
    api_key = os.environ["ANTHROPIC_API_KEY"]
    return Anthropic(api_key=api_key)
