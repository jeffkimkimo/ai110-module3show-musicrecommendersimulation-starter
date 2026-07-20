# 🎧 Model Card: Music Recommender Simulation

## 1. Model Name

**VibeMatch 1.0** — a small content-based music recommender.

---

## 2. Intended Use

VibeMatch takes a listener's stated taste (favorite genre, favorite mood, a target
energy level, and whether they like acoustic songs) and suggests the songs from a
fixed catalog that best fit that taste. It assumes the user can describe their
preferences up front and that a song's fit can be judged from its attributes alone.
This is a **classroom exploration tool**, not a production system — it exists to show
how raw data becomes a ranked recommendation, not to serve real listeners.

**Non-intended use:** It should not be used to recommend music to real users, to make
any decision that affects a person, or as evidence that one song is objectively
"better" than another. It only knows 20 songs and a handful of labels, so it cannot
represent real musical taste, discover new artists fairly, or handle a user whose
taste doesn't fit a single genre + mood. Treating its scores as meaningful outside this
assignment would be misusing it.

---

## 3. How the Model Works

Every song carries a few labels (genre, mood) and a few numbers between 0 and 1
(energy, valence, danceability, acousticness). The user describes what they want, and
the model walks through every song and gives it points: **+2 if the genre matches,
+1 if the mood matches, up to +1 more the closer the song's energy is to what the user
asked for, and +0.5 if the song's acoustic-ness agrees with the user's preference.**
It adds those points into a single score, sorts every song from highest to lowest, and
shows the top 5 along with the reasons each one earned its points. Compared to the
starter code (which just returned the first songs unchanged), I added the real scoring
recipe, the "reasons" explanations, and an energy score based on *closeness* rather
than rewarding louder songs.

---

## 4. Data

The catalog has **20 songs**. It covers 17 genres (pop, lofi, rock, ambient, jazz,
synthwave, indie pop, hip hop, classical, edm, r&b, country, metal, reggae, funk, folk,
drum and bass) and 15 moods (happy, chill, intense, relaxed, focused, moody, confident,
melancholy, energetic, romantic, nostalgic, aggressive, groovy, dreamy, sad). I expanded
it from the starter's 10 songs to 20 to add genre and mood variety. The distribution is
uneven: **lofi appears 3 times and pop twice, while most genres appear only once.** Real
musical taste is far richer than a single genre + mood label, so a lot of nuance (sub-
genres, lyrics, era, language, instrumentation) is missing from the data entirely.

---

## 5. Strengths

- For users whose taste lines up with a well-represented genre (pop, lofi), the top
  results feel right: the "Chill Lofi" profile returns Library Rain and Midnight Coding
  first — genuinely calm, acoustic lofi tracks.
- The energy-closeness score works as intended: it rewards songs *near* the target
  rather than just the loudest, so a low-energy request correctly pulls up quiet songs.
- Every recommendation comes with a plain-language reason, so it's easy to see *why*
  a song ranked where it did — the scoring is transparent, not a black box.

---

## 6. Limitations and Bias

The clearest weakness I found is that **genre and mood labels overpower the energy
number, so the system honors the label even when the numbers disagree.** In my
adversarial test I asked for high-energy (0.9) *sad folk* — a deliberately conflicting
request. The top result was "Paper Boats," a folk/sad song whose actual energy is only
0.30, the opposite of what I asked for. It still won because the +2 genre and +1 mood
match (3 points) swamped the tiny +0.40 it earned on energy. A second bias comes from
the dataset: most genres appear only once, so a user who wants a rarely-represented
genre (say metal or edm) can only get **one** true genre match, and the rest of their
top 5 falls back to whatever songs happen to have a similar energy — regardless of
genre. That means underrepresented users get noticeably worse, less relevant lists than
pop or lofi users, purely because of how the catalog is built.

---

## 7. Evaluation

I tested four user profiles by running `python -m src.main` (full output below):

- **High-Energy Pop** — genre=pop, mood=happy, energy=0.9
- **Chill Lofi** — genre=lofi, mood=chill, energy=0.35, likes_acoustic=True
- **Deep Intense Rock** — genre=rock, mood=intense, energy=0.9
- **Adversarial: High-Energy Sad Folk** — genre=folk, mood=sad, energy=0.9 (conflicting)

**What surprised me:** how strongly the genre weight steers everything. "Gym Hero" (a
pop song labeled *intense*, energy 0.93) shows up at #2 for the "Happy Pop" user even
though its mood is not happy. In plain terms: because a matching genre is worth 2 whole
points and Gym Hero is also very high-energy, it climbs above songs that actually match
the *happy* mood but aren't pop. The user asked for happy pop and got an intense
gym-workout song ranked second — that's the genre weight talking, not the mood.

**Profile comparisons:**

- *High-Energy Pop vs. Chill Lofi:* the pop list is topped by loud, upbeat tracks
  (Sunrise City, Gym Hero) while the lofi list is topped by quiet, acoustic ones
  (Library Rain, Midnight Coding). This makes sense — the energy target (0.9 vs 0.35)
  and acoustic preference pull the two lists to opposite ends of the catalog.
- *High-Energy Pop vs. Deep Intense Rock:* both want energy 0.9, so their *lower* ranks
  overlap (Storm Runner, Neon Rainfall appear on both as energy-only matches). The
  *top* picks differ entirely because genre and mood decide the winner — Sunrise City
  for pop, Storm Runner for rock. It shows energy alone controls the tail of the list,
  but genre/mood control the head.
- *Deep Intense Rock vs. Adversarial Sad Folk:* rock gets a clean, sensible list; the
  folk profile's list is weak (top score 3.90, then a steep drop to ~1.1) because sad
  folk is rare in the catalog and the high-energy request fights the low-energy reality
  of sad songs. The adversarial profile correctly exposed that conflicting preferences
  produce a shaky, low-confidence ranking.

**Weight-shift experiment (Step 3):** I halved the genre weight (2.0 → 1.0) and doubled
the energy weight (1.0 → 2.0), then re-ran the High-Energy Pop profile.

```
Baseline (genre 2.0, energy 1.0):        Shifted (genre 1.0, energy 2.0):
1. Sunrise City      4.42                 1. Sunrise City      4.34
2. Gym Hero          3.47                 2. Gym Hero          3.44
3. Rooftop Lights    2.36                 3. Rooftop Lights    3.22
4. Storm Runner      1.49                 4. Storm Runner      2.48   (rock!)
5. Neon Rainfall     1.48                 5. Neon Rainfall     2.46   (dnb!)
```

The top two barely moved, but off-genre high-energy songs (Storm Runner = rock, Neon
Rainfall = drum and bass) climbed sharply. The result was **more diverse, not more
accurate** — for someone who explicitly asked for *pop*, promoting rock and dnb into
the top 5 is arguably worse. It confirmed that the genre weight is what keeps the list
on-genre, and that energy is the main lever for variety.

### Full terminal output

```
Loaded songs: 20

=== High-Energy Pop ===
Profile: genre=pop, mood=happy, energy=0.9, likes_acoustic=False

1. Sunrise City — Neon Echo  (score: 4.42)
   Because: genre match (+2.0); mood match (+1.0); energy close to 0.9 (+0.92); acoustic preference match (+0.5)
2. Gym Hero — Max Pulse  (score: 3.47)
   Because: genre match (+2.0); energy close to 0.9 (+0.97); acoustic preference match (+0.5)
3. Rooftop Lights — Indigo Parade  (score: 2.36)
   Because: mood match (+1.0); energy close to 0.9 (+0.86); acoustic preference match (+0.5)
4. Storm Runner — Voltline  (score: 1.49)
   Because: energy close to 0.9 (+0.99); acoustic preference match (+0.5)
5. Neon Rainfall — Cyan Mirage  (score: 1.48)
   Because: energy close to 0.9 (+0.98); acoustic preference match (+0.5)

=== Chill Lofi ===
Profile: genre=lofi, mood=chill, energy=0.35, likes_acoustic=True

1. Library Rain — Paper Lanterns  (score: 4.50)
   Because: genre match (+2.0); mood match (+1.0); energy close to 0.35 (+1.00); acoustic preference match (+0.5)
2. Midnight Coding — LoRoom  (score: 4.43)
   Because: genre match (+2.0); mood match (+1.0); energy close to 0.35 (+0.93); acoustic preference match (+0.5)
3. Focus Flow — LoRoom  (score: 3.45)
   Because: genre match (+2.0); energy close to 0.35 (+0.95); acoustic preference match (+0.5)
4. Spacewalk Thoughts — Orbit Bloom  (score: 2.43)
   Because: mood match (+1.0); energy close to 0.35 (+0.93); acoustic preference match (+0.5)
5. Coffee Shop Stories — Slow Stereo  (score: 1.48)
   Because: energy close to 0.35 (+0.98); acoustic preference match (+0.5)

=== Deep Intense Rock ===
Profile: genre=rock, mood=intense, energy=0.9, likes_acoustic=False

1. Storm Runner — Voltline  (score: 4.49)
   Because: genre match (+2.0); mood match (+1.0); energy close to 0.9 (+0.99); acoustic preference match (+0.5)
2. Gym Hero — Max Pulse  (score: 2.47)
   Because: mood match (+1.0); energy close to 0.9 (+0.97); acoustic preference match (+0.5)
3. Neon Rainfall — Cyan Mirage  (score: 1.48)
   Because: energy close to 0.9 (+0.98); acoustic preference match (+0.5)
4. Pulse Reactor — Voltage Bloom  (score: 1.44)
   Because: energy close to 0.9 (+0.94); acoustic preference match (+0.5)
5. Sunrise City — Neon Echo  (score: 1.42)
   Because: energy close to 0.9 (+0.92); acoustic preference match (+0.5)

=== Adversarial: High-Energy Sad Folk ===
Profile: genre=folk, mood=sad, energy=0.9, likes_acoustic=True

1. Paper Boats — Wren Hale  (score: 3.90)
   Because: genre match (+2.0); mood match (+1.0); energy close to 0.9 (+0.40); acoustic preference match (+0.5)
2. Dust and Highways — Cade Rivers  (score: 1.11)
   Because: energy close to 0.9 (+0.61); acoustic preference match (+0.5)
3. Midnight Coding — LoRoom  (score: 1.02)
   Because: energy close to 0.9 (+0.52); acoustic preference match (+0.5)
4. Focus Flow — LoRoom  (score: 1.00)
   Because: energy close to 0.9 (+0.50); acoustic preference match (+0.5)
5. Storm Runner — Voltline  (score: 0.99)
   Because: energy close to 0.9 (+0.99)
```

---

## 8. Future Work

- Add **partial credit** for related genres/moods (e.g. rock ↔ metal, chill ↔ relaxed)
  so exact-string matching stops treating near-neighbors as unrelated.
- Use more of the numeric features already in the data (valence, danceability, tempo)
  to capture "vibe" more fully.
- Add a **diversity rule** so the top 5 isn't dominated by one genre, and cap how much
  a single strong feature (genre) can outweigh a clear mismatch on another (energy).
- Balance the dataset so underrepresented genres get a fair shot in the rankings.

---

## 9. Personal Reflection

**Biggest learning moment:** realizing a recommender is really just a scoring rule plus
a ranking rule, and that the *weights* you pick quietly encode your values — my +2 on
genre decided that "same genre" matters more than "same mood," and that single choice
shaped every list.

**How AI tools helped, and when I double-checked them:** the AI assistant was fast for
scaffolding — writing the CSV loader, suggesting the energy-closeness formula, and
drafting explanations. But I had to verify the parts that carried the actual logic. I
checked the scoring math by hand against the printed "reasons" (does +2.0 genre + 1.0
mood + energy actually add up to the score shown?), and I confirmed the ranking with the
adversarial test rather than trusting that it "looked right." The AI also happily
suggested weights without questioning whether they matched *my* intuition — that
judgment stayed mine.

**What surprised me:** how much a handful of `if` statements and one subtraction can
"feel" like a real recommendation. There's no machine learning here, yet the lists look
plausible — which is exactly why the hidden bias is dangerous: a simple rule can look
authoritative while quietly favoring some users over others. Watching a low-energy song
win a high-energy request (the sad-folk test) showed me how categorical labels override
the numbers, the kind of subtle bias that would be hard to notice at scale.

**What I'd try next:** add partial credit for related genres and a diversity rule so one
genre can't dominate the top 5. Mostly, this project made me realize the recommendations
in real apps aren't neutral — someone chose what to reward, and those choices decide what
millions of people never get shown.
