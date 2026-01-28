import asyncio

from autogen_ext.models.openai import OpenAIChatCompletionClient
from ai_agents.framework.agent_factory import AgentFactory
from autogen_agentchat.teams import RoundRobinGroupChat
from autogen_agentchat.conditions import MaxMessageTermination, TextMentionTermination
from autogen_agentchat.ui import Console

async def main():
    model_client = OpenAIChatCompletionClient( model="gpt-4o" )
    factory = AgentFactory(model_client)
    database_agent = factory.database_agent(system_message="You are a database expert specializing in SQL queries.")
    
    api_agent = factory.rest_api_agent(system_message="You are an expert in REST APIs and data retrieval.")
    
    excel_agent = factory.excel_agent(system_message="You are an expert in Excel operations and data analysis.")
    
    file_system_agent = factory.file_system_agent(system_message="You are an expert in file system operations.")
    
    termination_conditions = MaxMessageTermination(max_messages=20) | TextMentionTermination(mention="TASK_COMPLETED")
    
    team = RoundRobinGroupChat(
        participants=[database_agent, api_agent, excel_agent, file_system_agent], termination_condition=termination_conditions)
    
    task_result = await Console(team.run_stream(task=""))
    await model_client.close()
    
    
asyncio.run(main())