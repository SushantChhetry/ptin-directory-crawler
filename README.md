# PTIN Directory Crawler

A Python crawler that downloads IRS PTIN preparer data by state, cleans it, and exports it into structured MDX, JSON, and CSV datasets.

Source:
https://www.irs.gov/tax-professionals/ptin-information-and-the-freedom-of-information-act


## What This Tool Does

1. Crawls the IRS PTIN FOIA page
2. Extracts all state CSV links
3. Downloads the CSV datasets
4. Cleans and normalizes the records
5. Exports structured files


## Setup

Create virtual environment

python3 -m venv venv


Activate it

source venv/bin/activate


Install dependencies

pip install -r requirements.txt


## Run the crawler

python src/ptin_to_mdx.py


## Output

Generated files will appear in:

output/


Example structure:

output/
alabama.mdx
alabama.json
california.mdx
california.json
states.json
all_preparers.json
firms_deduped.csv
index.mdx


## Data Source

IRS PTIN FOIA listing

https://www.irs.gov/tax-professionals/ptin-information-and-the-freedom-of-information-act


## Notes

The IRS updates the dataset periodically.  
The crawler always pulls the latest data from the official IRS source.


## License

This project is for research and data processing purposes.  
All original data belongs to the IRS.
