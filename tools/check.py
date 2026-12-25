"""Checks events.txt before it is published, and the lunar rules against known dates."""
import re
from datetime import date
from pathlib import Path
from lunar import ad, bs, find

text = Path(__file__).parent.with_name("events.txt").read_text()
last = None; days = {}; problems = []
for n, line in enumerate(text.splitlines(), 1):
    line = line.strip()
    if not line or line[0] == "#" or re.match(r"(format|updated|official|source|months) ", line): continue
    parts = [p.strip() for p in line.split("|")]
    try: day = date.fromisoformat(parts[0])
    except ValueError: problems.append(f"line {n}: bad date"); continue
    if last and day <= last: problems.append(f"line {n}: {day} is out of order or repeated")
    last = day
    if len(parts) not in (4, 6) or not all(parts): problems.append(f"line {n}: needs 4 or 6 filled parts")
    if not re.fullmatch(r"(holiday|national|festival|observance)( expected)?", parts[1]): problems.append(f"line {n}: unknown kind {parts[1]}")
    days[day] = parts
years = sorted({bs(d)[0] for d in days})
if len(days) < 100: problems.append("fewer than 100 days, the app will refuse this file")
print(f"{len(days)} days, BS {years[0]} to {years[-1]}")

# Official dates the rules must keep finding (BS month and day).
KNOWN = {
    2081: "Buddha 2 10,Janai 5 3,Teej 5 21,Ghatasthapana 6 17,Dashami 6 26,Laxmi 7 15,Bhai Tika 7 18,Chhath 7 22,Yomari 8 30,Sonam 10 17,Shivaratri 11 14,Gyalpo 11 16,Holi hills 11 29,Ghode 12 16",
    2082: "Buddha 1 29,Janai 4 24,Teej 5 10,Ghatasthapana 6 6,Dashami 6 16,Laxmi 7 3,Bhai Tika 7 6,Chhath 7 10,Yomari 8 18,Sonam 10 5,Shivaratri 11 3,Gyalpo 11 6,Holi hills 11 18,Ghode 12 4,Ram Navami 12 13",
    2083: "Buddha 1 18,Janai 5 12,Teej 5 29,Ghatasthapana 6 25,Dashami 7 4,Laxmi 7 22,Bhai Tika 7 25,Chhath 7 29,Yomari 9 9,Sonam 10 24,Shivaratri 11 22,Gyalpo 11 25,Holi hills 12 7,Ghode 12 23",
}
for year, known in KNOWN.items():
    found = find(year)
    for entry in known.split(","):
        name, month, day = entry.rsplit(" ", 2)
        if found[name][0] != ad(year, int(month) - 1, int(day)): problems.append(f"rule for {name} misses {year}")
print("\n".join(problems) or "No problems")
raise SystemExit(bool(problems))
