import csv
from typing import List, Dict, Tuple
from dataclasses import dataclass

# --- Algorithm Recipe (from Phase 2) -----------------------------------------
# genre match    -> +2.0
# mood match     -> +1.0
# energy score   -> +1.0 * (1 - |song.energy - target_energy|)   (closeness)
# acoustic match -> +0.5  when (acousticness >= 0.5) agrees with likes_acoustic
GENRE_WEIGHT = 2.0
MOOD_WEIGHT = 1.0
ENERGY_WEIGHT = 1.0
ACOUSTIC_WEIGHT = 0.5
ACOUSTIC_THRESHOLD = 0.5


@dataclass
class Song:
    """A single track and its numeric/categorical attributes."""
    id: int
    title: str
    artist: str
    genre: str
    mood: str
    energy: float
    tempo_bpm: float
    valence: float
    danceability: float
    acousticness: float


@dataclass
class UserProfile:
    """A user's taste preferences used to score songs."""
    favorite_genre: str
    favorite_mood: str
    target_energy: float
    likes_acoustic: bool


def _compute_score(
    genre: str,
    mood: str,
    energy: float,
    acousticness: float,
    fav_genre: str,
    fav_mood: str,
    target_energy: float,
    likes_acoustic: bool,
) -> Tuple[float, List[str]]:
    """Shared scoring core: returns (score, reasons) from raw attribute values."""
    score = 0.0
    reasons: List[str] = []

    if fav_genre is not None and genre == fav_genre:
        score += GENRE_WEIGHT
        reasons.append(f"genre match (+{GENRE_WEIGHT})")

    if fav_mood is not None and mood == fav_mood:
        score += MOOD_WEIGHT
        reasons.append(f"mood match (+{MOOD_WEIGHT})")

    if target_energy is not None:
        closeness = round(ENERGY_WEIGHT * (1 - abs(energy - target_energy)), 2)
        score += closeness
        reasons.append(f"energy close to {target_energy} (+{closeness:.2f})")

    if likes_acoustic is not None:
        if (acousticness >= ACOUSTIC_THRESHOLD) == likes_acoustic:
            score += ACOUSTIC_WEIGHT
            reasons.append(f"acoustic preference match (+{ACOUSTIC_WEIGHT})")

    return round(score, 2), reasons


class Recommender:
    """Ranks Song objects for a UserProfile using the scoring recipe."""

    def __init__(self, songs: List[Song]):
        self.songs = songs

    def _score(self, user: UserProfile, song: Song) -> Tuple[float, List[str]]:
        """Score one Song object against a UserProfile."""
        return _compute_score(
            song.genre, song.mood, song.energy, song.acousticness,
            user.favorite_genre, user.favorite_mood,
            user.target_energy, user.likes_acoustic,
        )

    def recommend(self, user: UserProfile, k: int = 5) -> List[Song]:
        """Return the top-k songs ranked highest-score first."""
        ranked = sorted(self.songs, key=lambda s: self._score(user, s)[0], reverse=True)
        return ranked[:k]

    def explain_recommendation(self, user: UserProfile, song: Song) -> str:
        """Return a human-readable explanation of a song's score."""
        score, reasons = self._score(user, song)
        detail = "; ".join(reasons) if reasons else "no strong matches"
        return f"Score {score:.2f}: {detail}"


def load_songs(csv_path: str) -> List[Dict]:
    """Load songs from a CSV into a list of dicts with numeric fields typed."""
    songs: List[Dict] = []
    with open(csv_path, newline="", encoding="utf-8") as f:
        for row in csv.DictReader(f):
            row["id"] = int(row["id"])
            row["tempo_bpm"] = int(row["tempo_bpm"])
            for field in ("energy", "valence", "danceability", "acousticness"):
                row[field] = float(row[field])
            songs.append(row)
    return songs


def score_song(user_prefs: Dict, song: Dict) -> Tuple[float, List[str]]:
    """Score one song dict against a user_prefs dict; returns (score, reasons)."""
    return _compute_score(
        song["genre"], song["mood"], song["energy"], song["acousticness"],
        user_prefs.get("genre"), user_prefs.get("mood"),
        user_prefs.get("energy"), user_prefs.get("likes_acoustic"),
    )


def recommend_songs(
    user_prefs: Dict, songs: List[Dict], k: int = 5
) -> List[Tuple[Dict, float, str]]:
    """Score every song, then return the top-k as (song, score, explanation)."""
    scored = []
    for song in songs:
        score, reasons = score_song(user_prefs, song)
        explanation = "; ".join(reasons) if reasons else "no strong matches"
        scored.append((song, score, explanation))
    scored.sort(key=lambda item: item[1], reverse=True)
    return scored[:k]
