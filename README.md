# 🎵 Music Recommender Simulation

## Project Summary

In this project you will build and explain a small music recommender system.

Your goal is to:

- Represent songs and a user "taste profile" as data
- Design a scoring rule that turns that data into recommendations
- Evaluate what your system gets right and wrong
- Reflect on how this mirrors real world AI recommenders

My version is a **content-based** music recommender. It represents each song by its
attributes (genre, mood, energy, and more) and a listener by a small taste profile,
then scores every song by how well it fits that profile and returns the top matches.
It has no data about other users, so it recommends by *what a song is like*, not by
*what similar people played*.

---

## How The System Works

### How real systems do it

Platforms like Spotify and YouTube predict what you'll love next mainly two ways.
**Collaborative filtering** uses *other users' behavior* — "people whose likes and
skips look like yours also played this," so it learns taste from the crowd without
needing to know anything about the audio. **Content-based filtering** uses the
*song's own attributes* — tempo, energy, mood, genre — and recommends songs similar
to ones you already like. Real platforms blend both (a hybrid) and add context like
time of day and skip-rate. They rely on data such as likes, saves, skips, replays,
listen-through percentage, and audio features.

### What my version prioritizes

My simulation is purely **content-based**, because I have song attributes but no
data about other listeners. It prioritizes matching the listener's **genre and mood**
first (the coarse "what kind of music" decision), then rewards songs whose **energy**
is *close* to what they want, and gives a small bonus for matching an acoustic
preference. It favors a strong fit over surprise or novelty.

### Features each `Song` uses

From `data/songs.csv`:

| Feature | Type | Role in scoring |
|---|---|---|
| `genre` | categorical | exact-match, highest weight |
| `mood` | categorical | exact-match, medium weight |
| `energy` | numeric 0–1 | **closeness** to target (not higher/lower) |
| `acousticness` | numeric 0–1 | matched against a like/dislike preference |
| `valence`, `tempo_bpm`, `danceability` | numeric | held back for Phase 2 experiments |

### What my `UserProfile` stores

- `favorite_genre` — preferred genre
- `favorite_mood` — preferred mood/vibe
- `target_energy` — the energy level they want (0–1)
- `likes_acoustic` — whether they prefer acoustic songs (boolean)

### How the `Recommender` computes a score (Scoring Rule)

For **each** song, points are summed across features. Categorical features award their
full weight only on an exact match. The numeric `energy` feature rewards *closeness*
using a distance penalty rather than rewarding high or low values:

```
energy_score = 1 − |song.energy − user.target_energy|

score = 3 · (genre matches)
      + 2 · (mood matches)
      + 2 · (energy_score)
      + 1 · (acoustic preference matches)
```

Genre is weighted highest because it's the most defining split in taste; mood and
energy fine-tune the vibe. (These weights are starting values I tune in the
Experiments section.)

### How songs are chosen (Ranking Rule)

The scoring rule judges one song; the **ranking rule** turns those scores into a list.
The recommender scores every song, sorts them by score from highest to lowest, and
returns the top *k*. Each recommendation also carries a short reason (which features
matched) so the output is explainable.

### Finalized Algorithm Recipe

```
For each song in the catalog:
    score = 0
    if song.genre == user.favorite_genre:              score += 2.0
    if song.mood  == user.favorite_mood:               score += 1.0
    score += 1.0 * (1 - abs(song.energy - user.target_energy))   # energy closeness
    if (song.acousticness >= 0.5) == user.likes_acoustic:        score += 0.5

Rank all songs by score (highest first) and return the top K.
```

**Data flow:** `Input (user_prefs)` → `Process (loop: score every song with the recipe)`
→ `Output (rank by score, return Top K)`.

### Potential biases I expect

- **Genre over-weighting.** Genre is worth the most (2.0), so a great mood-and-energy
  match in a *different* genre can be buried beneath a weak same-genre song.
- **Exact-match brittleness.** Genre and mood only score on exact string matches, so
  sonically similar labels (e.g. `rock`/`metal`, `chill`/`relaxed`) are treated as
  totally unrelated — the system misses near-neighbors a human would group together.
- **Popularity/catalog bias.** With only 20 songs and some genres represented once,
  results swing hard on tiny data; the recommender can't learn what it never sees.
- **No novelty.** It always maximizes fit, so it reinforces the user's stated taste
  (a filter bubble) and never surprises them with something new.

---

## Getting Started

### Setup

1. Create a virtual environment (optional but recommended):

   ```bash
   python -m venv .venv
   source .venv/bin/activate      # Mac or Linux
   .venv\Scripts\activate         # Windows

2. Install dependencies

```bash
pip install -r requirements.txt
```

3. Run the app:

```bash
python -m src.main
```

### Running Tests

Run the starter tests with:

```bash
pytest
```

You can add more tests in `tests/test_recommender.py`.

---

## Sample Recommendation Output

Output from `python -m src.main` with the default profile:

```
Loaded songs: 20

User profile: genre=pop, mood=happy, energy=0.8

Top recommendations:

1. Sunrise City — Neon Echo  (score: 4.48)
   Because: genre match (+2.0); mood match (+1.0); energy close to 0.8 (+0.98); acoustic preference match (+0.5)

2. Gym Hero — Max Pulse  (score: 3.37)
   Because: genre match (+2.0); energy close to 0.8 (+0.87); acoustic preference match (+0.5)

3. Rooftop Lights — Indigo Parade  (score: 2.46)
   Because: mood match (+1.0); energy close to 0.8 (+0.96); acoustic preference match (+0.5)

4. Funk Machine — The Groove Cartel  (score: 1.49)
   Because: energy close to 0.8 (+0.99); acoustic preference match (+0.5)

5. Night Drive Loop — Neon Echo  (score: 1.45)
   Because: energy close to 0.8 (+0.95); acoustic preference match (+0.5)
```

**Screenshot or video** *(optional)*: <!-- Insert a screenshot or demo video link here -->

---

## Experiments You Tried

Use this section to document the experiments you ran. For example:

- What happened when you changed the weight on genre from 2.0 to 0.5
- What happened when you added tempo or valence to the score
- How did your system behave for different types of users

---

## Limitations and Risks

Summarize some limitations of your recommender.

Examples:

- It only works on a tiny catalog
- It does not understand lyrics or language
- It might over favor one genre or mood

You will go deeper on this in your model card.

---

## Reflection

Read and complete `model_card.md`:

[**Model Card**](model_card.md)

Write 1 to 2 paragraphs here about what you learned:

- about how recommenders turn data into predictions
- about where bias or unfairness could show up in systems like this



