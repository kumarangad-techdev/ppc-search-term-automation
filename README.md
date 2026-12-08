# Pinecrest PPC Search Term Reviewer

Reads a Google Ads search term report (CSV) and tells you which terms to
add as negatives, which to add as keywords, and which to monitor,
with a one-line reason for each.

## Run
python review_search_terms.py reports/search_terms_week1.csv

Output goes to the out/ folder. Rules (target ROAS, bad-intent words)
are in config.json. Optional AI second opinion: set ANTHROPIC_API_KEY
and add --llm.

## Files
- review_search_terms.py: the workflow
- config.json: rules you can edit
- reports/: input CSVs
- out/: results
- SOP.md: step-by-step guide for non-technical teammates
- answers.md: written answers
