
import asyncio
import os
import json

from dotenv import load_dotenv
from mcp import ClientSession
from mcp.client.streamable_http import streamablehttp_client

load_dotenv()

TOMTOM_API_KEY = os.getenv("TOMTOM_API_KEY")
TOMTOM_URL = "https://mcp.tomtom.com/maps"

async def main():

    if not TOMTOM_API_KEY:
        print("ERROR: TOMTOM_API_KEY not found in .env")
        return

    headers = {
        "tomtom-api-key": TOMTOM_API_KEY
    }

    try:
        print("\nConnecting to TomTom MCP...")

        async with streamablehttp_client(
            TOMTOM_URL,
            headers=headers,
            terminate_on_close=False
        ) as (read_stream, write_stream, get_session_id):

            async with ClientSession(read_stream, write_stream) as session:

                await session.initialize()

                print("Connected successfully!")

                # TEST 1: Get route
                print("\n1. Testing Bengaluru to Mysuru route...")

                route_arguments = {
                    "locations": [
                        {"query": "Bengaluru, Karnataka, India"},
                        {"query": "Mysuru, Karnataka, India"}
                    ],
                    "routeType": "fast",
                    "traffic": "historical",
                    "response_detail": "geometry"
                }

                route_result = await session.call_tool(
                    "tomtom-plan-route",
                    arguments=route_arguments
                )

                print("\nROUTE RESULT:")
                for item in route_result.content:
                    if hasattr(item, "text"):
                        print(item.text)

                # TEST 2: Discover EV charging stations
                print("\n2. Searching EV charging stations...")

                station_arguments = {
                    "poiCategories": ["ev charging"],
                    "where": {
                        "mode": "alongRoute",
                        "locations": [
                            {"query": "Bengaluru, Karnataka, India"},
                            {"query": "Mysuru, Karnataka, India"}
                        ]
                    },
                    "withinMeters": 5000,
                    "connectors": ["IEC62196Type2CCS"],
                    "limit": 58,
                    "response_detail": "compact"
                }

                station_result = await session.call_tool(
                    "tomtom-discover-places",
                    arguments=station_arguments
                )

                print("\nCHARGING STATION RESULT:")
                for item in station_result.content:
                    if hasattr(item, "text"):
                        print(item.text)

                print("\nTEST COMPLETED!")

    except Exception as e:
        print("\nERROR:", str(e))


if __name__ == "__main__":
    asyncio.run(main())
