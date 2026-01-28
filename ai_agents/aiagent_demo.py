import asyncio
import json
import os
import requests
import uuid
from requests.auth import HTTPBasicAuth
from autogen_agentchat.agents import AssistantAgent, UserProxyAgent
from autogen_agentchat.ui import Console
from autogen_core import Image
from autogen_ext.models.openai import OpenAIChatCompletionClient
from autogen_agentchat.messages import MultiModalMessage
from autogen_agentchat.conditions import MaxMessageTermination, TextMentionTermination
from autogen_agentchat.teams import RoundRobinGroupChat, SelectorGroupChat
from autogen_ext.agents.web_surfer import MultimodalWebSurfer
from autogen_ext.tools.mcp import StdioServerParams, mcp_server_tools, MCPToolAdapter
from autogen_core.tools import FunctionTool
from mcp.client.stdio import stdio_client
from mcp.client.session import ClientSession
#from autogen_ext.tools.mcp import MCPToolAdapter


os.environ[
    "OPENAI_API_KEY"] = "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"
JIRA_URL = os.environ["JIRA_URL"] = "https://wasifkazmi06.atlassian.net"
JIRA_USER_NAME = os.environ["JIRA_USER_NAME"] = "wasifkazmi06@gmail.com"
JIRA_API_TOKEN = os.environ["JIRA_API_TOKEN"] = "ATATT3xFfGF0-aqvEF7kF4SIWUo1dvlTfW1mb6aNiRlvG-KHumFB0iFtFCeePCbtCvupSOnZae2ncWCFcWiUT5kLWQKCO-jIhaY9mOQkMj0_d3Vb19hk4ivTFcjbxRuZfikWat_lFm5DX0KX0On9RcGT3Kh1DZ-TlnRSV1RALR6PO4cxy0_qa9U=8C262CC6"
JIRA_PROJECT_FILTER = os.environ["JIRA_PROJECT_FILTER"] = "AIDemo"


async def single_agent():

    model_client = OpenAIChatCompletionClient(model="gpt-4o-mini")
    assistant = AssistantAgent(name="assistant", model_client=model_client)
    await Console(assistant.run_stream(task="What is 25 * 8?"))
    await model_client.close()

async def single_multimodal_agent():

    model_client = OpenAIChatCompletionClient(model="gpt-4o-mini")
    assistant = AssistantAgent(name="assistant", model_client=model_client)
    image = Image.from_file("C:\\Users\\wasif.kazmi\\Github\\AI\\Janet.jpg")
    multimodal_message = MultiModalMessage(
        content=["What do you see in this image?", image], source="user")
    await Console(assistant.run_stream(task=multimodal_message))
    await model_client.close()

async def round_robin_group_chat_agent():

    model_client = OpenAIChatCompletionClient(model="gpt-4o-mini")
    agent1 = AssistantAgent(name="MathTeacher", model_client=model_client,
                             system_message="You are a math teacher. Explain concepts clearly and ask follow-up questions")
    agent2 = AssistantAgent(name="Student", model_client=model_client,
                             system_message="You are a curious student. Ask questions and show your thinking process")
    team = RoundRobinGroupChat(participants=[agent1, agent2],
                                termination_condition=MaxMessageTermination(max_messages=3))
    await Console(team.run_stream(task="Let's discuss what is multiplication and how it works"))
    await model_client.close()

async def human_agent():

    model_client = OpenAIChatCompletionClient(model="gpt-4o-mini")
    assistant = AssistantAgent(name="MathTutor", model_client=model_client,
                                system_message="You are helpful math tutor. Help the user solve math problems step by step. When the user says 'THANKS DONE' or similar, acknowledge and say 'LESSON COMPLETE' to end session.")
    user_proxy = UserProxyAgent(name="Student")
    team = RoundRobinGroupChat(participants=[user_proxy, assistant], termination_condition=TextMentionTermination("LESSON COMPLETE"))
    await Console(team.run_stream(task = "I need help with algebra problem"))

async def state_saved_agent():

    model_client = OpenAIChatCompletionClient(model="gpt-4o-mini")
    agent1 = AssistantAgent(name="Helper", model_client=model_client)
    agent2 = AssistantAgent(name="BackupHelper", model_client=model_client)
    await Console(agent1.run_stream(task="My favourite color is green because it reminds me of nature."))
    state = await agent1.save_state()
    with open("memory.json", "w") as f:
        json.dump(state, f, default=str)
    with open("memory.json", "r") as f:
      saved_state = json.load(f)
    await agent2.load_state(saved_state)
    await Console(agent2.run_stream(task="What is my favourite color?"))
    await model_client.close()

async def selector_group_chat_agent():

    model_client = OpenAIChatCompletionClient(model="gpt-4o-mini")
    researcher = AssistantAgent(
        "ResearcherAgent",
        model_client=model_client,
        system_message="You are a researcher. Your role is to gather information and provide research findings ONLY. Do not write articles or create content - just provide research data and facts.")
    writer = AssistantAgent(
        "WriterAgent",
        model_client=model_client,
        system_message="You are a writer. Your role is to take research information and create well-written articles. Wait for research to be provided, then write the content.")
    critic = AssistantAgent(
        "CriticAgent",
        model_client=model_client,
        system_message="You are a critic. Review written content and provide feedback. Say 'TERMINATE' when satisfied with the final result.")
    text_termination = TextMentionTermination("TERMINATE")
    max_messages_termination = MaxMessageTermination(max_messages=10)
    termination = text_termination |max_messages_termination
    team = SelectorGroupChat(participants=[critic, writer, researcher],
                       model_client=model_client, termination_condition=termination,
                       allow_repeated_speaker=True)
    await Console(team.run_stream(task ="Research on who is a better ODI batsman between Virat Kohli and Steve Smith, write an article on it, and provide critique on the article."))
    await model_client.close()

async def web_surfer_agent():

    model_client = OpenAIChatCompletionClient(model="gpt-4o-mini")
    web_agent = MultimodalWebSurfer(
        name="WebSurfer",
        model_client=model_client,
        headless= False,
        animate_actions=True)
    agent_team = RoundRobinGroupChat(participants=[web_agent], max_turns=2)
    await Console(agent_team.run_stream(task="Find the schedule of Indian cricket team till 2026 and list out the matches and venues. Save or print it as a table."))
    await web_agent.close()
    await model_client.close()

async def mcp_server_tool_agent():
    
    filesystem_server_params = StdioServerParams(command="npx",
                                                  args=[
                                                        "-y", 
                                                        "@modelcontextprotocol/server-filesystem",
                                                        "C:\\Users\\wasif.kazmi"
                                                        ],
                                                  read_timeout_seconds=60)
    model_client = OpenAIChatCompletionClient(model="gpt-4o")
    # Get tools from the workbench
    tools = await mcp_server_tools(filesystem_server_params)
    math_tutor = AssistantAgent(name="MathTutor", model_client=model_client, tools=tools,
                                    system_message="You are helpful math tutor. Help the user solve math problems step by step. You have access to file system tools. When the user says 'THANKS DONE' or similar, acknowledge and say 'LESSON COMPLETE' to end session.")
    user_proxy = UserProxyAgent(name="Student")
    team = RoundRobinGroupChat(participants=[user_proxy, math_tutor],
        termination_condition=TextMentionTermination("LESSON COMPLETE"))
    await Console(team.run_stream(task="I need help with algebra problem. Tutor, feel free to create files to help with student learning"))

    await model_client.close()

async def jira_playwright_tool_agent():

    model_client = OpenAIChatCompletionClient(model="gpt-4o")

    # ------------------------------------------------------------------
    # Jira MCP params
    # ------------------------------------------------------------------
    jira_server_params = StdioServerParams(
        command="docker",
        args=[
            "run", "-i", "--rm",
            "-e", f"JIRA_URL={os.environ['JIRA_URL']}",
            "-e", f"JIRA_USER_NAME={os.environ['JIRA_USER_NAME']}",
            "-e", f"JIRA_API_TOKEN={os.environ['JIRA_API_TOKEN']}",
            "-e", f"JIRA_PROJECT_FILTER={os.environ['JIRA_PROJECT_FILTER']}",
            "ghcr.io/sooperset/mcp-atlassian:latest",
        ],
        read_timeout_seconds=90.0,
    )

    # ------------------------------------------------------------------
    # Playwright MCP params
    # ------------------------------------------------------------------
    playwright_profile_dir = f"/tmp/playwright-mcp-{uuid.uuid4()}"

    playwright_server_params = StdioServerParams(
        command="npx",
        args=["@playwright/mcp@latest"],
        env={
            "PLAYWRIGHT_HEADLESS": "false",
            "PLAYWRIGHT_SLOWMO": "1000",
            "PLAYWRIGHT_USER_DATA_DIR": playwright_profile_dir,
        },
        read_timeout_seconds=120.0,
    )

    # ------------------------------------------------------------------
    # START MCP SESSIONS
    # ------------------------------------------------------------------
    async with stdio_client(jira_server_params) as (jira_read, jira_write), stdio_client(playwright_server_params) as (pw_read, pw_write):

        async with ClientSession(jira_read, jira_write) as jira_session, ClientSession(pw_read, pw_write) as playwright_session:

            # Handshake
            await jira_session.initialize()
            await playwright_session.initialize()

            # Fetch MCP tools
            jira_mcp_tools = await jira_session.list_tools()
            playwright_mcp_tools = await playwright_session.list_tools()

            # Adapt MCP tools for AutoGen
            jira_tools = [MCPToolAdapter(tool, jira_session) for tool in jira_mcp_tools]
            playwright_tools = [MCPToolAdapter(tool, playwright_session) for tool in playwright_mcp_tools]

            # ------------------------------------------------------------------
            # Agents
            # ------------------------------------------------------------------
            bug_analyst = AssistantAgent(
                name="BugAnalyst",
                model_client=model_client,
                tools=jira_tools,
                system_message="""
You are a Bug Analyst specializing in Jira defect analysis.

Steps:
1. Query recent bugs from AID project
2. Identify patterns
3. Produce a detailed smoke test user flow

Finish with:
HANDOFF TO AUTOMATION
"""
            )

            automation_analyst = AssistantAgent(
                name="AutomationAgent",
                model_client=model_client,
                tools=playwright_tools,
                system_message="""
You are a Playwright automation expert using MCP tools.

MANDATORY RULES:
- ALWAYS call browser_navigate before any action
- After EVERY navigation or DOM update:
  call browser_snapshot
- NEVER reuse old element refs
- If a ref fails → snapshot again

Execution:
- Headed mode
- Use browser_wait_for for stability
- Take screenshots
- Execute steps sequentially

Finish with:
TESTING COMPLETE
"""
            )

            termination = (
                TextMentionTermination("TESTING COMPLETE")
                | MaxMessageTermination(max_messages=15)
            )

            team = RoundRobinGroupChat(
                participants=[bug_analyst, automation_analyst],
                termination_condition=termination,
            )

            await Console(
                team.run_stream(
                    task=(
                        "BugAnalyst: "
                        "Fetch recent bugs from AID project and design a smoke test.\n\n"
                        "AutomationAgent: "
                        "Automate and execute the flow using Playwright MCP."
                    )
                )
            )

auth = HTTPBasicAuth(os.environ['JIRA_USER_NAME'], os.environ['JIRA_API_TOKEN'])
HEADERS = {
        "Accept": "application/json",
        "Content-Type": "application/json",
    }  

def jira_search_recent_bugs(project_key: str, max_results: int = 10):
    """
    Fetch recent bugs from Jira using JQL
    """
    jql = f'project = "{project_key}" AND issuetype = Bug ORDER BY created DESC'

    response = requests.get(
        f"{JIRA_URL}/rest/api/3/search/jql",
        headers=HEADERS,
        auth=auth,
        params={
            "jql": jql,
            "fields": [
                "key",
                "summary",
                "description",
                "status",
                "priority",
                "created"
                ],
            "maxResults": max_results,
        },
        timeout=20,
    )

    response.raise_for_status()
    return response.json()

asyncio.run(jira_playwright_tool_agent())

