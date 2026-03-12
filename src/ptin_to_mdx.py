import csv
import io
import json
import re
from collections import defaultdict
from pathlib import Path

import requests
from bs4 import BeautifulSoup

IRS_URL = "https://www.irs.gov/tax-professionals/ptin-information-and-the-freedom-of-information-act"
OUTPUT_DIR = Path("output")
HEADERS = {"User-Agent": "Mozilla/5.0 (compatible; PTIN-Exporter/1.0)"}


def safe_get(url: str) -> requests.Response:
    r = requests.get(url, headers=HEADERS, timeout=60)
    r.raise_for_status()
    return r


def clean_text(value: str) -> str:
    if value is None:
        return ""
    return re.sub(r"\s+", " ", str(value).strip())


def title_case(value: str) -> str:
    value = clean_text(value)
    if not value:
        return ""
    return " ".join(part.capitalize() for part in value.split())


def slugify(value: str) -> str:
    value = clean_text(value).lower()
    value = re.sub(r"[^a-z0-9]+", "-", value)
    return value.strip("-")


def clean_phone(value: str) -> str:
    value = clean_text(value)
    digits = re.sub(r"\D", "", value)
    if len(digits) == 10:
        return f"({digits[:3]}) {digits[3:6]}-{digits[6:]}"
    return value


def clean_website(value: str) -> str:
    value = clean_text(value)
    if not value:
        return ""
    if not value.startswith(("http://", "https://")):
        return f"https://{value}"
    return value


def get_state_links():
    html = safe_get(IRS_URL).text
    soup = BeautifulSoup(html, "html.parser")
    table = soup.select_one("table.complex-table")
    if not table:
        raise RuntimeError("Could not find state table on IRS page.")

    links = []
    for a in table.select("a[href$='.csv']"):
        state = clean_text(a.get_text())
        href = clean_text(a.get("href", ""))
        if state and href:
            links.append((state, href))
    return links


def download_csv_rows(url: str):
    text = safe_get(url).content.decode("utf-8-sig", errors="replace")
    return list(csv.DictReader(io.StringIO(text)))


def build_record(row: dict):
    first_name = title_case(row.get("First_NAME", ""))
    middle_name = title_case(row.get("MIDDLE_NAME", ""))
    last_name = title_case(row.get("LAST_NAME", ""))
    suffix = clean_text(row.get("SUFFIX", ""))
    full_name = " ".join(
        part for part in [first_name, middle_name, last_name, suffix] if part
    )

    return {
        "fullName": full_name,
        "firstName": first_name,
        "middleName": middle_name,
        "lastName": last_name,
        "suffix": suffix,
        "dba": clean_text(row.get("DBA", "")),
        "profession": clean_text(row.get("PROFESSION", "")),
        "afspIndicator": clean_text(row.get("AFSP_Indicator", "")),
        "phone": clean_phone(row.get("BUS_PHNE_NBR", "")),
        "website": clean_website(row.get("WEBSITE", "")),
        "address": {
            "line1": clean_text(row.get("BUS_ADDR_LINE1", "")),
            "line2": clean_text(row.get("BUS_ADDR_LINE2", "")),
            "line3": clean_text(row.get("BUS_ADDR_LINE3", "")),
            "city": title_case(row.get("BUS_ADDR_CITY", "")),
            "state": clean_text(row.get("BUS_ST_CODE", "")),
            "zip": clean_text(row.get("BUS_ADDR_ZIP", "")),
            "country": clean_text(row.get("BUS_CNTRY_CDE", "")),
        },
    }


def write_mdx(state_name: str, source_url: str, records: list[dict]):
    path = OUTPUT_DIR / f"{slugify(state_name)}.mdx"
    frontmatter = "\n".join(
        [
            "---",
            f'title: "{state_name} PTIN Directory"',
            f'state: "{state_name}"',
            f"recordCount: {len(records)}",
            f'sourceCsv: "{source_url}"',
            "---",
            "",
        ]
    )
    content = frontmatter + "export const preparers = " + json.dumps(records, indent=2) + "\n"
    path.write_text(content, encoding="utf-8")


def write_json(filename: str, data):
    path = OUTPUT_DIR / filename
    path.write_text(json.dumps(data, indent=2, ensure_ascii=False), encoding="utf-8")


def write_index(states: list[dict]):
    path = OUTPUT_DIR / "index.mdx"
    content = (
        "---\n"
        'title: "PTIN Directory Index"\n'
        f'sourcePage: "{IRS_URL}"\n'
        "---\n\n"
        "export const states = "
        + json.dumps(states, indent=2)
        + "\n"
    )
    path.write_text(content, encoding="utf-8")


def write_deduped_firms_csv(all_records: list[dict]):
    grouped = defaultdict(lambda: {"states": set(), "phones": set(), "websites": set(), "count": 0})

    for record in all_records:
        dba = clean_text(record.get("dba", ""))
        address = record.get("address", {})
        city = clean_text(address.get("city", ""))
        state = clean_text(address.get("state", ""))
        phone = clean_text(record.get("phone", ""))
        website = clean_text(record.get("website", ""))

        if not dba:
            continue

        key = (dba.lower(), city.lower(), state.lower())
        grouped[key]["dba"] = dba
        grouped[key]["city"] = city
        grouped[key]["state"] = state
        grouped[key]["states"].add(state)
        if phone:
            grouped[key]["phones"].add(phone)
        if website:
            grouped[key]["websites"].add(website)
        grouped[key]["count"] += 1

    path = OUTPUT_DIR / "firms_deduped.csv"
    with path.open("w", newline="", encoding="utf-8") as f:
        writer = csv.DictWriter(
            f,
            fieldnames=[
                "dba",
                "city",
                "state",
                "preparerCount",
                "phones",
                "websites",
            ],
        )
        writer.writeheader()
        for _, data in sorted(grouped.items(), key=lambda item: (-item[1]["count"], item[1]["dba"])):
            writer.writerow(
                {
                    "dba": data["dba"],
                    "city": data["city"],
                    "state": data["state"],
                    "preparerCount": data["count"],
                    "phones": " | ".join(sorted(data["phones"])),
                    "websites": " | ".join(sorted(data["websites"])),
                }
            )


def main():
    OUTPUT_DIR.mkdir(exist_ok=True)

    state_links = get_state_links()
    index_entries = []
    all_records = []

    for state_name, csv_url in state_links:
        print(f"Processing {state_name}...")
        rows = download_csv_rows(csv_url)
        records = [build_record(row) for row in rows]

        write_mdx(state_name, csv_url, records)
        write_json(f"{slugify(state_name)}.json", records)

        index_entries.append(
            {
                "state": state_name,
                "slug": slugify(state_name),
                "recordCount": len(records),
                "sourceCsv": csv_url,
            }
        )
        all_records.extend(records)

    write_index(index_entries)
    write_json("all_preparers.json", all_records)
    write_json("states.json", index_entries)
    write_deduped_firms_csv(all_records)

    print(f"Done. Wrote {len(index_entries)} state files plus JSON and deduped CSV to {OUTPUT_DIR}/")


if __name__ == "__main__":
    main()
