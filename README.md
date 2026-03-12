
# PTIN Directory Crawler
```
██████╗ ████████╗██╗███╗   ██╗
██╔══██╗╚══██╔══╝██║████╗  ██║
██████╔╝   ██║   ██║██╔██╗ ██║
██╔═══╝    ██║   ██║██║╚██╗██║
██║        ██║   ██║██║ ╚████║
╚═╝        ╚═╝   ╚═╝╚═╝  ╚═══╝
```
Automated crawler for the **IRS PTIN Directory**.

This tool downloads the official IRS PTIN preparer listings, cleans the dataset, 
and exports it into structured formats suitable for:

- search indexes
- lead generation
- data analysis
- developer APIs
- static site directories

Source:
https://www.irs.gov/tax-professionals/ptin-information-and-the-freedom-of-information-act


## Architecture
```
IRS PTIN Page
      │
      ▼
State CSV Links
      │
      ▼
CSV Downloader
      │
      ▼
Data Cleaning
      │
      ▼
Structured Export
      │
 ┌─────────────┬─────────────┬─────────────┐
 ▼             ▼             ▼
MDX Files      JSON          CSV
```

## Features

- Crawls all **50 states + DC**
- Downloads official IRS PTIN CSV datasets
- Cleans inconsistent data formatting
- Normalizes phone numbers and websites
- Exports developer-friendly datasets


## Output

After running the crawler:
```
output/
├── alabama.mdx
├── california.mdx
├── new-york.mdx
├── states.json
├── all_preparers.json
├── firms_deduped.csv
└── index.mdx
```

### MDX

Each state exports a structured MDX dataset.

Example:
```
export const preparers = [
  {
    "fullName": "Edward Anderson Wills",
    "profession": "CPA",
    "phone": "(205) 251-1113",
    "city": "Birmingham",
    "state": "AL"
  }
]
```

## Setup

Create a virtual environment:
```
python3 -m venv venv
```
Activate it:
```
source venv/bin/activate
```
Install dependencies:
```
pip install -r requirements.txt
```

## Run the crawler
```
python src/ptin_to_mdx.py
```

## Data Source

IRS PTIN FOIA listing

https://www.irs.gov/tax-professionals/ptin-information-and-the-freedom-of-information-act


## License

This project is for research and data processing purposes.
All original data belongs to the IRS.
