from autogen_ext.tools.mcp import StdioServerParams, McpWorkbench

class McpConfig:
    
    @staticmethod
    def get_mysql_workbench():
        my_sql_server_params = StdioServerParams(
                                    command= "uvx",
                                    args = [
                                        "--from",
                                        "mysql-mcp-server",
                                        "mysql_mcp_server"
                                    ],
                                    env = {
                                        "MYSQL_HOST": "localhost",
                                        "MYSQL_PORT": "3306",
                                        "MYSQL_USER": "root",
                                        "MYSQL_PASSWORD": "root@Q01",
                                        "MYSQL_DATABASE": "rahulshettyacademy"
                                    }
                                )
        return McpWorkbench(server_params=my_sql_server_params)
    
    @staticmethod
    def get_rest_api_workbench():
        rest_api_server_params = StdioServerParams(
                                    command= "npx",
                                    args = [
                                        "-y",
                                        "dkmaker-mcp-rest-api"
                                        ],
                                    env = {
                                        "REST_BASE_URL": "https://rahulshettyacademy.com",
                                        "HEADER_Accept": "application/json"
                                        }
                                    )
        return McpWorkbench(server_params=rest_api_server_params)
    
    @staticmethod
    def get_excel_workbench():
        excel_server_params = StdioServerParams(
                                    command= "npx",
                                    args = [
                                        "--yes",
                                        "@negokaz/excel-mcp-server"
                                    ],
                                    env = {
                                        "EXCEL_MCP_PAGING_CELLS_LIMIT": "4000"
                                    }
                                )
        return McpWorkbench(server_params=excel_server_params)
    
    @staticmethod
    def get_file_system_workbench():
        file_system_server_params = StdioServerParams(
                                    command= "npx",
                                    args = [
                                        "-y",
                                        "@modelcontextprotocol/server-filesystem",
                                        "/Users/qualibar/Documents/Workspace/AI"
                                    ],
                                    read_timeout_seconds=60
                                )
        return McpWorkbench(server_params=file_system_server_params)