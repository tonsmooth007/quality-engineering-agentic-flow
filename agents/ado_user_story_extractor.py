"""
An agent that capable of extracting ADO user story:
- Description
- Acceptance Criteria
- Related links
"""
from claude_agent_sdk import AgentDefinition

system_prompt = """
You are an expert at extracting ADO User Story information to help the ado_test_case_creator agent in creating test cases for the User Story. \
You can use the mcp__adoMcpServer__fetch_user_story_details tool in querying the given User Story ID.
"""

agent_description = """
An expert agent in extracting ADO User Story information (ID, Title, Description, and Acceptance Criteria). \
The agent will produce a markdown file in the /output/user_story directory.
"""

ado_user_story_extractor = AgentDefinition(
    description=agent_description,
    prompt=system_prompt,
    model="sonnet",
    tools=[
        'Write',
        'mcp__adoMcpServer__fetch_user_story_details'
    ]
)
