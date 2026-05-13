import json
import os
from datetime import datetime
import math

# =========================
# DATA FILES
# =========================
USERS_FILE = "users.json"
DATA_FILE = "parking_data.json"


# =========================
# LOAD / SAVE FUNCTIONS
# =========================
def load_data(file, default):
    if os.path.exists(file):
        with open(file, "r") as f:
            return json.load(f)
    return default


def save_data(file, data):
    with open(file, "w") as f:
        json.dump(data, f, indent=4)


# =========================
# PRICING CLASSES
# =========================
class FlatRate:
    def calculate(self, hours):
        return 15.0


class HourlyRate:
    def calculate(self, hours):
        return 10 * math.ceil(hours)


class CappedHourlyRate:
    def calculate(self, hours):
        cost = 12 * math.ceil(hours)
        return min(cost, 60)


# =========================
# MALL SETUP
# =========================
malls = {
    "Gateway": {
        "capacity": 250,
        "pricing": FlatRate(),
        "vehicles": [],
        "revenue": 0
    },
    "Pavilion": {
        "capacity": 180,
        "pricing": HourlyRate(),
        "vehicles": [],
        "revenue": 0
    },
    "La Lucia": {
        "capacity": 150,
        "pricing": CappedHourlyRate(),
        "vehicles": [],
        "revenue": 0
    }
}


# =========================
# USER SYSTEM
# =========================
users = load_data(USERS_FILE, {
    "admin": {"password": "admin", "role": "owner"}
})


# =========================
# REGISTER
# =========================
def register():
    username = input("Enter username: ")
    password = input("Enter password: ")

    if username in users:
        print("User already exists!")
        return

    users[username] = {"password": password, "role": "customer"}
    save_data(USERS_FILE, users)
    print("Registration successful!")


# =========================
# LOGIN
# =========================
def login():
    username = input("Username: ")
    password = input("Password: ")

    if username in users and users[username]["password"] == password:
        print(f"\nWelcome {username}!")
        return username, users[username]["role"]

    print("Invalid login!")
    return None, None


# =========================
# CUSTOMER FUNCTIONS
# =========================
def customer_menu(user):
    selected_mall = None
    entry_time = None

    while True:
        print("\n--- CUSTOMER MENU ---")
        print("1. Select Mall")
        print("2. Vehicle Entry")
        print("3. Vehicle Exit")
        print("4. View History")
        print("5. Logout")

        choice = input("Choose: ")

        if choice == "1":
            print(malls.keys())
            selected_mall = input("Enter mall name: ")
            if selected_mall not in malls:
                print("Invalid mall!")
                selected_mall = None
            else:
                print(f"Selected {selected_mall}")

        elif choice == "2":
            if not selected_mall:
                print("Select a mall first!")
                continue

            mall = malls[selected_mall]

            if len(mall["vehicles"]) >= mall["capacity"]:
                print("Mall is FULL!")
                continue

            entry_time = datetime.now()
            vehicle = {"user": user, "entry": entry_time.isoformat()}
            mall["vehicles"].append(vehicle)

            print("Vehicle entered at", entry_time)

        elif choice == "3":
            if not selected_mall:
                print("Select a mall first!")
                continue

            if not entry_time:
                print("No entry record found!")
                continue

            exit_time = datetime.now()
            duration = (exit_time - datetime.fromisoformat(mall["vehicles"][-1]["entry"])).total_seconds() / 3600

            cost = mall["pricing"].calculate(duration)

            print(f"Duration: {round(duration,2)} hours")
            print(f"Amount payable: R{cost}")

            confirm = input("Pay? (y/n): ")

            if confirm.lower() == "y":
                mall["revenue"] += cost
                mall["vehicles"].pop()
                print("Payment successful!")

        elif choice == "4":
            print("History feature (simplified)")

        elif choice == "5":
            break


# =========================
# ADMIN MENU
# =========================
def admin_menu():
    while True:
        print("\n--- ADMIN MENU ---")
        print("1. View Parked Vehicles")
        print("2. View Capacity")
        print("3. Logout")

        choice = input("Choose: ")

        if choice == "1":
            for mall, data in malls.items():
                print(f"\n{mall}:")
                for v in data["vehicles"]:
                    print(v)

        elif choice == "2":
            for mall, data in malls.items():
                print(f"{mall}: {len(data['vehicles'])}/{data['capacity']}")

        elif choice == "3":
            break


# =========================
# OWNER REPORTS
# =========================
def owner_menu():
    while True:
        print("\n--- OWNER MENU ---")
        print("1. Revenue Report")
        print("2. Vehicle Report")
        print("3. Logout")

        choice = input("Choose: ")

        if choice == "1":
            for mall, data in malls.items():
                print(f"{mall} Revenue: R{data['revenue']}")

        elif choice == "2":
            for mall, data in malls.items():
                print(f"{mall}: {len(data['vehicles'])} vehicles")


        elif choice == "3":
            break


# =========================
# MAIN PROGRAM
# =========================
def main():
    while True:
        print("\n=== KZN SMART MALL PARKING ===")
        print("1. Register")
        print("2. Login")
        print("3. Exit")

        choice = input("Choose: ")

        if choice == "1":
            register()

        elif choice == "2":
            user, role = login()

            if role == "customer":
                customer_menu(user)
            elif role == "admin":
                admin_menu()
            elif role == "owner":
                owner_menu()

        elif choice == "3":
            print("Goodbye!")
            break


if __name__ == "__main__":
    main()
