import asyncio
from fastmcp.client import Client

async def main():
    try:
        async with Client("http://127.0.0.1:5000/mcp") as client:
            uri = "mcp://pokemon-battle-simulator/pokemon-data/pikachu"
            pikachu_data = await client.read_resource(uri)
            
            print("✅ Successfully fetched Pokémon data for Pikachu!")
            print(pikachu_data)

    except Exception as e:
        print(f"❌ An error occurred while running the MCP client: {e}")
        print("Please ensure your MCP server is running on http://127.0.0.1:5000.")

if __name__ == "__main__":
    asyncio.run(main())