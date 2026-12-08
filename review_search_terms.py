#!/usr/bin/env python3
"""Pinecrest PPC search-term reviewer.
Usage: python review_search_terms.py reports/search_terms_weekN.csv [--llm]
Output: out/<name>_review.csv and out/<name>_summary.md. Rules live in config.json.
--llm (optional, needs GEMINI_API_KEY or GOOGLE_API_KEY): asks Gemini to judge only the 'MONITOR' terms."""
import csv, json, os, sys, urllib.request
from pathlib import Path

HERE = Path(__file__).parent

def load_local_env():
    """Load simple KEY=VALUE entries from .env without overriding shell values."""
    env_file = HERE / ".env"
    if not env_file.exists():
        return
    for line in env_file.read_text(encoding="utf-8").splitlines():
        line = line.strip()
        if not line or line.startswith("#") or "=" not in line:
            continue
        name, value = line.split("=", 1)
        name, value = name.strip(), value.strip()
        if len(value) >= 2 and value[0] == value[-1] and value[0] in ("'", '"'):
            value = value[1:-1]
        if name:
            os.environ.setdefault(name, value)

load_local_env()
CFG = json.loads((HERE / "config.json").read_text())
REQUIRED = ["Search term", "Campaign", "Clicks", "Cost (USD)", "Conversions", "Conv. value (USD)"]

def load(path):
    with open(path, newline="", encoding="utf-8-sig") as f:
        rows = list(csv.DictReader(f))
    missing = [c for c in REQUIRED if rows and c not in rows[0]]
    if missing:
        sys.exit(f"ERROR: CSV is missing columns: {missing}. Re-export the report.")
    out = []
    for i, r in enumerate(rows, start=2):
        try:
            out.append({"term": r["Search term"].strip().lower(), "campaign": r["Campaign"].strip(),
                        "clicks": int(float(r["Clicks"])), "cost": float(r["Cost (USD)"]),
                        "conv": float(r["Conversions"]), "value": float(r["Conv. value (USD)"])})
        except ValueError:
            print(f"WARNING: skipped row {i} (bad number): {r}")
    return out

def classify(r):
    roas = r["value"] / r["cost"] if r["cost"] else 0
    r["roas"] = round(roas, 2)
    flag = next((w for w in CFG["bad_intent_words"] if w in r["term"]), None)
    protected = any(w in r["term"] for w in CFG["never_negate_words"])

    if r["conv"] == 0:
        if flag and not protected:
            return "ADD NEGATIVE", "high", f'phrase negative "{flag}"', \
                f'${r["cost"]:.2f} spent, 0 sales; "{flag}" = {CFG["bad_intent_words"][flag]}.'
        if r["cost"] >= CFG["min_cost_to_negate_without_flag"] and not protected:
            return "MONITOR", "low", "", f'${r["cost"]:.2f} spent, 0 sales, no clear bad-intent word; needs a human look.'
        return "MONITOR", "low", "", f'0 sales but only ${r["cost"]:.2f} spent; too little data to act.'

    if r["conv"] >= CFG["min_conversions_to_add"] and roas >= CFG["target_roas"]:
        conf = "high" if r["conv"] >= CFG["high_confidence_conversions"] else "low"
        return "ADD KEYWORD", conf, "exact match", \
            f'{r["conv"]:.0f} sale(s), ROAS {roas:.1f}x vs target {CFG["target_roas"]}x' + \
            ("" if conf == "high" else "; only 1 sale so start with a small bid.")
    return "MONITOR", "low", "", f'{r["conv"]:.0f} sale(s) but ROAS {roas:.1f}x is below target {CFG["target_roas"]}x; keep, do not scale yet.'

def llm_second_opinion(r):
    key = os.environ.get("GEMINI_API_KEY") or os.environ.get("GOOGLE_API_KEY")
    if not key:
        return None
    prompt = (f'Online camping gear store (tents, stoves, sleeping bags, trekking poles). Search term: "{r["term"]}", '
              f'campaign {r["campaign"]}, {r["clicks"]} clicks, ${r["cost"]} cost, {r["conv"]} conversions. '
              'Reply with one line: NEGATIVE, KEYWORD or KEEP, then a dash and a reason under 15 words.')
    model = os.environ.get("GEMINI_MODEL", "gemini-3.5-flash-lite")
    req = urllib.request.Request(
        f"https://generativelanguage.googleapis.com/v1beta/models/{model}:generateContent",
        data=json.dumps({
            "contents": [{"role": "user", "parts": [{"text": prompt}]}],
            "generationConfig": {"maxOutputTokens": 100, "temperature": 0.2},
        }).encode(),
        headers={"x-goog-api-key": key, "content-type": "application/json"},
    )
    try:
        data = json.load(urllib.request.urlopen(req, timeout=30))
        parts = data.get("candidates", [{}])[0].get("content", {}).get("parts", [])
        answer = "\n".join(part.get("text", "") for part in parts if part.get("text"))
        return answer.strip() or "(AI check returned no text)"
    except Exception as e:
        return f"(AI check failed: {e})"

def main():
    if len(sys.argv) < 2:
        sys.exit(__doc__)
    path, use_llm = Path(sys.argv[1]), "--llm" in sys.argv
    rows = load(path)
    for r in rows:
        r["action"], r["confidence"], r["suggested"], r["reason"] = classify(r)
        r["ai_opinion"] = llm_second_opinion(r) if use_llm and r["action"] == "MONITOR" else ""
    order = {"ADD NEGATIVE": 0, "ADD KEYWORD": 1, "MONITOR": 2}
    rows.sort(key=lambda r: (order[r["action"]], -r["cost"]))

    out = HERE / "out"; out.mkdir(exist_ok=True)
    cols = ["term", "campaign", "clicks", "cost", "conv", "value", "roas", "action", "confidence", "suggested", "reason", "ai_opinion"]
    with open(out / f"{path.stem}_review.csv", "w", newline="") as f:
        w = csv.DictWriter(f, fieldnames=cols); w.writeheader()
        w.writerows({c: r[c] for c in cols} for r in rows)

    neg = [r for r in rows if r["action"] == "ADD NEGATIVE"]
    add = [r for r in rows if r["action"] == "ADD KEYWORD"]
    mon = [r for r in rows if r["action"] == "MONITOR"]
    L = [f"# Search term review: {path.stem}", "",
         f"{len(rows)} terms reviewed. Wasted spend to cut: **${sum(r['cost'] for r in neg):.2f}** across {len(neg)} negatives. "
         f"{len(add)} keywords to add, {len(mon)} to monitor.", ""]
    for title, grp in (("Add as negative keywords", neg), ("Add as new keywords", add), ("Monitor (human decides)", mon)):
        L += [f"## {title}", ""]
        L += [f"- **{r['term']}** ({r['campaign']}): {r['reason']}" + (f" Suggest: {r['suggested']}." if r['suggested'] else "")
              + (f" AI: {r['ai_opinion']}" if r['ai_opinion'] else "") for r in grp] or ["- none"]
        L.append("")
    (out / f"{path.stem}_summary.md").write_text("\n".join(L))
    print("\n".join(L)); print(f"Saved to {out}/")

if __name__ == "__main__":
    main()
