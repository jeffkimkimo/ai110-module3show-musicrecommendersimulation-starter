import csv
from typing import List, Dict, Tuple, Optional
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

# --- Challenge 1: advanced features (all optional; skipped if pref is None) ---
# release decade match  -> +1.0  when song decade == favorite_decade
# mood-tag match        -> +0.5  when detailed mood_tag == favorite_mood_tag
# language match        -> +0.5  when language == preferred_language
# popularity preference -> +0.5  when (popularity >= 60) agrees with prefers_popular
# instrumental pref     -> +0.5  when (instrumentalness >= 0.5) agrees with likes_instrumental
DECADE_WEIGHT = 1.0
MOOD_TAG_WEIGHT = 0.5
LANGUAGE_WEIGHT = 0.5
POPULARITY_WEIGHT = 0.5
INSTRUMENTAL_WEIGHT = 0.5
POPULARITY_THRESHOLD = 60
INSTRUMENTAL_THRESHOLD = 0.5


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
    # Challenge 1 advanced features (defaults keep older callers/tests working)
    popularity: int = 0
    release_decade: int = 0
    mood_tag: str = ""
    language: str = ""
    instrumentalness: float = 0.0


@dataclass
class UserProfile:
    """A user's taste preferences used to score songs."""
    favorite_genre: str
    favorite_mood: str
    target_energy: float
    likes_acoustic: bool
    # Challenge 1 preferences (None means "don't score this feature")
    favorite_decade: Optional[int] = None
    favorite_mood_tag: Optional[str] = None
    preferred_language: Optional[str] = None
    prefers_popular: Optional[bool] = None
    likes_instrumental: Optional[bool] = None


def _compute_score(
    genre: str,
    mood: str,
    energy: float,
    acousticness: float,
    fav_genre: str,
    fav_mood: str,
    target_energy: float,
    likes_acoustic: bool,
    popularity: Optional[int] = None,
    release_decade: Optional[int] = None,
    mood_tag: Optional[str] = None,
    language: Optional[str] = None,
    instrumentalness: Optional[float] = None,
    favorite_decade: Optional[int] = None,
    favorite_mood_tag: Optional[str] = None,
    preferred_language: Optional[str] = None,
    prefers_popular: Optional[bool] = None,
    likes_instrumental: Optional[bool] = None,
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

    # --- Challenge 1: advanced features ---
    if favorite_decade is not None and release_decade == favorite_decade:
        score += DECADE_WEIGHT
        reasons.append(f"release decade match (+{DECADE_WEIGHT})")

    if favorite_mood_tag is not None and mood_tag == favorite_mood_tag:
        score += MOOD_TAG_WEIGHT
        reasons.append(f"mood tag '{mood_tag}' match (+{MOOD_TAG_WEIGHT})")

    if preferred_language is not None and language == preferred_language:
        score += LANGUAGE_WEIGHT
        reasons.append(f"language match (+{LANGUAGE_WEIGHT})")

    if prefers_popular is not None and popularity is not None:
        if (popularity >= POPULARITY_THRESHOLD) == prefers_popular:
            score += POPULARITY_WEIGHT
            reasons.append(f"popularity preference match (+{POPULARITY_WEIGHT})")

    if likes_instrumental is not None and instrumentalness is not None:
        if (instrumentalness >= INSTRUMENTAL_THRESHOLD) == likes_instrumental:
            score += INSTRUMENTAL_WEIGHT
            reasons.append(f"instrumental preference match (+{INSTRUMENTAL_WEIGHT})")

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
            popularity=song.popularity, release_decade=song.release_decade,
            mood_tag=song.mood_tag, language=song.language,
            instrumentalness=song.instrumentalness,
            favorite_decade=user.favorite_decade,
            favorite_mood_tag=user.favorite_mood_tag,
            preferred_language=user.preferred_language,
            prefers_popular=user.prefers_popular,
            likes_instrumental=user.likes_instrumental,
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
            for field in ("energy", "valence", "danceability", "acousticness",
                          "instrumentalness"):
                row[field] = float(row[field])
            for field in ("popularity", "release_decade"):
                row[field] = int(row[field])
            songs.append(row)
    return songs


def score_song(user_prefs: Dict, song: Dict) -> Tuple[float, List[str]]:
    """Score one song dict against a user_prefs dict; returns (score, reasons)."""
    return _compute_score(
        song["genre"], song["mood"], song["energy"], song["acousticness"],
        user_prefs.get("genre"), user_prefs.get("mood"),
        user_prefs.get("energy"), user_prefs.get("likes_acoustic"),
        popularity=song.get("popularity"), release_decade=song.get("release_decade"),
        mood_tag=song.get("mood_tag"), language=song.get("language"),
        instrumentalness=song.get("instrumentalness"),
        favorite_decade=user_prefs.get("favorite_decade"),
        favorite_mood_tag=user_prefs.get("favorite_mood_tag"),
        preferred_language=user_prefs.get("preferred_language"),
        prefers_popular=user_prefs.get("prefers_popular"),
        likes_instrumental=user_prefs.get("likes_instrumental"),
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
