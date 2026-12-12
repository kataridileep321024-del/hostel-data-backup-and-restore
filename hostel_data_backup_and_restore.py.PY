"""Hostel Data Backup and Restore - a menu driven Python application."""
import json
import os
import sys
from datetime import datetime

BASE = os.environ.get("HOSTEL_HOME", os.path.dirname(os.path.abspath(__file__)))
DATA_FILE = os.path.join(BASE, "hostel_data.json")
BACKUP_DIR = os.path.join(BASE, "backups")
FIELDS = ["name", "roll", "room", "phone", "fee"]


def write_json(path, data):
    """Write to a temporary file first so a crash cannot damage the real file."""
    temp = path + ".tmp"
    with open(temp, "w", encoding="utf-8") as f:
        json.dump(data, f, indent=2)
    os.replace(temp, path)


def load_records():
    try:
        with open(DATA_FILE, encoding="utf-8") as f:
            return json.load(f)
    except (FileNotFoundError, json.JSONDecodeError):
        return []


def save_records(records):
    write_json(DATA_FILE, records)


def add_student(records, name, roll, room, phone, fee):
    """Return (ok, message). Adds the student if the data is valid."""
    values = {"name": name.strip(), "roll": roll.strip(), "room": room.strip(),
              "phone": phone.strip(), "fee": fee.strip().capitalize()}
    if not all(values.values()):
        return False, "Please fill in every field."
    if not (values["phone"].isdigit() and len(values["phone"]) == 10):
        return False, "Phone number must have exactly 10 digits."
    if values["fee"] not in ("Paid", "Pending"):
        return False, "Fee status must be Paid or Pending."
    if any(r["roll"] == values["roll"] for r in records):
        return False, "This roll number already exists."
    records.append(values)
    save_records(records)
    return True, "Student added."


def delete_student(records, roll):
    for r in records:
        if r["roll"] == roll.strip():
            records.remove(r)
            save_records(records)
            return True, "Record deleted."
    return False, "Roll number not found."


def create_backup(records):
    if not records:
        return False, "There are no records to back up."
    os.makedirs(BACKUP_DIR, exist_ok=True)
    stamp = datetime.now().strftime("%Y%m%d_%H%M%S")
    path = os.path.join(BACKUP_DIR, f"hostel_backup_{stamp}.json")
    write_json(path, {"app": "hostel", "created": stamp, "records": records})
    return True, f"Backup created: {os.path.basename(path)} ({len(records)} records)"


def list_backups():
    if not os.path.isdir(BACKUP_DIR):
        return []
    return sorted(f for f in os.listdir(BACKUP_DIR) if f.endswith(".json"))


def read_backup(path):
    """Return the records of a valid backup file, or None if it is invalid."""
    try:
        with open(path, encoding="utf-8") as f:
            data = json.load(f)
    except (OSError, json.JSONDecodeError):
        return None
    if not isinstance(data, dict) or data.get("app") != "hostel":
        return None
    recs = data.get("records")
    if not isinstance(recs, list):
        return None
    for r in recs:
        if not isinstance(r, dict) or not all(isinstance(r.get(k), str) for k in FIELDS):
            return None
    return recs


def show(records):
    print(f"\n{'No.':<4}{'Name':<16}{'Roll No.':<10}{'Room':<7}{'Phone':<12}{'Fee':<8}")
    print("-" * 57)
    for i, r in enumerate(records, 1):
        print(f"{i:<4}{r['name']:<16}{r['roll']:<10}{r['room']:<7}{r['phone']:<12}{r['fee']:<8}")
    print(f"Total records: {len(records)}")


def main():
    records = load_records()
    while True:
        print("\n===== HOSTEL DATA BACKUP AND RESTORE =====")
        print("1. Add Student\n2. View Students\n3. Delete Student")
        print("4. Create Backup\n5. Restore from Backup\n6. Exit")
        choice = input("Enter choice: ").strip()
        if choice == "1":
            ok, msg = add_student(records, input("Name: "), input("Roll No: "),
                                  input("Room No: "), input("Phone (10 digits): "),
                                  input("Fee (Paid/Pending): "))
            print(msg)
        elif choice == "2":
            show(records)
        elif choice == "3":
            print(delete_student(records, input("Roll No to delete: "))[1])
        elif choice == "4":
            print(create_backup(records)[1])
        elif choice == "5":
            files = list_backups()
            if not files:
                print("No backup files found.")
                continue
            for i, f in enumerate(files, 1):
                print(f"{i}. {f}")
            pick = input("Select backup number: ").strip()
            if not (pick.isdigit() and 1 <= int(pick) <= len(files)):
                print("Invalid selection.")
                continue
            recs = read_backup(os.path.join(BACKUP_DIR, files[int(pick) - 1]))
            if recs is None:
                print("Invalid backup file. No data was changed.")
            elif input(f"Replace current records with {len(recs)} records? (y/n): ").lower() == "y":
                records = recs
                save_records(records)
                print(f"Restore successful: {len(records)} records recovered.")
            else:
                print("Restore cancelled.")
        elif choice == "6":
            print("Goodbye.")
            break
        else:
            print("Invalid choice.")


if __name__ == "__main__":
    try:
        main()
    except (EOFError, KeyboardInterrupt):
        sys.exit(0)