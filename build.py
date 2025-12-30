from Bio import Entrez
import pandas as pd
import time

Entrez.email = "oasis28042004@gmail.com"

KEYWORDS = [
    "drug-induced liver injury",
    "3D cell culture",
    "organ-on-chip",
    "hepatic toxicity",
    "in vitro toxicology"
]

MAX_PAPERS_PER_KEYWORD = 6
rows = []

def extract_year(pub_date):
    if "Year" in pub_date:
        return pub_date["Year"]
    if "MedlineDate" in pub_date:
        return pub_date["MedlineDate"].split(" ")[0]
    return None

for keyword in KEYWORDS:
    with Entrez.esearch(
        db="pubmed",
        term=keyword,
        sort="date",
        retmax=MAX_PAPERS_PER_KEYWORD
    ) as handle:
        record = Entrez.read(handle)

    pmids = record.get("IdList", [])

    for pmid in pmids:
        with Entrez.efetch(db="pubmed", id=pmid, rettype="xml") as fetch:
            records = Entrez.read(fetch)

        if "PubmedArticle" not in records:
            continue

        paper = records["PubmedArticle"][0]
        article = paper["MedlineCitation"]["Article"]
        authors = article.get("AuthorList", [])

        if not authors:
            continue

        author = authors[0]

        if "ForeName" not in author or "LastName" not in author:
            continue

        name = f"{author['ForeName']} {author['LastName']}"

        affiliation = ""
        if author.get("AffiliationInfo"):
            affiliation = author["AffiliationInfo"][0].get("Affiliation", "")

        pub_date = article["Journal"]["JournalIssue"]["PubDate"]
        pub_year = extract_year(pub_date)

        rows.append({
            "name": name,
            "title": "Research Scientist",
            "company": affiliation[:80],
            "person_location": "",
            "company_hq": "",
            "keywords": keyword,
            "publication_year": pub_year,
            "source": "PubMed"
        })

        time.sleep(0.3)

df = pd.DataFrame(rows)
df.to_csv("leads_raw_pubmed.csv", index=False)

print(f"Saved {len(df)} rows to leads_raw_pubmed.csv")
