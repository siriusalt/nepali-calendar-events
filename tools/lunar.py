"""Finds the dates of lunar festivals in a BS year from the positions of the sun and moon."""
import csv, sys
from pathlib import Path
from functools import lru_cache
from math import radians, sin
from datetime import date, datetime, timedelta, timezone
NPT = timezone(timedelta(hours=5, minutes=45))
CSV = Path(__file__).with_name("calendar_bs.csv")
MON = "Baisakh Jestha Ashadh Shrawan Bhadra Ashwin Kartik Mangsir Poush Magh Falgun Chaitra".split()
months = []; d = date(1918, 4, 13)
for r in list(csv.reader(open(CSV)))[1:]:
    r = list(map(int, r))
    for i, l in enumerate(r[1:]): months.append((r[0], i, d, l)); d += timedelta(l)
def bs(x):
    for y, i, s, l in months:
        if s <= x < s + timedelta(l): return y, i, (x - s).days + 1
def ad(y, i, n): return next(s for a, b, s, l in months if (a, b) == (y, i)) + timedelta(n - 1)
@lru_cache(None)
def lon(dt):
    jd = dt.timestamp() / 86400 + 2440587.5 + 70 / 86400; T = (jd - 2451545) / 36525; r = radians
    M = r(357.5291092 + 35999.0502909*T)
    sun = 280.46646 + 36000.76983*T + (1.914602 - .004817*T)*sin(M) + .019993*sin(2*M)
    Lp = 218.3164477 + 481267.88123421*T; D = r(297.8501921 + 445267.1114034*T)
    Mp = r(134.9633964 + 477198.8675055*T); F = r(93.2720950 + 483202.0175233*T)
    t = [(0,0,1,0,6.288774),(2,0,-1,0,1.274027),(2,0,0,0,.658314),(0,0,2,0,.213618),(0,1,0,0,-.185116),(0,0,0,2,-.114332),(2,0,-2,0,.058793),(2,-1,-1,0,.057066),(2,0,1,0,.053322),(2,-1,0,0,.045758),(0,1,-1,0,-.040923),(1,0,0,0,-.034720),(0,1,1,0,-.030383),(2,0,0,-2,.015327),(4,0,-1,0,.010675),(0,0,3,0,.010034),(4,0,-2,0,.008548)]
    return sun % 360, (Lp + sum(c*sin(a*D + b*M + m*Mp + f*F) for a, b, m, f, c in t)) % 360
def phase(dt): s, m = lon(dt); return (m - s) % 360
LUN = "Chaitra Vaishakha Jyeshtha Ashadha Shravana Bhadrapada Ashwin Kartika Margashirsha Pausha Magha Phalguna".split()
def lunations(y):
    t = datetime.combine(ad(y, 0, 1) - timedelta(40), datetime.min.time(), NPT); nm = []
    for _ in range(4 * 460):
        n = t + timedelta(hours=6)
        if phase(t) > 300 and phase(n) < 60:
            lo, hi = t, n
            for _ in range(25):
                mid = lo + (hi - lo) / 2
                if phase(mid) > 180: lo = mid
                else: hi = mid
            nm.append(hi)
        t = n
    sign = lambda t: int(((lon(t)[0] - 24.2) % 360) // 30)
    # A month in which the sun stays in one sign is an extra month and has no festivals.
    return [(LUN[(sign(s) + 1) % 12], s, e) for s, e in zip(nm, nm[1:]) if sign(s) != sign(e)]
# name: lunar month, tithi 1-30 counted from the new moon, hour it must be running
RULES = {
 "Mata Tirtha": ("Chaitra",30,6), "Ram Navami": ("Chaitra",9,6), "Chaite Dashain": ("Chaitra",8,6), "Chaite Chhath": ("Chaitra",6,17),
 "Akshaya": ("Vaishakha",3,6), "Buddha": ("Vaishakha",15,6), "Sithi": ("Jyeshtha",6,6), "Guru": ("Ashadha",15,6),
 "Gathemangal": ("Ashadha",29,12), "Nag": ("Shravana",5,6), "Janai": ("Shravana",15,6), "Janmashtami": ("Shravana",23,23.9),
 "Kushe": ("Shravana",30,6), "Teej": ("Bhadrapada",3,6), "Rishi": ("Bhadrapada",5,12), "Indra": ("Bhadrapada",14,6),
 "Jitiya": ("Bhadrapada",23,6), "Ghatasthapana": ("Ashwin",1,6), "Fulpati": ("Ashwin",7,12), "Ashtami": ("Ashwin",8,12),
 "Navami": ("Ashwin",9,8), "Dashami": ("Ashwin",10,12), "Kojagrat": ("Ashwin",15,18), "Kaag": ("Ashwin",28,6), "Laxmi": ("Ashwin",30,18.5),
 "Gobardhan": ("Kartika",1,8), "Bhai Tika": ("Kartika",2,8), "Chhath": ("Kartika",6,17), "Haribodhini": ("Kartika",11,12),
 "Bala": ("Kartika",29,6), "Bibaha": ("Margashirsha",5,6), "Yomari": ("Margashirsha",15,6), "Swasthani": ("Pausha",15,6),
 "Sonam": ("Magha",1,6), "Saraswati": ("Magha",5,6), "Shivaratri": ("Magha",29,23.9), "Gyalpo": ("Phalguna",1,6),
 "Holi hills": ("Phalguna",15,18), "Ghode": ("Phalguna",30,12)}
def find(y):
    first = ad(y, 0, 1); last = ad(y + 1, 0, 1) - timedelta(1); out = {}; ls = lunations(y)
    for name, (mon, tithi, hour) in RULES.items():
        for m, s, e in ls:
            if m != mon: continue
            def on(h):
                r = []
                for k in range(-1, 32):
                    day = s.date() + timedelta(k); t = datetime.combine(day, datetime.min.time(), NPT) + timedelta(hours=h)
                    if s <= t < e and int(phase(t) / 12) + 1 == tithi: r.append(day)
                return r
            # A short lunar day can miss the hour; then take the day it begins on.
            hits = on(hour) or sorted({x for h in range(24) for x in on(h)})[:1]
            for h in hits:
                if first <= h <= last: out.setdefault(name, []).append(h)
    return out
if __name__ == "__main__":
    for y in map(int, sys.argv[1:]):
        print(y)
        for n, ds in sorted(find(y).items(), key=lambda x: x[1]):
            print("  ", n.ljust(15), " / ".join(f"{x} {x:%a} {bs(x)[2]} {MON[bs(x)[1]]}" for x in ds))
