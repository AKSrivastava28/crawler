import pandas as pd
from datetime import datetime

# -----------------------
# Config
# -----------------------
INPUT_CSV = "leads_raw_pubmed.csv"
OUTPUT_CSV = "ranked_leads.csv"

CURRENT_YEAR = datetime.now().year

# -----------------------
# Scoring functions
# -----------------------
def compute_score(row):
    score = 0
    reasons = []

    # 1. Scientific intent (keywords)
    keywords = str(row["keywords"]).lower()

    if "liver" in keywords or "toxicity" in keywords:
        score += 40
        reasons.append("Liver/toxicity research (+40)")

    if "3d" in keywords or "organ-on-chip" in keywords:
        score += 20
        reasons.append("3D / organ-on-chip models (+20)")

    # 2. Recency (publication year)
    year = row["publication_year"]
    if pd.notna(year):
        year = int(year)
        if year >= CURRENT_YEAR - 2:
            score += 20
            reasons.append("Recent publication (last 2 years) (+20)")
        elif year >= CURRENT_YEAR - 4:
            score += 10
            reasons.append("Moderately recent publication (+10)")

    # 3. Role seniority (basic heuristic)
    title = str(row["title"]).lower()

    if "director" in title or "head" in title or "vp" in title:
        score += 20
        reasons.append("Senior decision-maker role (+20)")
    elif "senior" in title:
        score += 10
        reasons.append("Senior scientist role (+10)")

    # Cap score at 100
    score = min(score, 100)

    return score, "; ".join(reasons)

# -----------------------
# Main
# -----------------------
def main():
    df = pd.read_csv(INPUT_CSV)

    scores = []
    reasons = []

    for _, row in df.iterrows():
        score, reason = compute_score(row)
        scores.append(score)
        reasons.append(reason)

    df["probability"] = scores
    df["reason"] = reasons

    # Sort by probability
    df = df.sort_values(by="probability", ascending=False).reset_index(drop=True)

    # Add rank
    df.insert(0, "rank", df.index + 1)

    df.to_csv(OUTPUT_CSV, index=False)
    print(f"Generated {OUTPUT_CSV} with {len(df)} ranked leads")

if __name__ == "__main__":
    main()
