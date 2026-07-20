# AI Interactions Log

> **Stretch features only.** Only fill in the sections that apply to stretch features you attempted. If you did not attempt a stretch feature, leave its section blank or delete it. This file is not required for the core project.

---

## Agentic Workflow (SF8)

> Document your experience using an AI agent (e.g., Cursor Agent, Claude, Copilot) to make multi-step changes autonomously.

**What task did you give the agent?**

Challenge 1: add 5+ new song attributes to the dataset and make the recommender score
them, without breaking the existing tests or the core scoring recipe.

**Prompts used:**

> "Add five advanced features to `data/songs.csv` and to the scoring logic in
> `src/recommender.py`: song popularity (0–100), release decade, a detailed mood tag
> (e.g. euphoric, aggressive, bittersweet), language, and instrumentalness (0–1). Fill
> realistic values for all 20 songs. Then update the scoring so each new attribute can
> earn points against a matching user preference. Important: the existing tests build
> `Song` and `UserProfile` with only the original fields, so keep the new fields
> backward-compatible and don't change the top-2 ordering the tests assert. Verify the
> math stays valid and run the tests."

**What did the agent generate or change?**

- `data/songs.csv`: added 5 columns (`popularity`, `release_decade`, `mood_tag`,
  `language`, `instrumentalness`) with values filled for all 20 rows.
- `src/recommender.py`:
  - New weight constants (decade +1.0, mood_tag +0.5, language +0.5, popularity +0.5,
    instrumental +0.5) with popularity/instrumental thresholds.
  - Added the 5 fields to the `Song` dataclass and 5 optional preferences to
    `UserProfile`, all with **defaults** so old callers/tests still construct them.
  - Extended the shared `_compute_score()` with a scoring block per new feature, each
    skipped when its preference is `None`.
  - Updated `load_songs()` to type the new numeric columns, and wired the new values
    through both `score_song()` (dict path) and `Recommender._score()` (OOP path).
- `src/main.py`: added the new preference keys to all four demo profiles.

**What did you verify or fix manually?**

- Confirmed `pytest` still passes 2/2 — the defaults (`None` prefs, `0`/`""` song
  fields) mean the new logic contributes nothing in the tests, so the asserted top-2
  ordering is unchanged. This was the key risk: adding **required** dataclass fields
  would have broken every `Song(...)` call in the test file.
- Traced the printed reasons by hand for "Sunrise City" under High-Energy Pop: it now
  scores 7.42 = 2.0 genre + 1.0 mood + 0.92 energy + 0.5 acoustic + 1.0 decade + 0.5
  mood_tag + 0.5 language + 0.5 popularity + 0.5 instrumental. The reasons list matches
  the number, so the math is valid.
- Checked that the popularity and instrumental features use a threshold (>=60, >=0.5)
  the same way the original acoustic feature does, for consistency.
- Noted a side effect to be aware of: because five features can now each add points,
  total scores are larger than the core-project examples in `README.md` /
  `model_card.md` (which document the original 4-feature recipe as a baseline).

---

## Design Pattern (SF10)

> Document how AI helped you choose or implement a design pattern.

**Which design pattern did you use?**

<!-- e.g., Strategy, Factory, Observer, etc. -->

**How did AI help you brainstorm or implement it?**

<!-- Describe the conversation or suggestions that led to your decision -->

**How does the pattern appear in your final code?**

<!-- Point to the relevant class or method -->
