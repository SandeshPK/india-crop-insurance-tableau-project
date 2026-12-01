"""
Fully automatic PMFBY state-wise data collector (no input needed).

How it works
------------
The API response is encrypted and decoded by the site's own JavaScript, so we let the
site do that. For every Year x Season combination this script:
  1. opens the dashboard page in a real browser,
  2. rewrites the page's own request to getAdminDashboardStateWiseReport so it asks for
     that year / season / scheme (the site then decrypts and renders the table itself),
  3. reads the rendered table and appends it to a CSV.

Setup (once):
    pip install playwright pandas
    (uses your installed Microsoft Edge; for Playwright's Chromium instead run
     `playwright install chromium` and set BROWSER_CHANNEL = None)

Run:
    python scrape_pmfby_auto.py

Output:
    pmfby_statewise.csv       all years/seasons combined (saved after every combination)
"""

import re
import sys
import time
from pathlib import Path
from urllib.parse import parse_qs, urlencode, urlparse, urlunparse

import pandas as pd
from playwright.sync_api import TimeoutError as PlaywrightTimeout
from playwright.sync_api import sync_playwright

# ----------------------------- configuration -----------------------------
PAGE_URL = "https://pmfby.gov.in/adminStatistics/dashboard"
API_MATCH = "**/goiConfig/getAdminDashboardStateWiseReport*"
API_NAME = "getAdminDashboardStateWiseReport"

YEARS = range(2018, 2027)                       # PMFBY started in 2016; empty years are skipped
SEASONS = {"01": "Kharif", "02": "Rabi"}        # season codes
SCHEMES = {"04": "PMFBY"}                       # scheme codes (add more if you find them)

OUTPUT_CSV = "pmfby_statewise_2018-2026.csv"
HEADLESS = False                                # set True to hide the browser window
BROWSER_CHANNEL = "msedge"                      # "chrome", "msedge", or None (Playwright Chromium)
LOAD_TIMEOUT_MS = 60_000
TABLE_WAIT_SECONDS = 30
PAUSE_BETWEEN = 1.0

COLUMNS = [
    "S_No", "State_UT", "Notified_Districts", "Insurance_Units", "Farmers",
    "Application_Loanee", "Application_Non_Loanee", "Area_Insured_Thousand_Ha", "Farmers_Premium_Lac",
    "State_Premium_Lac", "GOI_Premium_Lac", "Sum_Insured_Lac", "Gender_Male_Pct",
    "Gender_Female_Pct", "Gender_Others_Pct", "Category_SC_Pct", "Category_ST_Pct",
    "Category_OBC_Pct", "Category_GEN_Pct", "Farmer_Marginal_Pct", "Farmer_Small_Pct",
    "Farmer_Others_Pct", "Claim_Prevented_Sowing", "Claim_Localized", "Claim_Mid_Term",
    "Claim_Yield_Based", "Claim_Post_Harvest", "Claim_WBCIS", "Total_Claim_Paid_Lac",
    "Total_Farmer_Benefit_Actual",
]
KEY = ["Year", "Season", "Scheme", "State_UT"]

ROWS_JS = (
    "trs => trs.map(tr => Array.from(tr.querySelectorAll('th,td')).map(c => c.innerText.trim()))"
)


# ------------------------------- helpers ---------------------------------
def extract_rows(page):
    """Return table rows that look like data rows (serial number + state + values)."""
    rows = page.eval_on_selector_all("table tr", ROWS_JS)
    data = []
    for cells in rows:
        if cells and cells[0].isdigit() and len(cells) >= len(COLUMNS):
            cells = cells[: len(COLUMNS)]
            data.append([cells[0], cells[1]] + [c.replace(",", "").strip() for c in cells[2:]])
    return data


def wait_for_stable_table(page):
    """Wait until data rows appear and the row count stops changing."""
    deadline = time.time() + TABLE_WAIT_SECONDS
    last_count, stable = -1, 0
    data = []
    while time.time() < deadline:
        data = extract_rows(page)
        count = len(data)
        if count > 0 and count == last_count:
            stable += 1
            if stable >= 2:
                return data
        else:
            stable = 0
        last_count = count
        time.sleep(1)
    return data


def make_route_handler(current):
    def handler(route):
        url = urlparse(route.request.url)
        query = {k: v[0] for k, v in parse_qs(url.query, keep_blank_values=True).items()}
        query["year"] = current["year"]
        query["seasonCode"] = current["season_code"]
        query["schemeCode"] = current["scheme_code"]
        query.setdefault("isCombined", "1")
        new_url = urlunparse(url._replace(query=urlencode(query)))
        route.continue_(url=new_url)
    return handler


def save(new_df):
    if Path(OUTPUT_CSV).exists():
        old = pd.read_csv(OUTPUT_CSV, dtype={"Year": str})
        combined = pd.concat([old, new_df], ignore_index=True)
    else:
        combined = new_df
    combined["Year"] = combined["Year"].astype(str)
    combined = combined.drop_duplicates(subset=KEY, keep="last")
    combined = combined.sort_values(["Year", "Season", "Scheme", "S_No"]).reset_index(drop=True)
    combined.to_csv(OUTPUT_CSV, index=False, encoding="utf-8")
    return combined


def build_frame(data, year, season, scheme):
    df = pd.DataFrame(data, columns=COLUMNS)
    df.insert(0, "Scheme", scheme)
    df.insert(0, "Season", season)
    df.insert(0, "Year", str(year))
    for col in df.columns:
        if col not in ("Year", "Season", "Scheme", "State_UT"):
            df[col] = pd.to_numeric(df[col], errors="coerce")
    return df


# -------------------------------- main -----------------------------------
def main():
    current = {"year": "", "season_code": "", "scheme_code": ""}
    summary = []
    previous_signature = None

    with sync_playwright() as p:
        launch_args = {"headless": HEADLESS}
        if BROWSER_CHANNEL:
            launch_args["channel"] = BROWSER_CHANNEL
        browser = p.chromium.launch(**launch_args)
        context = browser.new_context(viewport={"width": 1280, "height": 720})
        page = context.new_page()
        page.route(API_MATCH, make_route_handler(current))

        for scheme_code, scheme_name in SCHEMES.items():
            for year in YEARS:
                for season_code, season_name in SEASONS.items():
                    label = f"{year} {season_name} {scheme_name}"
                    current.update(year=str(year), season_code=season_code, scheme_code=scheme_code)
                    print(f"Fetching {label} ...", end=" ", flush=True)

                    status = None
                    try:
                        with page.expect_response(
                            lambda r: API_NAME in r.url, timeout=LOAD_TIMEOUT_MS
                        ) as resp_info:
                            page.goto(PAGE_URL, wait_until="domcontentloaded")
                        status = resp_info.value.status
                    except PlaywrightTimeout:
                        print("FAILED: the page never called the API (page layout may have changed)")
                        summary.append((label, 0, "no API call"))
                        continue

                    if status != 200:
                        print(f"HTTP {status}")
                        summary.append((label, 0, f"HTTP {status}"))
                        continue

                    data = wait_for_stable_table(page)
                    if not data:
                        print("no rows (no data for this combination)")
                        summary.append((label, 0, "empty"))
                        time.sleep(PAUSE_BETWEEN)
                        continue

                    signature = tuple(tuple(r[1:6]) for r in data)
                    note = ""
                    if signature == previous_signature:
                        note = "  WARNING: identical to previous combination; filter may not have applied"
                    previous_signature = signature

                    df = build_frame(data, year, season_name, scheme_name)
                    combined = save(df)
                    print(f"{len(df)} rows (file total {len(combined)}){note}")
                    summary.append((label, len(df), "ok" if not note else "check"))
                    time.sleep(PAUSE_BETWEEN)

        browser.close()

    print("\nSummary")
    print("-" * 50)
    for label, n, state in summary:
        print(f"{label:<28}{n:>5}  {state}")

    if not Path(OUTPUT_CSV).exists():
        print("\nNo data was saved. See the messages above.")
        sys.exit(1)
    print(f"\nDone. Data saved to {OUTPUT_CSV}")


if __name__ == "__main__":
    main()