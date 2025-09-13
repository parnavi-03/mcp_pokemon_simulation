import httpx

BASE_URL = "http://127.0.0.1:5000"

def test_pokemon(name: str):
    url = f"{BASE_URL}/pokemon-data/{name}" 
    try:
        resp = httpx.get(url, timeout=10.0)
        resp.raise_for_status()
        data = resp.json()
        if "error" in data:
            print(f" Error: {data['error']}")
        else:
            print(f"✅ Pokémon: {data['name']}")
            print(f"Types: {data['types']}")
            print(f"Base stats: {data['base_stats']}")
            print(f"Abilities: {data['abilities']}")
            print(f"Evolution chain: {data['evolution_chain'][:5]}")  # first 5 
            print(f"Total moves: {data['total_moves']}")
    except Exception as e:
        print(f" Failed to fetch Pokémon data: {e}")


if __name__ == "__main__":
    test_pokemon("pikachu")
    test_pokemon("charizard")
    test_pokemon("unknownmon")
