# Talent Market Scout Agent: write-up

## Architecture

    check_request -> ask_user (only if vague) -> check_request
    check_request -> plan_search -> fetch_jobs <-> broaden_search (max 2)
    fetch_jobs -> analyse -> write_brief

I used a LangGraph `StateGraph` with a typed state. It holds four things: what the user asked
for, the clarifying questions and answers, the search (titles, location, date range, ads,
retries, errors) and the result (analysis and brief).

The two decisions, "is the request clear?" and "are there enough ads?", are conditional edges,
so you can see them in the graph. I keep `search_location` separate from `location` so that
widening a search never overwrites what the user asked for.

I split the work simply: Gemini handles language (checking the request, suggesting titles,
calling the search tool, pulling out skills, writing the summary) and Python handles anything
with numbers. I wanted every figure to be traceable to real ads.

## Human-in-the-loop

When a request is vague, `ask_user` calls `interrupt()` with up to three questions.
`MemorySaver` keeps the state under a thread ID and `Command(resume=...)` continues the same
run. `interrupt()` sits at the top of its own node because that node runs again on resume.
It asks only once. If the answer is still vague, it makes a guess and records it, rather than
looping.

## Where it gets things wrong

- **Skills.** This is the weakest part. Adzuna sends short snippets, so in my Austin
  Mechanical Engineer run no skill appeared in more than 16% of ads.
- **Pay.** Only 12 of those 44 ads (27%) showed pay, so treat the band carefully.
- **Sample size.** One company, Acutronic, had 7 of the 44 ads, which can skew the picture.
- **Rough matching.** Titles, seniority and remote work are matched on words.
- **Guesses.** Hourly or monthly pay is inferred from the number's size, and the hiring
  outlook is a model judgement without talent-supply data.
- **Limits.** No currency conversion, and a paused run is lost if the program closes.
  Gemini's free tier also stops after a few runs a day, which I hit while building.
- **Not proven on real data.** The retry loop, failure fallbacks, unsupported countries,
  seniority and remote filters, and batching were only tested with stand-ins.

## With more time

1. Get fuller job descriptions from a permitted source, to fix the skill counts.
2. Add a small web page and save paused runs properly.
3. Let the user approve the search plan before fetching.
4. Run skill batches in parallel with `Send`.
5. Check skill extraction against ads I have labelled by hand.