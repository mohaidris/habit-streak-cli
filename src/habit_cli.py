import json
import sys
from datetime import date
from pathlib import Path

DEFAULT_DB = Path("data/habits.json")

def load_habits(db_path: Path) -> dict[str, list[str]]:
    if not db_path.exists(): return {}
    return json.loads(db_path.read_text(encoding="utf-8"))

def save_habits(db_path: Path, data: dict[str, list[str]]) -> None:
    if db_path.parent: db_path.parent.mkdir(parents=True, exist_ok=True)
    db_path.write_text(json.dumps(data, indent=2), encoding="utf-8")

def compute_streaks(iso_dates: list[str]) -> tuple[int, int]:
    if not iso_dates: return 0, 0
    days = sorted({date.fromisoformat(d) for d in iso_dates})
    longest = run = 1
    for i in range(1, len(days)):
        if (days[i] - days[i - 1]).days == 1: run += 1; longest = max(longest, run)
        else: run = 1
    current = 1 if (date.today() - days[-1]).days <= 1 else 0
    if current == 1:
        for i in range(len(days) - 1, 0, -1):
            if (days[i] - days[i - 1]).days == 1: current += 1
            else: break
    return current, longest

def main() -> None:
    args = sys.argv[1:]
    if not args or args[0] in ("-h", "--help"):
        print("Commands: add <habit> | check <habit> [YYYY-MM-DD] | status"); return
    data = load_habits(DEFAULT_DB)
    cmd = args[0]
    if cmd == "add" and len(args) >= 2:
        key = " ".join(args[1:]).strip()
        data.setdefault(key, []); save_habits(DEFAULT_DB, data); print(f"Tracking habit: {key}")
    elif cmd == "check" and len(args) >= 2:
        maybe_date = args[-1] if len(args) >= 3 and len(args[-1]) == 10 and args[-1][4] == "-" else None
        key = (" ".join(args[1:-1]) if maybe_date else " ".join(args[1:])).strip()
        day_str = maybe_date or date.today().isoformat(); date.fromisoformat(day_str)
        dates = data.setdefault(key, [])
        if day_str not in dates: dates.append(day_str); save_habits(DEFAULT_DB, data); print(f"Checked in {key} for {day_str}")
        else: print(f"Already checked in {key} for {day_str}")
    elif cmd == "status":
        if not data: print("No habits tracked yet."); return
        print(f"{\"HABIT\":<24} {\"TOTAL\":>6} {\"STREAK\":>8} {\"BEST\":>6}")
        print("-" * 48)
        for habit, dates in data.items():
            cur, best = compute_streaks(dates); print(f"{habit:<24} {len(dates):>6} {cur:>8} {best:>6}")
    else:
        print("Invalid arguments."); sys.exit(1)

if __name__ == "__main__": main()

# Helper command note: uncheck support can be added with a "uncheck <habit> [YYYY-MM-DD]" subcommand.
