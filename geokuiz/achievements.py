"""Achievement & leaderboard mingguan."""

from datetime import date

from . import config, db


def _all_records():
    result = []
    for day, users in config.load_scores().items():
        for chat_id, record in users.items():
            result.append((day, chat_id, record))
    return result


def weekly():
    today = date.today()
    year, week, _ = today.isocalendar()
    rows = []
    for day, chat_id, record in _all_records():
        try:
            y, w, _ = date.fromisoformat(day).isocalendar()
        except ValueError:
            continue
        if y == year and w == week:
            rows.append((chat_id, record))
    totals = {}
    for chat_id, record in rows:
        entry = totals.setdefault(chat_id, {
            "name": record.get("name", "?"), "correct": 0, "total": 0, "boss": 0
        })
        entry["name"] = record.get("name", entry["name"])
        entry["correct"] += record.get("correct", 0)
        entry["total"] += record.get("total", 0)
        entry["boss"] += record.get("boss", 0)
    return sorted(totals.items(), key=lambda item: (-item[1]["correct"], -item[1]["total"]))


def weekly_text():
    rows = weekly()
    if not rows:
        return "🏆 Leaderboard mingguan masih kosong."
    lines = [f"🏆 LEADERBOARD MINGGU {date.today().isocalendar()[1]}"]
    for index, (_, record) in enumerate(rows[:10], 1):
        lines.append(f"{index}. {record['name']} — {record['correct']}/{record['total']}")
    return "\n".join(lines)


def badges(chat_id):
    earned = []
    correct = 0
    boss = 0
    for _, owner, record in _all_records():
        if owner == str(chat_id):
            correct += record.get("correct", 0)
            boss += record.get("boss", 0)
    if correct >= 1:
        earned.append("Pemula — 1 jawaban benar")
    if correct >= 10:
        earned.append("Penjelajah — 10 jawaban benar")
    if correct >= 50:
        earned.append("Ahli Geografi — 50 jawaban benar")
    if boss >= 1:
        earned.append("Boss Slayer — mengalahkan boss")
    if str(chat_id) in config.subscribers():
        earned.append("Pagi — notif 04.50 aktif")
    if not earned:
        return "🏅 Belum ada badge. Main dulu ya!"
    return "🏅 BADGE KAMU:\n" + "\n".join(f"• {item}" for item in earned)
