"""Забирает максимальные цены ANRE на бензин 95 и дизель и пишет prices.json."""
import html, json, re, sys, urllib.request
from datetime import datetime, timezone

PAGES = {"petrol": "https://anre.md/benzina-95-3-2", "diesel": "https://anre.md/motorina-3-3"}
MONTHS = ["ianuarie", "februarie", "martie", "aprilie", "mai", "iunie", "iulie",
          "august", "septembrie", "octombrie", "noiembrie", "decembrie"]
DATE_RE = re.compile(r"^(\d{1,2})\s+(" + "|".join(MONTHS) + r")\s+(\d{4})", re.I)


def get(url):
    req = urllib.request.Request(url, headers={"User-Agent": "Mozilla/5.0 (fuel-calculator)"})
    with urllib.request.urlopen(req, timeout=40) as r:
        return r.read().decode("utf-8", "replace")


def latest(page):
    for row in re.findall(r"<tr[^>]*>(.*?)</tr>", page, re.S | re.I):
        cells = [html.unescape(re.sub(r"<[^>]+>", " ", c)) for c in re.findall(r"<td[^>]*>(.*?)</td>", row, re.S | re.I)]
        cells = [" ".join(c.split()) for c in cells if c.strip()]
        if len(cells) < 5:
            continue
        m = DATE_RE.match(cells[0])
        if not m:
            continue
        price = float(cells[-1].replace(".", "").replace(",", "."))
        if 8 < price < 80:
            mon = MONTHS.index(m.group(2).lower()) + 1
            return price, f"{int(m.group(1)):02d}.{mon:02d}.{m.group(3)}"
    raise ValueError("price table not found")


def main():
    out = {}
    for key, url in PAGES.items():
        price, date = latest(get(url))
        out[key] = price
        out[key + "_date"] = date
        print(key, price, date)
    out["date"] = out["petrol_date"]
    out["updated"] = datetime.now(timezone.utc).isoformat(timespec="minutes")
    with open("prices.json", "w", encoding="utf-8") as f:
        json.dump(out, f, ensure_ascii=False, indent=1)


if __name__ == "__main__":
    try:
        main()
    except Exception as e:  # старый prices.json остаётся как есть
        print("ERROR:", e)
        sys.exit(1)
