import logging
from fastmcp import FastMCP
import httpx
from async_lru import alru_cache
from battle_simulation import simulate_battle
from starlette.requests import Request
from starlette.responses import JSONResponse

logging.basicConfig(level=logging.INFO)

# Initialize MCP server
mcp = FastMCP(name="pokemon-battle-simulator")


# Async cached fetch

@alru_cache(maxsize=512)
async def fetch_json_cached(url: str):
    try:
        async with httpx.AsyncClient(timeout=15.0) as session:
            resp = await session.get(url)
            resp.raise_for_status()
            return resp.json()
    except Exception:
        return None


# Evolution chain

def parse_evolution_chain(chain_node):
    names = []
    if not chain_node:
        return names
    species_name = chain_node.get('species', {}).get('name')
    if species_name:
        names.append(species_name.capitalize())
    for evo in chain_node.get('evolves_to', []):
        names.extend(parse_evolution_chain(evo))
    return names


# Helper function for Pokémon data

async def fetch_pokemon_data(name: str):
    base_url = "https://pokeapi.co/api/v2/pokemon/"
    species_url = "https://pokeapi.co/api/v2/pokemon-species/"
    move_url = "https://pokeapi.co/api/v2/move/"

    logging.info(f"Fetching data for Pokémon: {name}")

    try:
        pokemon_json = await fetch_json_cached(f"{base_url}{name.lower()}")
        if not pokemon_json:
            return {"error": f"Could not fetch Pokémon data for '{name}'."}

        stats = {s['stat']['name']: s['base_stat'] for s in pokemon_json.get('stats', [])}
        types = [t['type']['name'] for t in pokemon_json.get('types', [])]
        abilities = [a['ability']['name'] for a in pokemon_json.get('abilities', [])]

        moves = []
        for m in pokemon_json.get('moves', [])[:10]:
            mv_name = m['move']['name']
            mv_json = await fetch_json_cached(f"{move_url}{mv_name}")
            if not mv_json:
                continue
            effect = None
            for ent in mv_json.get('effect_entries', []):
                if ent.get('language', {}).get('name') == 'en':
                    effect = ent.get('short_effect') or ent.get('effect')
                    break

            moves.append({
                "name": mv_json.get('name'),
                "power": mv_json.get('power'),
                "accuracy": mv_json.get('accuracy'),
                "type": mv_json.get('type', {}).get('name'),
                "damage_class": mv_json.get('damage_class', {}).get('name'),
                "pp": mv_json.get('pp'),
                "effect": effect,
            })

        species_json = await fetch_json_cached(f"{species_url}{name.lower()}")
        evolution_chain = []
        if species_json:
            ev_url = species_json.get('evolution_chain', {}).get('url')
            if ev_url:
                ev_json = await fetch_json_cached(ev_url)
                if ev_json and 'chain' in ev_json:
                    evolution_chain = parse_evolution_chain(ev_json['chain'])

        return {
            "name": pokemon_json.get('name', 'Unknown').capitalize(),
            "base_stats": stats,
            "types": types,
            "abilities": abilities,
            "moves": moves,
            "total_moves": len(pokemon_json.get('moves', [])),
            "evolution_chain": evolution_chain,
        }

    except Exception as e:
        logging.exception("Error fetching Pokémon data")
        return {"error": f"An error occurred while fetching data for '{name}': {e}"}



# MCP resource

# @mcp.resource("pokemon-data/{name}")
# async def get_pokemon_data(name: str):
#     return await fetch_pokemon_data(name)

@mcp.resource("mcp://pokemon-battle-simulator/pokemon-data/{name}")
async def get_pokemon_data(name: str):
    return await fetch_pokemon_data(name)

# Custom HTTP route

@mcp.custom_route("/pokemon-data/{name}", methods=["GET"])
async def get_pokemon_data_http(request: Request):
    name = request.path_params.get("name")
    data = await fetch_pokemon_data(name)
    return JSONResponse(data)



# Battle simulator tool

@mcp.tool(name="battle-simulator")
def battle_simulator_tool(pokemon1: str, pokemon2: str):
    logging.info(f"Simulating battle between {pokemon1} and {pokemon2}")
    return simulate_battle(pokemon1, pokemon2)



# Battle request prompt

@mcp.prompt()
def battle_request_prompt(user_query: str):
    """
    Helps the LLM understand how to translate natural language queries
    about Pokémon battles into structured tool calls for the battle simulator.
    """
    return {
        "instructions": (
            "Identify the Pokémon names mentioned in the user query. "
            "Always normalize them to lowercase. "
            "Then call the 'battle-simulator' tool with arguments "
            "pokemon1 and pokemon2."
        ),
        "examples": [
            {
                "input": "Simulate Pikachu vs Charizard",
                "tool_call": 'battle-simulator.run(pokemon1="pikachu", pokemon2="charizard")'
            },
            {
                "input": "Who would win between Bulbasaur and Squirtle?",
                "tool_call": 'battle-simulator.run(pokemon1="bulbasaur", pokemon2="squirtle")'
            },
            {
                "input": "Run a battle: Eevee against Snorlax",
                "tool_call": 'battle-simulator.run(pokemon1="eevee", pokemon2="snorlax")'
            }
        ]
    }



# Run MCP server

if __name__ == "__main__":
    logging.info("Starting Pokémon Battle Simulator MCP server...")
    mcp.run(transport="http", host="127.0.0.1", port=5000)
