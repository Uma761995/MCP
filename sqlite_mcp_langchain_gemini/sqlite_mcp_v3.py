import asyncio
import os
from dotenv import load_dotenv
from mcp import ClientSession, StdioServerParameters
from mcp.client.stdio import stdio_client
from langchain_mcp_adapters.tools import load_mcp_tools
from langchain.agents import create_agent
from langchain_google_genai import ChatGoogleGenerativeAI


load_dotenv('C:/Hope AI Course/1.Technical Course/23.MCP/MCP hands on/sqlite_mcp_langchain_gemini/.env')
print ("Environment variables loaded from .env file")

# Initialize model and server parameters
model = ChatGoogleGenerativeAI(model="gemini-3.8-flash", api_key=os.environ["GOOGLE_API_KEY"])
server_params = StdioServerParameters(
    command="uv",
    args=[
        "--directory", 
        "C:/Hope AI Course/1.Technical Course/23.MCP/MCP hands on/server/servers-archived/src/sqlite",
        "run", 
        "mcp-server-sqlite",
        "--db-path",
        "C:/Hope AI Course/1.Technical Course/23.MCP/MCP hands on/sqlite_mcp_langchain_gemini/database.db",
    ],
)

async def process_query(agent, query):
    response = await agent.ainvoke({
    "messages": [
        {"role": "user", "content": query}]})

    return response["messages"][-1].content

async def main():
    async with stdio_client(server_params) as (read, write):
        async with ClientSession(read, write) as session:
            await session.initialize()
            tools = await load_mcp_tools(session)
            agent = create_agent(model, tools)
            
            print("SQLite Database Assistant (type 'exit' to quit)")
            
            while True:
                query = input("\nEnter your query: ").strip()
                if query.lower() == 'exit':
                    break
                if not query:
                    continue
                    
                print("\nProcessing...\n")
                response = await process_query(agent, query)
                if isinstance(response, list):
                    for item in response:
                        if item.get("type") == "text":
                            print("\nAnswer:", item["text"])
                

if __name__ == "__main__":
    asyncio.run(main())