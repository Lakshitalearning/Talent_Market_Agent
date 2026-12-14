# Talent Market Scout Agent: write-up

## Architecture

    check_request -> ask_user (only if vague) -> check_request
    check_request -> plan_search -> fetch_jobs <-> broaden_search (max 2)
    fetch_jobs -> analyse -> write_brief

The graph is a typed `StateGraph`. State is grouped as: the request (`title`, `location`,
`details`, `country`), clarification (`is_clear`, `questions`, `answers`, `asked_user`,
`assumptions`), search (`title_variants`, `search_location`, `max_days_old`, `postings`,
`retries`, `errors`) and output (`analysis`, `brief`).

Both routing decisions are conditional edges, so they are visible in the graph.
`search_location` is separate from `location`, so widening a search never overwrites what
the user asked for. The model reads text (checks the request, names title variants, calls
the search tool, extracts skills, writes the summary). Python does deduplication, counting,
salary maths and confidence tags, so numbers can be traced to ads.

## Human-in-the-loop

If the role or location is too vague, `ask_user` calls `interrupt()` with 1-3 questions.
`MemorySaver` stores the state under a thread ID, and `Command(resume=...)` continues the
same run. `interrupt()` is the first line of its own node because the node re-runs on
resume. The agent asks only once; if the answer is still vague it guesses and records the
assumption, which avoids an endless loop.

## Failure modes

- **Skills are badly undercounted.** Adzuna returns short snippets. In my Austin Mechanical
  Engineer sample, no skill appeared in more than 16% of ads. Rankings are directional only.
- **Pay rests on few ads.** In that sample only 12 of 44 ads (27%) disclosed pay.
- **The sample is small and can be skewed.** One employer (Acutronic) had 7 of the 44 ads.
  The count is not the size of the market.
- **Title filtering is crude.** It matches words, so it can drop related titles.
- **Hiring outlook is a judgement.** Adzuna has no data on how much talent is available.
- **Hourly or monthly pay is guessed** from the size of the number.
- **Seniority and remote/on-site are approximate.** They are matched on ad text, and ignored
  (with a note) if fewer than 10 ads match.
- **Not covered:** currency conversion, and saving a paused run after the program exits.
- **Free-tier limits.** Gemini allows about 20 requests a day per model and one run uses
  5-6, so only a few runs are possible before it stops with a rate limit error.
- **Tested only with stand-ins:** the retry loop, failure fallbacks, unsupported countries,
  seniority and remote filters, and batching, since my real runs did not trigger them.

## What's next

1. Fetch fuller job descriptions from a source that permits it, to fix skill counts.
2. Add a small web UI and a persistent checkpointer.
3. Let the user approve the search plan before fetching.
4. Analyse batches in parallel with `Send`.
5. Add an evaluation set to check skill extraction against hand-labelled ads.
