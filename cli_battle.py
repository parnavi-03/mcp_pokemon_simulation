from battle_simulation import simulate_battle

def main():
    print("🔥 Welcome to the Pokémon Battle Simulator! 🔥\n")

    while True:
        # Pokémon input
        p1 = input("Enter the first Pokémon name: ").strip()
        p2 = input("Enter the second Pokémon name: ").strip()

        print("\n⚔️ Simulating battle...\n")
        result = simulate_battle(p1, p2)

        if "error" in result:
            print(result["error"])
        else:
            print("--- Battle Log ---\n")
            for line in result["battle_log"]:
                print(line)
            print(f"\n🏆 Winner: {result['winner']} 🏆\n")

        cont = input("Do you want to simulate another battle? (yes/no): ").strip().lower()
        if cont != "yes":
            print("\nThank you for using the Pokémon Battle Simulator! 🔥")
            break

if __name__ == "__main__":
    main()


