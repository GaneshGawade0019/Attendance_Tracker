from datetime import date

from calculations import REQUIRED_PERCENT, add_record, build_report, find_subject
from storage import DEFAULT_DATA_FILE, load_data, save_data


def _safe_input(prompt):
    try:
        return input(prompt)
    except (EOFError, KeyboardInterrupt):
        print()
        return None


def mark_today(data, data_path=DEFAULT_DATA_FILE):
    today = date.today().isoformat()
    print(f"\nMarking lectures for {today}")
    print("Type the subject, then y (attended) or n (absent).")
    print("Leave the subject blank when you are finished.\n")

    added_any = False
    while True:
        typed = _safe_input("Subject: ")
        if typed is None:
            break
        typed = typed.strip()
        if not typed:
            break

        subject = find_subject(data, typed)
        answer = _safe_input(f"  Attended {subject}? (y/n): ")
        if answer is None:
            break
        answer = answer.strip().lower()
        while answer not in ("y", "n"):
            answer = _safe_input("  Please type y or n: ")
            if answer is None:
                break
            answer = answer.strip().lower()
        if answer not in ("y", "n"):
            break

        add_record(data, subject, answer == "y", record_date=today)
        added_any = True
        print("  Added.\n")

    if added_any:
        save_data(data, data_path)
        print("Attendance saved.")
    else:
        print("No changes made.")


def show_report(data, required_percent=REQUIRED_PERCENT):
    if not data:
        print("\nNo records yet. Mark some lectures first.")
        return

    report = build_report(data, required_percent)
    print("\n" + "-" * 40)

    for subject, stats in report["subjects"].items():
        if stats["total"] == 0:
            print(f"{subject}: 0/0 (no lectures recorded)\n")
            continue

        print(f"{subject}: {stats['present']}/{stats['total']} = {stats['percent']:.1f}%")
        if stats["is_safe"]:
            if stats["can_miss"] is None:
                print("  Safe.")
            else:
                print(f"  Safe. You can still miss {stats['can_miss']} lecture(s).")
        elif stats["needed"] is None:
            print(f"  Below {required_percent}%. Cannot reach 100% after an absence.")
        else:
            print(
                f"  Below {required_percent}%. Attend the next {stats['needed']} lecture(s) in a row."
            )
        print()

    overall = report["overall"]
    print("-" * 40)
    if overall["total"] == 0:
        print("Overall: 0/0 (no lectures recorded)")
        return

    print(f"Overall: {overall['present']}/{overall['total']} = {overall['percent']:.1f}%")
    if overall["is_safe"]:
        print("Overall status: ABOVE the limit")
    else:
        print("Overall status: BELOW the limit")


def main(data_path=DEFAULT_DATA_FILE, required_percent=REQUIRED_PERCENT):
    try:
        data = load_data(data_path)
    except ValueError as exc:
        print(f"Error loading attendance data: {exc}")
        return 1

    while True:
        print("\n=== Attendance Keeper ===")
        print("1. Mark today's lectures")
        print("2. View attendance report")
        print("3. Quit")
        choice = _safe_input("Choose (1-3): ")
        if choice is None:
            print("Bye!")
            break
        choice = choice.strip()

        if choice == "1":
            mark_today(data, data_path)
        elif choice == "2":
            show_report(data, required_percent)
        elif choice == "3":
            print("Bye!")
            break
        else:
            print("Please enter 1, 2 or 3.")

    return 0


if __name__ == "__main__":
    raise SystemExit(main())
