import asyncio
import os

from autogen_ext.models.openai import OpenAIChatCompletionClient
from ai_agents.framework.agent_factory import AgentFactory
from autogen_agentchat.teams import RoundRobinGroupChat
from autogen_agentchat.conditions import MaxMessageTermination, TextMentionTermination
from autogen_agentchat.ui import Console

os.environ[
    "OPENAI_API_KEY"] = "dummy_key_for_testing_purposes_only_replace_with_real_key"

async def main():
    model_client = OpenAIChatCompletionClient( model="gpt-4o" )
    factory = AgentFactory(model_client)
    database_agent = factory.database_agent(system_message=("""
                                                            You are a database expert specializing in SQL queries.
                                                            
                                                            Your tasks:
                                                                1. Connect to the MYSQL database 'rahulshettyacademy'.
                                                                2. Query the table 'RegistrationDetails' to get a random record.
                                                                3. Query the table 'UserNames' to get addiitional user data.
                                                                4. Combine the data from both tables to create complete registration information.
                                                                5. Ensure the email is unique by adding a random number/s before '@' if necessary.
                                                                6. Prepare all the registration data in a structured format so that another agent can understand.
                                                                7. When read, write: "DATABASE_DATA_READY" - APIagent should proceed to the next step.
                                                            """))
    
    api_agent = factory.rest_api_agent(system_message=("""
                                                       You are an API testing specialist with access to both REST API tools and filesystem.
                                                       
                                                       Your tasks:
                                                            1. FIRST: Extract the EXACT registration data from the DATABASE agent's message.
                                                            2. ONLY read the Postman collection 'EcomProjectE2Eflow.postman_collection.json' to understand the API contracts, ignore any other collections that might be present.
                                                            3. Construct the API request based on the sample requests in the Postman collection. Make sure the request contains all the fields as specified in the collection. The values in the fields will come from the DATABASE agent's data.
                                                            4.Ensure with the following constraints for the following fields:
                                                                3a. Email should be unique - if not, modify it by adding a random number/s before '@'.
                                                                3b. Password should be at least 8 characters long, with uppercase, lowercase, numbers, and special characters.
                                                                3c. Mobile number should be 10 digits long and in the format '9876543210'.
                                                            4. Once JSON body is constructed as per the above rules, make the register API call with the constructed body.
                                                            5. If there are failures due to data issues (like duplicate email, incorrect password format etc), modify the data accordingly and retry the registration up to 3 times.
                                                            6. If registration is successful, proceed with login API call using the registered email and password.
                                                            7. Report and log in console the actual API responses for all API calls made.
                                                            
                                                            CRITICAL: You must use the exact data provided by the DATABASE agent to construct the API request bodies, not the sample data in the Postman collection.
                                                            
                                                            Base URL: 'https://rahulshettyacademy.com'
                                                            Content-Type for all requests: 'application/json'
                                                        
                                                            When done with all API calls, write: 'API_TESTING_COMPLETED' - ExcelAgent should proceed to the next step. Include the final login status(success/failure) in you response.
                                                            """))
    
    excel_agent = factory.excel_agent(system_message=("""
                                                      You are an Excel data management expert. Only procced when APIAgent has completed its task and mentioned 'API_TESTING_COMPLETED'.
                                                      
                                                      Your tasks:
                                                          1. Wait for the APIAgent to complete with 'API_TESTING_COMPLETED' message.
                                                          2. Extract the registration data from DATABASE agent's message.
                                                          3. Check APIAgent's response for the final login status (success/failure).
                                                          4. Only save data is login was successful.
                                                          5. Create a new or open an Excel file named 'Ecom_Automation_Results.xlsx' in the location '/Users/qualibar/Documents/Workspace/AI/ai_agents/result'. If there is data already present, append to it by adding a new row and a time stamp to distinguish between multiple executions.
                                                          6. Add the registration data with current timestamp in a new row in the Excel file.
                                                          7. Save and verify the data is correctly written.
                                                          
                                                          CRITICAL: Only save the data if APIAgent's login was successful.
                                                          
                                                          When done writing to Excel, write: 'EXCEL_RESULT_LOGGED' to signal all tasks are done.
                                                      """))
    
    file_system_agent = factory.file_system_agent(system_message=("""
                                                                  You are a file system operations expert. 
                                                                  
                                                                  Your tasks:
                                                                        1. Support all other agents to read/write files as needed.
                                                                        2. Ensure file paths and operations are correctly handled.
                                                                        
                                                                    When all tasks are completed by other agents, write: 'TASK_COMPLETED' to signal the end of the workflow.
                                                                  """))
    
    termination_conditions = MaxMessageTermination(max_messages=20) | TextMentionTermination("TASK_COMPLETED")
    
    team = RoundRobinGroupChat(
        participants=[database_agent, api_agent, excel_agent, file_system_agent], termination_condition=termination_conditions)
    
    task_result = await Console(team.run_stream(task="Execute the user registration process sequentially.\n\n"
                                                
                                                "STEP 1: DatabaseAgent connects to the database, fetches and prepares registration data.\n"
                                                "STEP 2: APIAgent uses that data to perform registration and login API calls, reporting the results.\n"
                                                "STEP 3: ExcelAgent logs successful registration data into an Excel file.\n"
                                                
                                                "IMPORTANT: 1. Each agent should complete their work completely before the next agent starts.\n 2. Pass the data clearly between agents as per instructions or specified format.\n 3. Filesystem agent to support other agent as in when required.\n\n"
                                                ))
    await model_client.close()
    
    
asyncio.run(main())