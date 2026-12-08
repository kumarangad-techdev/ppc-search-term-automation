# Written answers

**1. Where would it give a wrong answer, and how would a teammate catch it?**
The rules read words, not meaning. A negative like "free" would also block "free shipping tent", and one week of data can mislead: a term with 1 sale may be luck, and a term with 0 sales may just be unlucky. It also does not know profit margins, so a 3x ROAS target may be too high or too low. A teammate catches this by checking each suggested negative in Google Ads search terms before applying it (the SOP requires this), by treating "low confidence" rows as a small test, and by reviewing the MONITOR list each week. Protected brand/product words in config.json stop the tool from ever negating our own names.

**2. How much time would it save per week? (assumptions stated)**
By hand, a reviewer reads each term, checks cost and conversions, decides, and writes a reason. A real account usually has about 300 search terms per week; at roughly 20 seconds each that is about 100 minutes. With the tool, running takes 1 minute and a human check of the output takes about 15 minutes, so about 85 minutes saved per week, around 73 hours per year. My assumptions (300 terms, 20 sec each) should be replaced with the team's real numbers.

**3. What would I build next, and why?**
A weekly automation in n8n or Make that pulls the search term report from the Google Ads API on a schedule, runs this logic, and posts the summary to Slack or email with an approve button that applies the negatives. This removes the manual download step and makes the review run every week without anyone remembering. After that, I would add a feedback log of which suggestions the team accepted or rejected, and use it to tune the rules and the AI prompt.
