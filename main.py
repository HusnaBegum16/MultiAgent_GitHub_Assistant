
import asyncio

from langchain_ollama import ChatOllama
from langchain_mcp_adapters.client import MultiServerMCPClient
from langgraph.prebuilt import create_react_agent


MODEL = "qwen2.5:7b"


async def main():

    client = MultiServerMCPClient(
        {
            "memory": {
                "transport": "stdio",
                "command": "python",
                "args": ["memory_server.py"]
            }
        }
    )

    tools = await client.get_tools()

    print("\nConnected MCP tools:")
    for tool in tools:
        print("-", tool.name)

    llm = ChatOllama(
        model=MODEL,
        temperature=0
    )

    agent = create_react_agent(
        model=llm,
        tools=tools
    )

    # Find the MCP tool for retrieving all stored memories
    get_memory_tool = next(
        (
            tool for tool in tools
            if tool.name.endswith("get_all_memories")
        ),
        None
    )

    if get_memory_tool is None:
        print("ERROR: get_all_memories MCP tool not found.")
        return

    print("\n" + "=" * 50)
    print("MCP PERSONAL MEMORY CHATBOT")
    print("=" * 50)
    print("Type exit to close the chatbot.")

    while True:

        user_input = input("\nYou: ").strip()

        if user_input.lower() in ["exit", "quit"]:
            print("AI: Goodbye!")
            break

        if not user_input:
            continue

        try:

            # Retrieve persistent memory directly from MCP
            memories = await get_memory_tool.ainvoke({})

            memory_text = "\n".join(
                str(item) for item in memories
            )

            system_prompt = f"""
You are a personal AI assistant with persistent memory.

STORED MEMORIES FROM YOUR DATABASE:
{memory_text if memory_text else "No memories stored."}

RULES:

1. Always use the stored memories above when answering
   questions about the user.

2. If the user tells you their name, save it using
   the save_memory MCP tool.

3. If the user provides a personal fact and asks you
   to remember it, save it using the save_memory tool.

4. When the user asks you to remember something,
   use the MCP memory tool.

5. Never invent personal information.

6. If the name is present in stored memories,
   answer using that information.

7. Be friendly and conversational.
"""

            result = await agent.ainvoke(
                {
                    "messages": [
                        {
                            "role": "system",
                            "content": system_prompt
                        },
                        {
                            "role": "user",
                            "content": user_input
                        }
                    ]
                }
            )

            print("\nAI:", result["messages"][-1].content)

        except Exception as e:
            print("\nERROR:", e)


if __name__ == "__main__":
    asyncio.run(main())
