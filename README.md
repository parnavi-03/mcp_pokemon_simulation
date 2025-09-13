# Pokémon Battle Simulation -  MCP Server


## Description
This project implements a Pokémon Battle Simulation server using the Model Context Protocol (MCP), bridging AI models with comprehensive Pokémon knowledge and battle mechanics. The server exposes two main components:
1. Pokémon Data Resource: Provides AI models with detailed Pokémon information including base stats, types, abilities, available moves, and evolution data. This allows LLMs to "understand" the Pokémon universe in a structured way.

2. Battle Simulation Tool: Enables AI models to simulate battles between any two Pokémon. It implements core battle mechanics, including type effectiveness, damage calculations, turn order, and status effects, while generating detailed battle logs and determining the winner.

This MCP server acts as a bridge between AI and the Pokémon world, allowing LLMs or other intelligent agents to query Pokémon data and perform realistic battle simulations. The project is designed with clear documentation and examples, making it easy for others to set up, run, and interact with the server.


## Project Files

* **`server.py`**: The main MCP server that exposes resources and tools. It handles requests for Pokémon data and battle simulations.
* **`battle_simulation.py`**: Contains the core logic for the Pokémon battle simulation. It calculates damage, applies type advantages, and determines the winner of a battle.
* **`cli_battle.py`**: A command-line interface (CLI) for manually running Pokémon battles. It's a simple tool to test the `battle_simulation.py` module directly.
* **`requirements.txt`**: Lists all the necessary Python dependencies for the project. Users must install these to run the server and clients.
* **`README.md`**: Provides documentation and usage instructions for the entire project.
* **`test_battle.py`**: A test script for the `battle_simulation.py` module. It verifies that the battle logic works correctly.
* **`test_client.py`**: A client script that demonstrates how to access the MCP server's resources programmatically. This is useful for testing the server's functionality from a client's perspective.
* **`test_resource.py`**: An additional client script that tests the custom HTTP route for fetching Pokémon data, separate from the MCP protocol.

## Project Setup & Installation
1. Download the Project
   - Unzip the submitted folder `mcp_pokemon_simulation.zip` to a local directory.

2. Create a Virtual Environment (optional but recommended)
   ```bash
   python -m venv venv 
   ```

3. Activate it:
  - Windows:
    ```bash
    venv\Scripts\activate
    ```
  - Linux/Mac:
    ```bash
    source venv/bin/activate
    ```
4. Install Dependencies:
  ```bash
  pip install -r requirements.txt
  ```


5. Run the MCP Server:
  ```bash
  python server.py
  ```

**Querying the Pokémon Data Resource** : You can access Pokémon information in two ways: via HTTP GET requests or using an MCP-compatible client.

* Using a Web Browser or HTTP GET
Append the Pokémon name to the URL. For example:

**Pikachu:**
http://127.0.0.1:5000/pokemon-data/pikachu

**Charizard:**
http://127.0.0.1:5000/pokemon-data/charizard

This returns a JSON object with details like:
```json
{
  "name": "Pikachu",
  "base_stats": {
    "hp": 35,
    "attack": 55,
    "defense": 40,
    "special-attack": 50,
    "special-defense": 50,
    "speed": 90
  },
  "types": ["electric"],
  "abilities": ["static", "lightning-rod"],
  "moves": [
    {
      "name": "Thunder Shock",
      "power": 40,
      "accuracy": 100,
      "type": "electric",
      "damage_class": "special",
      "pp": 30,
      "effect": "May paralyze opponent."
    }
  ],
  "total_moves": 25,
  "evolution_chain": ["Pichu", "Pikachu", "Raichu"]
}
```
* Using an MCP Client (for LLMs)

LLMs or other MCP-compatible clients can fetch Pokémon data programmatically:

Or using an MCP client:

```python
import asyncio
from fastmcp.client import Client
async def main():
    try:
        async with Client("http://127.0.0.1:5000/mcp") as client:
            pikachu_data = await client.read_resource("mcp://pokemon-battle-simulator/pokemon-data/pikachu")
            print(pikachu_data)
    except Exception as e:
        print(f"Error: {e}")

if __name__ == "__main__":
    asyncio.run(main())
```

This above section demonstrates how to use an MCP client to programmatically fetch Pokémon data. While this code is not what an AI model runs directly, it shows the underlying logic an LLM-enabled application uses.

**How an LLM Accesses the Data**
1. Server as a Tool: The LLM's system is told about server's capabilities, such as the pokemon-data resource.
2. LLM Decides to Use a Tool: When a user asks a question like, "Tell me about Pikachu," the LLM recognizes that it needs external data. It decides to use the pokemon-data tool and generates a command.
3. The Application Runs the Code: An application hosting the LLM translates the LLM's command into a client request, similar to the Python code above. It connects to the server and retrieves the data.
4. LLM Gets the Result: The application gives the fetched data back to the LLM, which then uses it to formulate a natural-language response for the user.

Thus, server.py defines the tool, and the client script you wrote is the blueprint for how an application uses that tool to get data for an LLM."
This allows AI models to access Pokémon details for tasks like battle simulations, strategy analysis, or building Pokémon knowledge bases.


6. Run Example Battles
   ```bash
   python cli_battle.py
   ```
Enter Pokémon names when prompted to simulate a battle.

## How to Use All Three Test Files
The three test files (`test_battle.py` , `test_client.py`, `test_resource.py`) work together to help verify that the server is running correctly and that its resources are accessible via different methods. 
Here are the steps to use them effectively:

1. Step 1: Start the Server
First, ensure that MCP server is running. All three test files rely on the server being active to make their requests. Open a terminal and run server.py file. Keep this terminal open and running in the background.

  ```bash
  python server.py
  ```
2. Step 2: Test the HTTP Route
Open a new terminal and run test_resource.py. This file directly accesses the custom HTTP endpoint you created (/pokemon-data/{name}). It's a quick way to confirm that the API is responding to standard web requests.

  ```bash
  python test_resource.py
  ```
You should see output for Pikachu, Charizard, and an error for an unknown Pokémon, confirming the standard HTTP route is working.

3. Step 3: Test the MCP Client
In the same or a third terminal, run test_client.py. This script checks if the MCP-specific resource (mcp://pokemon-battle-simulator/...) is correctly registered and accessible through the fastmcp protocol. This is the crucial test for confirming that LLMs can access your resources.

  ```bash
  python test_client.py
  ```
A successful run will display the JSON data for Pikachu, proving the MCP client can communicate with your server.

**For testing the battle :**
The test_battle.py file is a crucial part of thw project as it ensures the core logic for simulating battles is working correctly, independent of the server or client. It directly tests the battle_simulation.py module.
  ```bash
  python test_battle.py
  ```



## DELIVERABLES 
**Part 1 : Pokémon Data Resource**

1. Code for the MCP server with the Pokémon data resource

The MCP server provides a Pokémon data resource that fetches details such as base stats, types, abilities, moves, and evolution chain. 
This code can be found in `server.py` of this project. The server provides Pokémon data via HTTP endpoints compatible with the MCP protocol.

### Key Snippets
```python
@mcp.resource("pokemon-data/{name}")
async def get_pokemon_data(name: str):
    return await fetch_pokemon_data(name)
```
```python
@mcp.custom_route("/pokemon-data/{name}", methods=["GET"])
async def get_pokemon_data_http(request: Request):
    name = request.path_params.get("name")
    data = await fetch_pokemon_data(name)
    return JSONResponse(data)
```

2. Documentation on how your resource exposes Pokémon data 

# Documentation
The server provides Pokémon data through a specific web address (called an endpoint). This endpoint is designed to be easily understood by other programs, including AI models.
To get data for a specific Pokémon, you simply add its name to the end of the URL.

**Endpoint Details**
URL: http://127.0.0.1:5000/mcp/pokemon-data/{name}

**What it does:** Replaces {name} with the Pokémon's name to get its details.

**What it returns:** A JSON object containing all the Pokémon's data.

**Data You Can Get:** The JSON data returned for each Pokémon includes important information like:

- name: The Pokémon's name.
- base_stats: The Pokémon's health, attack, defense, and speed stats.
- types: The Pokémon's type (e.g., "electric", "fire").
- abilities: The special abilities a Pokémon can have.
- moves: A list of all the moves the Pokémon can learn.
- evolution_chain: The Pokémon's evolution line (e.g., ["Pichu", "Pikachu", "Raichu"]).

This structured data makes it simple for an AI to access and understand Pokémon information for tasks like battle simulations or building a knowledge base.

Explanation:

- @mcp.resource("pokemon-data/{name}") tells the MCP server to create a resource (endpoint) that can be called with a Pokémon name.
- get_pokemon_data runs whenever someone requests this resource.
- fetch_pokemon_data(name) fetches all Pokémon info (stats, moves, evolution, etc.).
- async/await means the server can do other tasks while waiting for the data.

 - @mcp.custom_route("/pokemon-data/{name}", methods=["GET"]) 
   * This creates a web URL route that anyone can visit in their browser or use with tools like Postman.
   * Example: visiting http://127.0.0.1:5000/pokemon-data/pikachu will trigger this function.

- request.path_params.get("name")
  * This line extracts the Pokémon name from the URL.
  * If the URL is /pokemon-data/pikachu, it gets "pikachu".

- data = await fetch_pokemon_data(name)
  * Calls the function that fetches all Pokémon details (stats, moves, evolution, etc.) from the API.
  * await makes it asynchronous, so the server can handle other requests while waiting for the data.

- return JSONResponse(data)
  * Sends the Pokémon information back to the user in JSON format, which is easy for computers and web tools to read.

- @mcp.custom_route(...) allows testing this resource via HTTP (browser or Postman) and returns JSON.

3. Examples of how an LLM would query your resource 

## Examples - LLM querying the resource 

An LLM cannot directly type commands into the server’s terminal. Instead, it uses predefined tools to interact with the server’s functionalities. These tools are like special functions that the LLM has access to.

Our MCP server provides two main tools:
* Pokémon Data Tool(`pokemon-data`)
* Battle Simulator Tool (`battle-simulator`)

1. The Pokémon Data Tool : The LLM can use this tool to get specific details about a Pokémon.

**Example:** When a user asks “What are Pikachu’s stats?”, the LLM recognizes that it needs data and calls this tool.

Here’s a sample client (LLM’s side) code snippet:

```python
import asyncio
from fastmcp.client import Client

async def get_pikachu_data():
    async with Client("http://127.0.0.1:5000/mcp") as client:
        pikachu_data = await client.read_resource("mcp://pokemon-battle-simulator/pokemon-data/pikachu")
        print(pikachu_data)

asyncio.run(get_pikachu_data())
```
Expected Response :
```json
{
  "name": "Pikachu",
  "types": ["Electric"],
  "base_stats": {"hp": 35, "attack": 55, "defense": 40},
  "abilities": ["Static", "Lightning Rod"],
  "evolution_chain": ["Pichu", "Pikachu", "Raichu"]
}
```
2. The Battle Simulator Tool : This tool allows the LLM to simulate battles. 

My code uses an `@mcp.prompt` to guide the LLM on how to call the battle simulator based on natural language queries.

**Example:** A user asks “Simulate a battle between Bulbasaur and Squirtle.”

The LLM checks its instructions (@mcp.prompt) and sees this query matches a battle request.

It then generates the correct tool call:
```json
{
  "type": "tool_call",
  "tool": "battle-simulator",
  "arguments": {
    "pokemon1": "bulbasaur",
    "pokemon2": "squirtle"
  }
}
```

The server runs the battle simulation and sends the result back.

Expected Response :
```json
{
  "winner": "Bulbasaur",
  "battle_log": [
    "Bulbasaur used Vine Whip. It's super effective!",
    "Squirtle used Tackle. It's not very effective.",
    "Bulbasaur wins the battle!"
  ]
}
```

This process allows the LLM to:
- Understand when to fetch structured Pokémon data.
- Automatically simulate complex battles.
- Handle user queries in natural language, without having to hardcode every possible request.
In short, the LLM doesn’t “guess” — it knows exactly which tool to use and how to call it.

**Part 2 : Code for the battle simulation tool following MCP's tool specification**

The **Battle Simulation Tool** (`battle-simulator`) in this project is implemented following the MCP’s `@mcp.tool` specification.  
This allows the LLM to call the tool in a structured way whenever it needs to simulate a battle between two Pokémon.  

### Implementation in `server.py`

```python
@mcp.tool(name="battle-simulator")
def battle_simulator_tool(pokemon1: str, pokemon2: str):
    logging.info(f"Simulating battle between {pokemon1} and {pokemon2}")
    return simulate_battle(pokemon1, pokemon2)
```

**Important pointers**
- The decorator @mcp.tool registers this function as an MCP tool named "battle-simulator".
- The tool takes two input parameters:
  - pokemon1: Name of the first Pokémon
  - pokemon2: Name of the second Pokémon

- Internally, it calls the **simulate_battle** function which contains the actual battle logic.
- The tool returns a JSON response that includes:
  - The winner of the battle
  - A detailed battle_log describing the moves

The **battle_simulation.py** module implements the Pokémon battle logic that integrates with the MCP server.
This file contains the mechanics such as damage calculation, move selection, status effects, and evolution chain parsing.
It follows the tool specification of MCP by exposing well-structured functions that can be invoked as tools (example: simulate_battle).

**Key Features Implemented**

1. Pokémon Data Fetching
  * Uses PokéAPI endpoints (/pokemon, /pokemon-species, /move, /type) via httpx.
  * Data is cached using functools.lru_cache for efficiency.
  * Fetches Pokémon stats, types, moves, and also parses evolution chains.

2. Move Data & Selection
  * Supports fetching move details (power, accuracy, type, damage class).
  * Implements signature status moves (like Will-O-Wisp, Poison Jab, Thunder Wave) for specific Pokémon.
  * Fallback to default move (Tackle) if no moves are available.
  * Move selection logic prioritizes signature moves, otherwise random choice.

3. Damage Calculation
  * Considers: Attack vs Defense (Physical) and Sp. Atk vs Sp. Def (Special)
  * Applies Same Type Attack Bonus (STAB).
  * Accounts for type effectiveness multipliers (super effective, not effective, immune).
  * Adds critical hits and random damage variation.

4. Status Effects
  * Handles Paralysis, Burn, Poison with:
    * Application chances
    * Damage-over-time (burn/poison)
    * Speed reduction (paralysis)
    * Status expiration after turns

5. Turn Order & Speed
  * Turn order decided by effective speed.
  * Paralysis reduces speed by half.

6. Battle Simulation
   * Logs all moves, damage dealt, critical hits, effectiveness messages.
   * Applies status effects and end-of-turn damage.
   * Ends battle when one Pokémon faints, declaring a winner.


## Conclusion
This project demonstrates how the Model Context Protocol (MCP) can be used to bridge AI models with external structured data and simulation tools. By exposing both a **Pokémon data resource** and a **battle simulator tool**, it shows how LLMs can seamlessly query structured knowledge and trigger simulations based on natural language queries.
