# 🎧 VibeMatch

VibeMatch is a small content-based music recommender I built to see how a few
simple scoring choices can shape what gets recommended. It compares a listener's
genre, mood, energy, and acoustic preferences against a catalog of 20 songs, then
ranks the closest matches.

Unlike collaborative-filtering systems, it does not use anyone else's listening history. It
only looks at the song data in this project, which makes the results easy to trace
and explain.

## How it works

Each song gets points based on four signals:

```text
genre match                                  +2.0
mood match                                   +1.0
energy closeness                             up to +1.0
acoustic preference match                    +0.5
```

Energy is scored by distance from the listener's target:

```text
energy score = 1 - |song energy - target energy|
```

The recommender scores every song, sorts the list from highest to lowest, and
returns the top five with a plain-language reason for each result. Genre carries
the most weight, while mood and energy fine-tune the list.

## Run it

```bash
python3 -m venv .venv
source .venv/bin/activate
pip install -r requirements.txt
python -m src.main
```

Run the tests with:

```bash
pytest
```

## What I tested

I compared four profiles: high-energy pop, chill lofi, intense rock, and an
intentionally conflicting request for high-energy sad folk. The first three mostly
returned the kind of songs I expected. The conflicting profile exposed the biggest
weakness: a genre and mood match can outrank a major energy mismatch.

I also cut the genre weight in half and doubled the energy weight. That pushed more
rock and drum-and-bass songs into a pop listener's top five. The list became more
diverse, but less accurate to the stated genre. That experiment made the tradeoff
between variety and relevance obvious.

Example output:

```text
=== High-Energy Pop ===
1. Sunrise City — Neon Echo  (score: 4.42)
   Because: genre match (+2.0); mood match (+1.0); energy close to 0.9 (+0.92); acoustic preference match (+0.5)
2. Gym Hero — Max Pulse  (score: 3.47)
   Because: genre match (+2.0); energy close to 0.9 (+0.97); acoustic preference match (+0.5)
3. Rooftop Lights — Indigo Parade  (score: 2.36)
   Because: mood match (+1.0); energy close to 0.9 (+0.86); acoustic preference match (+0.5)
```

## Limitations

- The catalog is tiny and uneven; most genres only appear once.
- Genre and mood use exact matches, so related labels get no partial credit.
- The system favors fit over discovery and can reinforce a narrow taste profile.
- It ignores useful features already in the data, including tempo, valence, and
  danceability.

## What I learned

The biggest takeaway was that a recommender is a scoring rule followed by a ranking
rule. The weights are not neutral: choosing genre as the strongest signal quietly
decides what matters most and what users may never see.

I was also surprised by how convincing a few `if` statements can feel. The output
can look smart even when the logic is simple and biased, which is why testing odd or
conflicting profiles matters as much as testing the happy path.

See the [model card](model_card.md) for the full evaluation, risks, and future work.
