import os 
import asyncio

from dotenv import load_dotenv
from langchain_mcp_adapters.client import MultiServerMCPClient

load_dotenv()

TAVILY_API_KEY=os.getenv("TAVILY_API_KEY")
AVIATION_STACK_API_KEY = os.getenv("AVIATION_API_KEY")
WEATHER_API_KEY=os.getenv("WEATHER_API_KEY")


client=MultiServerMCPClient(
    {
        "tavily":{
            "transport":"streamable_http",
            "url":f"https://mcp.tavily.com/mcp/?tavilyApiKey={TAVILY_API_KEY}"
        },
    
    
            "aviationstack": {
                "transport": "stdio",
                "command": r"C:\Users\Raghav\Documents\travel_assistant\aviationstack-mcp\.venv\Scripts\python.exe",
                    "args":[
                        "-m",
                    "aviationstack_mcp",
                    "mcp",
                    "run",
                ],
                "env": {
                    "AVIATION_STACK_API_KEY": AVIATION_STACK_API_KEY
                },
            },
        
        
            "weather": {
                    "transport": "stdio",
                    "command": r"C:\Users\Raghav\Documents\travel_assistant\.venv\Scripts\python.exe",
                    "args": [
                        r"C:\Users\Raghav\Documents\travel_assistant\custom_weather_mcp.py"
                    ],
                    "env": {
                        "WEATHER_API_KEY": WEATHER_API_KEY
                    }
                
        }
    }
    
)

search_tool=None
aviation_tools={}


# initialize mcp
async def initialize_mcp():
    global search_tool
    global aviation_tools
    if search_tool is not None and aviation_tools:
        return 

    tools =await client.get_tools()

    search_tool=next(
            tool
            for tool in tools
             if tool.name=="tavily_search"
        )

    aviation_tools={
        tool.name:tool
        for tool in tools
        if tool.name!="tavily_search"
    }

    
# invoking func for tavily
async def tavily_mcp_search(query:str):
    await initialize_mcp()

    result=await search_tool.ainvoke(
        {
            "query":query
        }
    )
    return result


#invoking func for aviation 
async def aviation_mcp_call(
        tool_name:str,
        tool_args:dict=None
):
    tools=await client.get_tools()

    tool=next(
        t for t in tools
        if t.name==tool_name
    )

    result=await tool.ainvoke(
        tool_args or {}

    )

    return result


# airports data
async def get_airports():
    await initialize_mcp()

    tool=aviation_tools.get("list_airports")

    if not tool:
        return "Airport tool not available"

    result=await tool.ainvoke({})

    return result


# airlines data
async def get_airlines():
    await initialize_mcp()

    tool=aviation_tools.get("list_airlines")

    if not tool:
        return "Aviation tool not available"

    result=await tool.ainvoke({})

    return result

weather_tool=None
forecast_tool=None

#initialize weather tool

async def initialize_weather_tools():
     global weather_tool, forecast_tool

     if weather_tool is not None:
         return 

     tools=await client.get_tools()

     weather_tool=next(
         t for t in tools
         if t.name=="get_current_weather"
     )

     forecast_tool=next(
         t for t in tools
         if t.name=="get_forecast"
     )

# weather_mcp_search

async def weather_mcp_search(city:str):
    await initialize_weather_tools()

    return await weather_tool.ainvoke(
        {
            "city":city
        }
    )

#  weather forecast search
async def forecast_mcp_search(city:str):
    await initialize_weather_tools()

    return await forecast_tool.ainvoke(
        {
            "city": city
        }
    )

from langchain_groq import ChatGroq

llm=ChatGroq(
     model="llama-3.3-70b-versatile"
)

###################################
# Destination Extractor
###################################

def extract_destination(query:str):
    prompt=f"""
    Extract only the destination city or country
    Query:
    {query}
    Return only destination name.
    """

    response=llm.invoke(prompt)

    return response.content.strip()