# Nepali calendar events

`events.txt` lists Nepali holidays and festivals. The calendar app includes a copy and checks this one about once a week.

## Updating

1. Edit `events.txt`. The notes at its top explain the format. Set `updated` to today's date.
2. Run `python3 tools/check.py`.
3. Commit and push.

When the government publishes a new year's list, correct that year's dates, remove `expected`, and change `official` and `source`. On 1 Baisakh, remove the oldest year and add the next one, so the file always has two past years, this year and the next.

`python3 tools/lunar.py 2085` calculates the lunar festivals of a year. Mark them `expected` until they are official. Eid dates are not calculated.

## Sources

- 2083: [Ministry of Home Affairs](https://moha.gov.np/en/page/government-and-public-holidays-in-2083) and [Nepalical](https://nepalical.com/festivals).
- 2082: [CollegeNP](https://www.collegenp.com/article/list-of-public-holidays-of-nepal-2082), [Pradhan & Associates](https://pradhanlaw.com/publications/list-of-public-holidays-2082-bs-202526-ad) and [Hamro Patro](https://www.hamropatro.com/nepali-public-holidays/2082).
- 2081: [CollegeNP](https://www.collegenp.com/article/list-of-public-holidays-in-nepal-2081-bs-2024-2025-ad) and [Hamro Patro](https://www.hamropatro.com/nepali-public-holidays/2081).
- Festivals that are not public holidays in 2081 and 2082, and all moving dates in 2084, are calculated.
- BS month lengths: [nepali-datetime](https://github.com/amitgaru/nepali-datetime), licence in `tools/calendar_license.txt`.
