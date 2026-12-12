import json
import os
from datetime import date

DATA_FILE = "attendance.json"
REQUIRED_PERCENT = 75 


def load_data():
    if os.path.exists(DATA_FILE):
        with open(DATA_FILE, "r") as f:
            return json.load(f)
    return {}


def save_data(data):
    with open(DATA_FILE, "w") as f:
        json.dump(data, f, indent=2)


def find_subject(data, name):
    for key in data:
        if key.lower() == name.lower():
            return key
    return name


def mark_today(data):
    today = date.today().isoformat()
    print(f"\nMarking lectures for {today}")
    print
    ("Type the subject, then y (attended) or n (absent).")
    print("Leave the subject blank when you are finished.\n")

    while True:
        typed = input("Subject: ").strip()
        if not typed:
            break

        subject = find_subject(data, typed)
        answer = input(f"  Attended {subject}? (y/n): ").strip().lower()
        while answer not in ("y", "n"):
            answer = input("  Please type y or n: ").strip().lower()

        data.setdefault(subject, []).append({"date": today, "present": answer == "y"})
        print("  Saved.\n")

    save_data(data)
    print("Attendance saved.")


def show_report(data):
    if not data:
        print("\nNo records yet. Mark some lectures first.")
        return

    print("\n" + "-" * 40)
    total_all = 0
    present_all = 0

    for subject, records in data.items():
        total = len(records)
        present = sum(1 for r in records if r["present"])
        total_all += total
        present_all += present
        percent = present / total * 100

        print(f"{subject}: {present}/{total} = {percent:.1f}%")

        if present * 100 >= REQUIRED_PERCENT * total:
            # Keep present / (total + x) >= limit, so x <= (4*present - 3*total) / 3
            can_miss = (4 * present - 3 * total) // 3
            print(f"  Safe. You can still miss {can_miss} lecture(s).")
        else:
            # Need (present + x) / (total + x) >= limit, so x >= 3*total - 4*present
            needed = 3 * total - 4 * present
            print(f"  Below {REQUIRED_PERCENT}%. Attend the next {needed} lecture(s) in a row.")
        print()

    overall = present_all / total_all * 100
    print("-" * 40)
    print(f"Overall: {present_all}/{total_all} = {overall:.1f}%")
    if present_all * 100 >= REQUIRED_PERCENT * total_all:
        print("Overall status: ABOVE the limit")
    else:
        print("Overall status: BELOW the limit")


def main():
    data = load_data()

    while True:
        print("\n=== Attendance Keeper ===")
        print("1. Mark today's lectures")
        print("2. View attendance report")
        print("3. Quit")
        choice = input("Choose (1-3): ").strip()

        if choice == "1":
            mark_today(data)
        elif choice == "2":
            show_report(data)
        elif choice == "3":
            print("Bye!")
            break
        else:
            print("Please enter 1, 2 or 3.")


if __name__ == "__main__":
    main()
