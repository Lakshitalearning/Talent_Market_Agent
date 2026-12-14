# Talent Market Scout Agent

You give it a role and a location, and it tells you what that job market looks like: how many
ads there are, who is hiring, what they pay, which skills come up and how hard hiring might be.
Everything is based on real job ads from Adzuna.

If your request is vague (say, "Engineer" in "Texas"), it asks you what you mean first.

## How it works

    check request -> ask you (only if vague) -> plan search -> fetch ads
    too few ads? -> widen the search (twice at most) -> analyse -> write brief

## Setup

You need Python 3.10+, an Adzuna app ID and key, and a Gemini API key.

    git clone https://github.com/Lakshitalearning/Talent_Market_Agent
    cd Talent_Market_Agent
    python3 -m venv .venv && source .venv/bin/activate
    pip install -r requirements.txt
    cp .env.example .env    # add your keys here

## Run it

    python main.py

The brief prints in the terminal and is saved in `samples/` as JSON and Markdown.

To check batching without using any API calls:

    python test_batching.py

## Choices I made

- Gemini reads the text. Python does the counting and salary maths, so numbers can be traced
  back to ads.
- Each finding has a confidence tag. High means 30 or more ads and no widening, Medium means
  10 or more, and Low is anything less.
- With fewer than 20 relevant ads, it first includes older ads, then searches the whole country.
- Search results are cached, so repeating a search costs no Adzuna calls.

## Where it falls short

- Adzuna only gives a short snippet of each ad, so many skills are missed.
- The ad count is a sample, not the whole market.
- Matching titles by words is rough.
- Seniority and remote/on-site are guessed from the ad text.
- Hourly and monthly pay are guessed from the size of the number. There is no currency
  conversion.
- The hiring outlook is the model's judgement, as I have no data on available talent.
- A paused run is lost if you close the program.
- Gemini's free tier allows only a few runs a day.