from battle_simulation import simulate_battle

def main():
    print("Welcome to the Pokémon Battle Simulator! \n")

    while True:
        p1 = input("Enter the first Pokémon name: ").strip()
        p2 = input("Enter the second Pokémon name: ").strip()

        if not p1 or not p2:
            print(" Please enter valid Pokémon names.")
            continue

        print("\n⚔️ Simulating battle...\n")
        result = simulate_battle(p1, p2)

        if "error" in result:
            print(f"⚠ {result['error']}\n")
        else:
            print("--- Battle Log ---\n")
            for entry in result.get("battle_log", []):
                print(entry)

            print(f"\n Winner: {result.get('winner', 'Unknown')} 🏆\n")

        replay = input("Do you want to simulate another battle? (yes/no): ").strip().lower()
        if replay not in ['yes', 'y']:
            print("\n Thanks for playing the Pokémon Battle Simulator! See you next time!")
            break

if __name__ == "__main__":
    main()

