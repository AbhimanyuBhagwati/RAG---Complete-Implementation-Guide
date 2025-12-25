import requests
import os
import json
import time
from datetime import datetime
from tqdm import tqdm


HEADERS = {
    "User-Agent": "YourName your.email@example.com"  # CHANGE THIS!
}

# Companies to download (ticker: CIK)
COMPANIES = {
    # Big Tech
    "AAPL": "320193",
    "GOOGL": "1652044", 
    "MSFT": "789019",
    "AMZN": "1018724",
    "META": "1326801",
    "NVDA": "1045810",
    
    # EV & Auto
    "TSLA": "1318605",
    "F": "37996",
    "GM": "1467858",
    
    # Finance
    "JPM": "19617",
    "GS": "886982",
    "V": "1403161",
    
    # Retail
    "WMT": "104169",
    "TGT": "27419",
    "COST": "909832",
    
    # Healthcare
    "PFE": "78003",
    "JNJ": "200406",
    "UNH": "731766",
}

def get_company_filings(cik: str, form_type: str = "10-K"):
    """Get list of filings for a company."""
    # Pad CIK to 10 digits
    cik_padded = cik.zfill(10)
    url = f"https://data.sec.gov/submissions/CIK{cik_padded}.json"
    
    response = requests.get(url, headers=HEADERS)
    if response.status_code != 200:
        return []
    
    data = response.json()
    filings = []
    
    recent = data.get("filings", {}).get("recent", {})
    forms = recent.get("form", [])
    accessions = recent.get("accessionNumber", [])
    dates = recent.get("filingDate", [])
    primary_docs = recent.get("primaryDocument", [])
    
    for i, form in enumerate(forms):
        if form == form_type:
            filings.append({
                "form": form,
                "accession": accessions[i].replace("-", ""),
                "date": dates[i],
                "primary_doc": primary_docs[i],
                "cik": cik_padded
            })
    
    return filings[:5]  # Last 5 years

def download_filing(filing: dict, ticker: str, output_dir: str):
    """Download a single filing as HTML."""
    cik = filing["cik"]
    accession = filing["accession"]
    primary_doc = filing["primary_doc"]
    date = filing["date"]
    
    url = f"https://www.sec.gov/Archives/edgar/data/{cik}/{accession}/{primary_doc}"
    
    # Create filename
    year = date[:4]
    filename = f"{ticker}_{year}_10K.html"
    filepath = os.path.join(output_dir, filename)
    
    if os.path.exists(filepath):
        return filepath
    
    response = requests.get(url, headers=HEADERS)
    if response.status_code == 200:
        with open(filepath, 'w', encoding='utf-8') as f:
            f.write(response.text)
        return filepath
    
    return None

def main():
    output_dir = "data/sec_filings"
    os.makedirs(output_dir, exist_ok=True)
    
    all_filings = []
    
    print("Fetching filing metadata...")
    for ticker, cik in tqdm(COMPANIES.items()):
        filings = get_company_filings(cik)
        for f in filings:
            f["ticker"] = ticker
            all_filings.append(f)
        time.sleep(0.1)  # Be nice to SEC servers
    
    print(f"\nDownloading {len(all_filings)} filings...")
    downloaded = []
    
    for filing in tqdm(all_filings):
        filepath = download_filing(filing, filing["ticker"], output_dir)
        if filepath:
            downloaded.append({
                "ticker": filing["ticker"],
                "year": filing["date"][:4],
                "filepath": filepath,
                "accession": filing["accession"]
            })
        time.sleep(0.2)  # Rate limiting
    
    # Save metadata
    with open(os.path.join(output_dir, "metadata.json"), 'w') as f:
        json.dump(downloaded, f, indent=2)
    
    print(f"\nDownloaded {len(downloaded)} filings!")
    print(f"Location: {output_dir}/")

if __name__ == "__main__":
    main()
