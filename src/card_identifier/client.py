import os
from pathlib import Path

import httpx
from anthropic import Anthropic
from dotenv import load_dotenv

load_dotenv()

_CUSTOM_CA_BUNDLE = Path(__file__).resolve().parent.parent.parent / "combined_ca_bundle.pem"


def get_client() -> Anthropic:
    api_key = os.environ["ANTHROPIC_API_KEY"]
    if _CUSTOM_CA_BUNDLE.exists():
        http_client = httpx.Client(verify=str(_CUSTOM_CA_BUNDLE))
        return Anthropic(api_key=api_key, http_client=http_client)
    return Anthropic(api_key=api_key)
