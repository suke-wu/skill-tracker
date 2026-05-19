"""Terminal ASCII rendering for skill-tracker (rtk gain style)."""

import sys


def _bar(value, max_value, width=20):
    if max_value == 0:
        return ""
    filled = int(width * value / max_value)
    return "█" * filled + "░" * (width - filled)


def render_stats(data):
    if not data or data.get("total_calls", 0) == 0:
        print("No skill usage data yet.")
        print("Make sure skill-tracker is initialized: skill-tracker init -g")
        return

    print("Skill Tracker - Usage Overview")
    print("=" * 50)
    print(f"Total calls:       {data['total_calls']}")
    print(f"Unique skills:     {data['unique_skills']}")
    print(f"Unique projects:   {data['unique_projects']}")
    print(f"First call:        {data.get('first_call', 'N/A')[:10]}")
    print(f"Last call:         {data.get('last_call', 'N/A')[:10]}")

    by_type = data.get("by_type", [])
    if by_type:
        print()
        total = sum(t["count"] for t in by_type)
        print("By Type:")
        for t in by_type:
            pct = t["count"] * 100 // total if total else 0
            print(f"  {t['skill_type']:10s} {t['count']:>5d} ({pct:2d}%) {_bar(t['count'], total, 15)}")


def render_top(data, n=10):
    if not data:
        print("No data.")
        return

    print(f"Top {n} Skills")
    print("-" * 70)
    print(f"{'#':>3s}  {'Skill':35s} {'Type':8s} {'Count':>6s} {'%':>5s} Bar")
    print("-" * 70)

    max_count = max(d["count"] for d in data) if data else 1
    for i, d in enumerate(data, 1):
        name = d["skill_name"][:35]
        print(f"{i:>3d}  {name:35s} {d['skill_type']:8s} {d['count']:>6d} {d['pct']:>5.1f} {_bar(d['count'], max_count, 10)}")


def render_recent(data):
    if not data:
        print("No data.")
        return

    print("Recent Calls")
    print("-" * 80)
    print(f"{'Time':20s} {'Skill':30s} {'Project':12s} {'Type':8s} {'Status':6s}")
    print("-" * 80)

    for d in data:
        ts = d["timestamp"][:19] if d["timestamp"] else ""
        name = d["skill_name"][:30]
        proj = d["project_name"][:12]
        status = "OK" if d["success"] else "FAIL"
        print(f"{ts:20s} {name:30s} {proj:12s} {d['skill_type']:8s} {status:6s}")


def render_daily_weekly(data, period="daily"):
    if not data:
        print("No data.")
        return

    label = "Day" if period == "daily" else "Week"
    print(f"Usage by {label}")
    print("-" * 50)

    max_count = max(d["count"] for d in data) if data else 1
    for d in reversed(data):
        key = d.get("date", d.get("week", ""))
        bar = _bar(d["count"], max_count, 25)
        print(f"  {key:14s} {d['count']:>4d} {bar}")


def render_by_project(data):
    if not data:
        print("No data.")
        return

    print("Usage by Project")
    print("-" * 70)
    print(f"{'Project':20s} {'Count':>6s} {'%':>5s} Skills")
    print("-" * 70)

    for d in data:
        skills = d.get("skills", "")[:40]
        print(f"  {d['project_name']:20s} {d['count']:>6d} {d['pct']:>5.1f} {skills}")


def render_by_type(data):
    if not data:
        print("No data.")
        return

    total = sum(d["count"] for d in data)
    print("Usage by Type")
    print("-" * 50)
    max_count = max(d["count"] for d in data) if data else 1
    for d in data:
        bar = _bar(d["count"], max_count, 20)
        print(f"  {d['skill_type']:10s} {d['count']:>6d} ({d['pct']:5.1f}%) {bar}")
