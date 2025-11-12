import argparse
import sys
import database
import analytics
import utils
def print_menu():
    print("\n=== Personalized Study Assistant ===")
    print("1. Add Study Session")
    print("2. View Study History")
    print("3. Generate Insights")
    print("4. View Subject Summary")
    print("5. Export Data to CSV")
    print("6. Delete a Session")
    print("7. Exit")
def add_flow():
    date_input = input(f"Enter date (YYYY-MM-DD) [default: {utils.today_str()}]: ").strip() or utils.today_str()
    if not utils.validate_date_str(date_input):
        print("Invalid date format.")
        return
    subject = input("Subject: ").strip()
    if not subject:
        print("Subject cannot be empty.")
        return
    try:
        hours = float(input("Hours studied: "))
        if hours <= 0:
            print("Enter a positive number.")
            return
    except ValueError:
        print("Invalid number.")
        return
    notes = input("Notes (optional): ").strip() or None
    database.add_session(date_input, subject, hours, notes)
    print("Session added!")
def view_history():
    rows = database.fetch_all_sessions()
    if not rows:
        print("No sessions yet.")
        return
    print("\nID | Date | Subject | Hours | Notes")
    print("-------------------------------------")
    for r in rows:
        print(f"{r['id']} | {r['date']} | {r['subject']} | {r['hours']} | {r['notes'] or ''}")
def generate_insights():
    print("\n=== Insights ===")
    print(f"Total Hours: {analytics.total_hours()}")
    print(f"Avg (Last 7 Days): {analytics.avg_last_n_days()} hrs/day")
    print(f"Current Streak: {analytics.current_streak()} days")
    print("\nTips:")
    for t in analytics.generate_tips():
        print(" -", t)
def show_subject_summary():
    print("\n=== Subject Summary ===")
    for s in analytics.subject_summary():
        print(f"{s['subject']}: {s['total_hours']} hrs")


def export_csv():
    path = input("Enter filename (default: study_export.csv): ").strip() or "study_export.csv"
    database.export_to_csv(path)
    print(f"Exported to {path}")
def delete_session():
    try:
        sid = int(input("Enter session ID to delete: "))
    except ValueError:
        print("Invalid ID.")
        return
    if database.delete_session(sid):
        print("Deleted.")
    else:
        print("Session not found.")
def main_loop():
    while True:
        print_menu()
        choice = input("Choose: ").strip()
        if choice == "1": add_flow()
        elif choice == "2": view_history()
        elif choice == "3": generate_insights()
        elif choice == "4": show_subject_summary()
        elif choice == "5": export_csv()
        elif choice == "6": delete_session()
        elif choice == "7":
            print("Goodbye!")
            break
        else:
            print("Invalid choice.")
if __name__ == "__main__":
    parser = argparse.ArgumentParser()
    parser.add_argument("--init-db", action="store_true", help="Initialize the DB and exit")
    args = parser.parse_args()

    if args.init_db:
        database.init_db()
        print("DB initialized at:", database.DB_PATH)
        sys.exit(0)

    try:
        main_loop()
    except KeyboardInterrupt:
        print("\nExiting...")
