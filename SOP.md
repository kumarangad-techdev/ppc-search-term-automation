# SOP: Weekly Search Term Review (Pinecrest Outdoor)
**Time: about 15 minutes. Owner: PPC/marketing team. No coding needed.**

## Before you start (one time)
Install Python 3 from python.org. Put the `ppc-reviewer` folder on your computer.

## Every week
1. In Google Ads, open **Reports > Search terms**. Set the date range to **Last 7 days**.
2. Download as **CSV**. Make sure the columns are: Search term, Campaign, Clicks, Cost (USD), Conversions, Conv. value (USD).
3. Save the file in the `reports` folder as `search_terms_weekN.csv` (N = week number).
4. Open Terminal (Mac) or Command Prompt (Windows) in the folder and run:
   `python review_search_terms.py reports/search_terms_weekN.csv`
5. Open `out/search_terms_weekN_summary.md` (readable) or `..._review.csv` (for Excel).

## Act on the results
- **ADD NEGATIVE:** In Google Ads add the suggested word as a *phrase match* negative. Before saving, search your account to check the word will not block good terms (e.g. "free shipping").
- **ADD KEYWORD:** Add as *exact match* in the same campaign. "Low confidence" (1 sale) = use a small bid.
- **MONITOR:** Look at it yourself. No action needed automatically.

## If something looks wrong
- "Missing columns" error: re-export the report and check the column names.
- Setting changes (target return, bad words): edit `config.json`. Ask the PPC lead first.
- Optional Gemini second opinion on MONITOR terms: copy `.env.example` to `.env`, add your Gemini API key, and add `--llm` to the command. You can also set `GEMINI_API_KEY` or `GOOGLE_API_KEY` in your environment.
