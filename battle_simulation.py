import httpx
import random
from functools import lru_cache

# API endpoints
POKEAPI_URL = "https://pokeapi.co/api/v2/pokemon/"
SPECIES_URL = "https://pokeapi.co/api/v2/pokemon-species/"
MOVE_URL = "https://pokeapi.co/api/v2/move/"
TYPE_URL = "https://pokeapi.co/api/v2/type/"

session = httpx.Client()

# Caching helper
@lru_cache(maxsize=512)
def _fetch_json(url: str):
    try:
        resp = session.get(url, timeout=5.0)
        resp.raise_for_status()
        return resp.json()
    except Exception:
        return None

# Status moves and signature moves
STATUS_MOVES = ["thunder-wave", "will-o-wisp", "poison-jab"]
SIGNATURE_STATUS_MOVES = {
    "nidoking": "poison-jab",
    "chandelure": "will-o-wisp",
    "raichu": "thunder-wave",
    "hisuian-electrode": "thunder-wave",
    "toxicroak": "poison-jab",
    "sableye": "will-o-wisp",
    "mimikyu": "will-o-wisp",
    "venusaur": "poison-jab"
}

# Evolution chain helper function 
def parse_evolution_chain_node(node):
    """Recursively flatten the evolution chain into a list (capitalized)."""
    names = []
    if not node:
        return names
    sp = node.get('species', {}).get('name')
    if sp:
        names.append(sp.capitalize())
    for evo in node.get('evolves_to', []):
        names.extend(parse_evolution_chain_node(evo))
    return names


# Pokémon & Move Data 
def get_pokemon_data(name: str):
    data = _fetch_json(f"{POKEAPI_URL}{name.lower()}")
    if not data:
        raise RuntimeError(f"Could not fetch Pokémon data for {name}")

    stats = {s['stat']['name']: s['base_stat'] for s in data.get('stats', [])}
    types = [t['type']['name'] for t in data.get('types', [])]

    move_list = []
    for m in data.get('moves', [])[:10]:  # first 10 moves
        mv = get_move_data(m['move']['name'])
        if mv:
            move_list.append(mv)

    # Fallback if no moves
    if not move_list:
        move_list.append({
            "name": "Tackle",
            "power": 40,
            "accuracy": 100,
            "type": "normal",
            "pp": 35,
            "damage_class": "physical",
        })

    # fetch species for  evolution chain
    evolution_chain = []
    species_json = _fetch_json(f"{SPECIES_URL}{name.lower()}")
    if species_json:
        ev_info = species_json.get('evolution_chain')
        if ev_info and ev_info.get('url'):
            ev_json = _fetch_json(ev_info['url'])
            if ev_json and 'chain' in ev_json:
                evolution_chain = parse_evolution_chain_node(ev_json['chain'])
    

    return {
        "name": data['name'].capitalize(),
        "stats": stats,
        "types": types,
        "hp": stats.get('hp', 1),
        "speed": stats.get('speed', 1),
        "moves": move_list,
        "status": None,
        "status_turns": 0,
        "evolution_chain": evolution_chain
    }

def get_move_data(move_name: str):
    data = _fetch_json(f"{MOVE_URL}{move_name}")
    if not data:
        print(f"⚠️ Warning: Could not fetch move data for '{move_name}'")
        return None
    return {
        "name": data.get('name').capitalize(),
        "power": data.get('power') or 40,
        "accuracy": data.get('accuracy') or 100,
        "type": data.get('type', {}).get('name'),
        "pp": data.get('pp'),
        "damage_class": data.get('damage_class', {}).get('name')
    }

def get_type_effectiveness(attacking_type: str, defending_types: list):
    multiplier = 1.0
    data = _fetch_json(f"{TYPE_URL}{attacking_type}")
    if not data:
        return multiplier
    relations = data.get('damage_relations', {})
    for def_type in defending_types:
        if any(t['name'] == def_type for t in relations.get('double_damage_to', [])):
            multiplier *= 2.0
        if any(t['name'] == def_type for t in relations.get('half_damage_to', [])):
            multiplier *= 0.5
        if any(t['name'] == def_type for t in relations.get('no_damage_to', [])):
            multiplier *= 0.0
    return multiplier

#Damage Calculation 
def calculate_damage(attacker, defender, move):
    if move.get('damage_class') == 'status':
        return 0, 1.0, False

    if move.get('damage_class') == 'physical':
        stat_atk = attacker['stats'].get('attack', 1)
        if attacker.get('status') == 'burn':
            stat_atk = stat_atk // 2
        stat_def = defender['stats'].get('defense', 1)
    else:
        stat_atk = attacker['stats'].get('special-attack', 1)
        stat_def = defender['stats'].get('special-defense', 1)

    move_power = move.get('power') or 40
    damage = (((2 * 50 / 5 + 2) * move_power * stat_atk / stat_def) / 50) + 2

    if move.get('type') in attacker.get('types', []):
        damage *= 1.5

    type_multiplier = get_type_effectiveness(move.get('type'), defender.get('types', []))
    damage *= type_multiplier
    damage *= random.uniform(0.85, 1.0)

    crit = False
    if random.random() < 0.1:
        damage *= 2
        crit = True

    return max(1, int(damage)), type_multiplier, crit

# Status Effects
def apply_status_effect(attacker, defender, move, log):
    if defender.get('status') is not None or move.get('damage_class') != 'status':
        return

    move_name = move.get('name', '').lower()

    if move_name == "thunder-wave" and "electric" in defender.get('types', []):
        return
    if move_name == "will-o-wisp" and "fire" in defender.get('types', []):
        return
    if move_name == "poison-jab" and "poison" in defender.get('types', []):
        return

    chance = 0.9 if move_name in STATUS_MOVES else 0.1
    if random.random() >= chance:
        return

    if move_name == "thunder-wave":
        defender['status'] = "paralysis"
        defender['status_turns'] = 3
        log.append(f" {defender['name']} was paralyzed by {move['name']}! It might not move for 3 turns.")
    elif move_name == "will-o-wisp":
        defender['status'] = "burn"
        defender['status_turns'] = 3
        log.append(f"{defender['name']} was burned by {move['name']}! It will take damage for 3 turns.")
    elif move_name == "poison-jab":
        defender['status'] = "poison"
        defender['status_turns'] = 3
        log.append(f"☠ {defender['name']} was poisoned by {move['name']}! It will take damage for 3 turns.")

def apply_end_turn_effects(pokemon, log):
    if pokemon.get('status') is None or pokemon['hp'] <= 0:
        return

    if pokemon.get('status_turns', 0) <= 0:
        log.append(f"✅ {pokemon['name']} is no longer {pokemon['status']}!")
        pokemon['status'] = None
        return

    damage = 0
    if pokemon['status'] == "burn":
        damage = max(1, pokemon['stats'].get('hp', 1) // 8)
        log.append(f" {pokemon['name']} is hurt by burn and loses {damage} HP!")
    elif pokemon['status'] == "poison":
        damage = max(1, pokemon['stats'].get('hp', 1) // 10)
        log.append(f"☠ {pokemon['name']} is hurt by poison and loses {damage} HP!")

    pokemon['hp'] -= damage
    pokemon['status_turns'] -= 1

    if pokemon['hp'] <= 0:
        log.append(f" {pokemon['name']} fainted due to {pokemon['status']}!")

# Move Selection 
def select_move(pokemon, available_moves):
    pokemon_name = pokemon.get('name', '').lower()
    signature_move = SIGNATURE_STATUS_MOVES.get(pokemon_name)

    move_names = [move.get('name', '').lower() for move in available_moves]

    if signature_move and signature_move in move_names:
        for move in available_moves:
            if move.get('name', '').lower() == signature_move:
                return move

    if not available_moves:
        return {"name": "Tackle", "power": 40, "accuracy": 100, "type": "normal", "damage_class": "physical", "pp": 35}

    return random.choice(available_moves)

# Battle Simulation
def get_effective_speed(pokemon):
    speed = pokemon.get('speed', 1)
    if pokemon.get('status') == "paralysis":
        speed = speed // 2
    return speed

def simulate_battle(p1_name: str, p2_name: str):
    log = []

    try:
        pokemon1 = get_pokemon_data(p1_name)
        pokemon2 = get_pokemon_data(p2_name)
    except Exception as e:
        return {"error": str(e)}

    # Show evolution chain info
    log.append(f" {pokemon1['name']}'s evolution chain: {pokemon1.get('evolution_chain', [])}")
    log.append(f" {pokemon2['name']}'s evolution chain: {pokemon2.get('evolution_chain', [])}")
    log.append(f" Battle begins between {pokemon1['name']} and {pokemon2['name']}!")

    while pokemon1['hp'] > 0 and pokemon2['hp'] > 0:
        if get_effective_speed(pokemon1) >= get_effective_speed(pokemon2):
            turn_order = [pokemon1, pokemon2]
        else:
            turn_order = [pokemon2, pokemon1]

        log.append(f"⚡ {turn_order[0]['name']} moves first this round.")

        for attacker, defender in [(turn_order[0], turn_order[1]), (turn_order[1], turn_order[0])]:
            if attacker['hp'] <= 0 or defender['hp'] <= 0:
                continue

            if attacker.get('status') == "paralysis" and random.random() < 0.25:
                log.append(f"⚡ {attacker['name']} is paralyzed and can't move this turn! ({attacker['status_turns']} turns left)")
                continue

            move = select_move(attacker, attacker.get('moves', []))

            if move.get('damage_class') != 'status' and random.randint(1, 100) > (move.get('accuracy') or 100):
                log.append(f"{attacker['name']} used {move['name']} but missed!")
                continue

            damage, type_mult, crit = calculate_damage(attacker, defender, move)
            defender['hp'] -= damage

            effectiveness_msg = "➡ It's normally effective."
            if type_mult > 1:
                effectiveness_msg = " It's super effective!"
            elif 0 < type_mult < 1:
                effectiveness_msg = " It's not very effective..."
            elif type_mult == 0:
                effectiveness_msg = " It had no effect."

            move_type = (move.get('type') or 'unknown').capitalize()
            defender_types = "/".join([t.capitalize() for t in defender.get('types', [])])

            msg = (f"{attacker['name']} used {move['name']} ({move_type} type) against "
                   f"{defender['name']} ({defender_types}), dealing {damage} damage.")
            if crit:
                msg += " Critical hit!"
            msg += f" {effectiveness_msg}"
            log.append(msg)

            apply_status_effect(attacker, defender, move, log)

            if defender['hp'] <= 0:
                log.append(f" {defender['name']} fainted! {attacker['name']} wins!")
                return {"battle_log": log, "winner": attacker['name']}

        apply_end_turn_effects(pokemon1, log)
        apply_end_turn_effects(pokemon2, log)

    winner = pokemon1['name'] if pokemon1['hp'] > 0 else pokemon2['name']
    log.append(f"🏆 {winner} wins the battle!")
    return {"battle_log": log, "winner": winner}



