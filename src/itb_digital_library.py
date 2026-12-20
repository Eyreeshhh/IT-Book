"""ITB Digital Library - simple seat/space occupancy system.

Temporary capacities (one entry represents one person):
- Computer seats: 5
- Individual seats: 8
- Group seats: 8
- Floor spaces: 30

Data is stored in memory and resets when the program closes.
"""

# One predefined library. True means occupied; False means available.
computer_seats = [False] * 5
individual_seats = [False] * 8
group_seats = [False] * 8
floor_spaces = [False] * 30

# All categories follow the same operations (pattern recognition).
categories = {
    "1": ("Computer seats", "C", computer_seats),
    "2": ("Individual seats", "I", individual_seats),
    "3": ("Group seats", "G", group_seats),
    "4": ("Floor spaces", "F", floor_spaces),
}


def count_spaces(spaces):
    """Return total, occupied and available numbers for a category."""
    total = len(spaces)
    occupied = sum(spaces)
    return total, occupied, total - occupied


def show_status():
    """Display total library occupancy and each category's occupancy."""
    print("\n========== ITB DIGITAL LIBRARY ==========")
    total_capacity = total_occupied = 0
    for _, (name, _, spaces) in categories.items():
        total, occupied, available = count_spaces(spaces)
        total_capacity += total
        total_occupied += occupied
        print(f"{name:19} {occupied:2}/{total:2} occupied  |  {available:2} available")

    remaining = total_capacity - total_occupied
    print("-" * 42)
    print(f"Total capacity:        {total_capacity}")
    print(f"Occupied:              {total_occupied}")
    print(f"Remaining capacity:    {remaining}")
    print(f"Seat availability:     {sum(not s for a in (computer_seats, individual_seats, group_seats) for s in a)}")
    print(f"Floor-space availability: {sum(not s for s in floor_spaces)}")
    occupancy = total_occupied / total_capacity
    filled = round(occupancy * 20)
    print(f"Occupancy: [{'#' * filled}{'-' * (20 - filled)}] {occupancy:.0%}")
    if remaining == 0:
        print("LIBRARY FULL. No seats or floor spaces available.")


def choose_category():
    print("\nSelect a type:")
    for key, (name, _, spaces) in categories.items():
        _, _, available = count_spaces(spaces)
        print(f"{key}. {name} ({available} available)")
    print("0. Back")
    while True:
        choice = input("Choose type: ").strip()
        if choice == "0":
            return None
        if choice in categories:
            return categories[choice]
        print("Invalid type. Enter 0, 1, 2, 3, or 4.")


def show_slots(prefix, spaces):
    """Show slot ID and availability for the chosen seat/space type."""
    print("\nAvailable and occupied spots:")
    for index, occupied in enumerate(spaces, start=1):
        state = "Occupied" if occupied else "Available"
        print(f"{prefix}{index}: {state}", end="    ")
        if index % 4 == 0:
            print()
    print()


def manage_check(action):
    selected = choose_category()
    if selected is None:
        return
    name, prefix, spaces = selected
    total, occupied, available = count_spaces(spaces)
    if action == "in" and available == 0:
        print(f"{name} are fully occupied. Choose another type.")
        return
    if action == "out" and occupied == 0:
        print(f"No occupied {name.lower()} to check out.")
        return

    show_slots(prefix, spaces)
    verb = "occupy" if action == "in" else "release"
    while True:
        raw = input(f"Enter spot ID to {verb} (e.g. {prefix}1), or 0 to cancel: ").strip().upper()
        if raw == "0":
            return
        if not raw.startswith(prefix) or not raw[len(prefix):].isdigit():
            print(f"Invalid ID. Use {prefix}1 through {prefix}{total}.")
            continue
        index = int(raw[len(prefix):]) - 1
        if not 0 <= index < total:
            print("That spot does not exist.")
            continue
        if action == "in":
            if spaces[index]:
                print("That spot is already occupied. Choose an available one.")
                continue
            spaces[index] = True
            print(f"Check-in successful: {prefix}{index + 1} is now occupied.")
        else:
            if not spaces[index]:
                print("That spot is already available. Choose an occupied one.")
                continue
            spaces[index] = False
            print(f"Check-out successful: {prefix}{index + 1} is now available.")
        show_status()
        return


def main():
    while True:
        show_status()
        print("\nMAIN MENU")
        print("1. Check In")
        print("2. Check Out")
        print("3. Show All Spots")
        print("4. Exit")
        choice = input("Choose menu: ").strip()
        if choice == "1":
            manage_check("in")
        elif choice == "2":
            manage_check("out")
        elif choice == "3":
            selected = choose_category()
            if selected:
                _, prefix, spaces = selected
                show_slots(prefix, spaces)
        elif choice == "4":
            print("Exiting program.")
            break
        else:
            print("Invalid menu choice.")


if __name__ == "__main__":
    main()
