# Pinecrest PPC Search Term Reviewer

Reads a Google Ads search term report (CSV) and tells you which terms to
add as negatives, which to add as keywords, and which to monitor,
with a one-line reason for each.

## Run
python review_search_terms.py reports/search_terms_week1.csv

Output goes to the out/ folder. Rules (target ROAS, bad-intent words)
are in config.json. For an optional Gemini second opinion, copy
`.env.example` to `.env`, add your Gemini API key, and run with `--llm`.
The key can also be supplied through the `GEMINI_API_KEY` or
`GOOGLE_API_KEY` environment variable. `.env` is ignored by Git. The model
defaults to `gemini-3.5-flash-lite`; set `GEMINI_MODEL` to change it.

## Files
- review_search_terms.py: the workflow
- config.json: rules you can edit
- reports/: input CSVs
- out/: results
- SOP.md: step-by-step guide for non-technical teammates
- answers.md: written answers
