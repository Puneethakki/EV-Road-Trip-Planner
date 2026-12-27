
import os
from dotenv import load_dotenv
from mcp import ClientSession
from mcp.client.streamable_http import streamablehttp_client

load_dotenv()

async def get_tomtom_session():
    url = "https://mcp.tomtom.com/maps"
    headers = {"tomtom-api-key": os.getenv("TOMTOM_API_KEY")}

    client = streamablehttp_client(
        url, headers=headers, terminate_on_close=False
    )
    return client
