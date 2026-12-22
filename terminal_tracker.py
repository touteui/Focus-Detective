"""Standalone terminal version for the school Python demonstration."""
import time
import datetime
import json
from pathlib import Path

FILE = Path(__file__).with_name("study_sessions.json")
study_sessions = []


def load_data():
    if FILE.exists():
        with FILE.open(encoding="utf-8") as file:
            study_sessions.extend(json.load(file))


def save_data():
    with FILE.open("w", encoding="utf-8") as file:
        json.dump(study_sessions, file, indent=4)


def start_session():
    subject = input("Enter your subject: ").strip()
    if not subject:
        print("Please enter a subject.")
        return
    start_time = datetime.datetime.now()
    start = time.monotonic()
    paused_time = 0
    print("Study timer started!")
    while True:
        command = input("Enter pause or stop: ").strip().lower()
        if command == "pause":
            pause_start = time.monotonic()
            input("Timer paused. Press Enter to resume...")
            paused_time += time.monotonic() - pause_start
        elif command == "stop":
            break
        else:
            print("Invalid command.")
    duration = time.monotonic() - start - paused_time
    end_time = datetime.datetime.now()
    while True:
        try:
            focus = int(input("Rate your focus from 1 to 10: "))
            if 1 <= focus <= 10:
                break
        except ValueError:
            pass
        print("Enter a whole number from 1 to 10.")
    study_sessions.append({
        "subject": subject,
        "date": start_time.strftime("%Y-%m-%d"),
        "start_time": start_time.strftime("%H:%M:%S"),
        "end_time": end_time.strftime("%H:%M:%S"),
        "duration": duration,
        "focus": focus * 10
    })
    save_data()
    print(f"Session saved! Duration: {duration / 60:.2f} minutes.")


def view_sessions():
    if not study_sessions:
        print("No study sessions yet.")
    for i, session in enumerate(study_sessions, start=1):
        print(f"Session {i}: {session['subject']} — {session['date']}")
        print(f"Duration: {session['duration'] / 60:.2f} minutes")
        print(f"Focus: {session['focus']}%")


def view_statistics():
    if not study_sessions:
        print("No study sessions yet.")
        return
    total = sum(session["duration"] for session in study_sessions)
    count = len(study_sessions)
    focus = sum(session["focus"] for session in study_sessions) / count
    longest = max(study_sessions, key=lambda session: session["duration"])
    best = max(study_sessions, key=lambda session: session["focus"])
    print("Completed sessions:", count)
    print(f"Total time: {total / 60:.2f} minutes")
    print(f"Average time: {total / count / 60:.2f} minutes")
    print(f"Average focus: {focus:.1f}%")
    print(f"Longest: {longest['duration'] / 60:.2f} minutes")
    print(f"Best focus subject: {best['subject']}")


def main():
    load_data()
    while True:
        print("\nWelcome to Focus Detective!")
        print("1. Start session\n2. Previous sessions\n3. Statistics\n4. Exit")
        choice = input("Choose an option: ").strip()
        if choice == "1":
            start_session()
        elif choice == "2":
            view_sessions()
        elif choice == "3":
            view_statistics()
        elif choice == "4":
            print("Goodbye!")
            break
        else:
            print("Invalid option.")


if __name__ == "__main__":
    main()
