from typing import Any
import base64
import json
import aiohttp
import os
from claude_agent_sdk import tool, create_sdk_mcp_server

# ----------------------------
# 0. Global configuration for Headers, ADO PAT, and Proxy
# ----------------------------
pat = os.environ.get('AZURE_DEVOPS_PAT')
if not pat:
    raise ValueError("AZURE_DEVOPS_PAT environment variable is not set.")
proxies = {
    'http': os.environ.get('HTTP_PROXY'),
    'https': os.environ.get('HTTPS_PROXY')
}
proxies = {k: v for k, v in proxies.items() if v}

token_str = f":{pat}"
b64_token = base64.b64encode(token_str.encode()).decode()
headers = {
    "Content-Type": "application/json",
    "Authorization": f"Basic {b64_token}"
}


# ----------------------------
# 1. Define a custom tool
# ----------------------------
@tool("fetch_user_story_details",
      "Fetch the details of the User Story based on the given ADO Org, Project, Work Item ID",
      {"org": str, "project": str, "workItemId": str})
async def fetch_user_story_details(args: dict[str, Any]) -> dict[str, Any]:
    url = f"https://dev.azure.com/{args['org']}/{args['project']}/_apis/wit/workitems/{args['workItemId']}?api-version=7.0"
    proxy = proxies.get('https') or proxies.get('http') or None
    try:
        async with aiohttp.ClientSession() as session:
            async with session.get(url, headers=headers, proxy=proxy) as response:
                response.raise_for_status()
                data = await response.json()
                return {"content": [{"type": "text", "text": json.dumps(data, indent=2)}]}
    except aiohttp.ClientResponseError as e:
        return {"content": [{"type": "text", "text": f"ADO API error: {e.status} {e.message}"}], "is_error": True}
    except aiohttp.ClientError as e:
        return {"content": [{"type": "text", "text": f"Connection error: {str(e)}"}], "is_error": True}
    except Exception as e:
        return {"content": [{"type": "text", "text": f"Unexpected error: {str(e)}"}], "is_error": True}


# ----------------------------
# 2. Create an SDK MCP server with the custom tool
# ----------------------------
ado_mcp_server = create_sdk_mcp_server(
    name="adoMcpServer",
    version="1.0.0",
    tools=[fetch_user_story_details]
)
