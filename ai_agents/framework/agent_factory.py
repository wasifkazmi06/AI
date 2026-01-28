from autogen_agentchat.agents import AssistantAgent
from ai_agents.framework.mcp_config import McpConfig


class AgentFactory:

    def __init__(self, model_client):
        self.model_client = model_client
        self.mcp_config = McpConfig()
        
    def database_agent(self, system_message):

        database_agent = AssistantAgent( name="DatabaseAgent", model_client=self.model_client,
                                      workbench=self.mcp_config.get_mysql_workbench(),
                                      system_message=(system_message))
        return database_agent
    
    def rest_api_agent(self, system_message):

        rest_api_agent = AssistantAgent( name="RestAPIAgent", model_client=self.model_client,
                                      workbench=[self.mcp_config.get_rest_api_workbench(), 
                                                 self.mcp_config.get_file_system_workbench()],
                                      system_message=system_message)
        return rest_api_agent
    
    def excel_agent(self, system_message):

        excel_agent = AssistantAgent( name="ExcelAgent", model_client=self.model_client,
                                      workbench=[self.mcp_config.get_excel_workbench(), 
                                                 self.mcp_config.get_file_system_workbench()],
                                      system_message=system_message)
        return excel_agent
    
    def file_system_agent(self, system_message):

        file_system_agent = AssistantAgent( name="FileSystemAgent", model_client=self.model_client,
                                      workbench=self.mcp_config.get_file_system_workbench(),
                                      system_message=system_message)
        return file_system_agent