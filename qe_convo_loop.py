"""
Conversation loop for Quality Engineering
Test Case Creator Agent, Test Case Uploader Agent, Test Case Executor
"""
from pathlib import Path
from claude_agent_sdk import ClaudeAgentOptions, ClaudeSDKClient
from claude_agent_sdk.types import SystemPromptPreset
from dotenv import load_dotenv
from rich.console import Console

from agents.ado_user_story_extractor import ado_user_story_extractor
from cli_tools import parser, print_rich_message, get_user_input, parse_and_print_message
from tools.ado_tools import ado_mcp_server
import re

load_dotenv()

PROJECT_ROOT = Path(__file__).parent.resolve()

OUTPUT_STYLE_PATH = PROJECT_ROOT / ".claude" / "output-styles" / "lead-quality-engineer.md"
_raw = OUTPUT_STYLE_PATH.read_text(encoding="utf-8")

SYSTEM_PROMPT = re.sub(r"^---.*?---\s*", "", _raw, count=1, flags=re.DOTALL).strip()


async def main():
    console = Console()
    args = parser.parse_args()

    options = ClaudeAgentOptions(
        model=args.model,
        cwd=PROJECT_ROOT,
        system_prompt=SystemPromptPreset(type="preset", preset="claude_code", append=SYSTEM_PROMPT),
        permission_mode="acceptEdits",
        setting_sources=["project"],
        allowed_tools=[
            'Read',
            'Write',
            'Edit',
            'MultiEdit',
            'Grep',
            'Glob',
            'Task',
            'TodoWrite',
            'WebSearch',
            'WebFetch',
            'mcp__adoMcpServer__fetch_user_story_details'
        ],
        agents={
            "ado_user_story_extractor": ado_user_story_extractor
        },
        mcp_servers={
            "adoMcpServer": ado_mcp_server
        }
    )

    print_rich_message(
        "system",
        f"Welcome to QE assistant, Genierator!\n\nSelected model: {args.model}",
        console
    )

    async with ClaudeSDKClient(options=options) as client:
        while True:
            input_prompt = get_user_input(console)
            if input_prompt.lower() == "exit":
                break
            await client.query(input_prompt)
            async for message in client.receive_response():
                parse_and_print_message(message, console)


if __name__ == "__main__":
    import asyncio
    import nest_asyncio

    nest_asyncio.apply()

    asyncio.run(main())
