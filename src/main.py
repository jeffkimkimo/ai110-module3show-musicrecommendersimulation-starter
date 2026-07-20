"""
Command line runner for the Music Recommender Simulation.

This file helps you quickly run and test your recommender.

Run it with:  python -m src.main
"""

try:  # works with `python -m src.main` from the project root
    from src.recommender import load_songs, recommend_songs
except ImportError:  # works with `python main.py` from inside src/
    from recommender import load_songs, recommend_songs


# Evaluation profiles: three distinct tastes plus one adversarial profile
# with conflicting preferences (high energy but a "sad" mood).
PROFILES = {
    "High-Energy Pop": {
        "genre": "pop", "mood": "happy", "energy": 0.9, "likes_acoustic": False,
        # Challenge 1 preferences
        "favorite_decade": 2020, "favorite_mood_tag": "euphoric",
        "preferred_language": "english", "prefers_popular": True,
        "likes_instrumental": False,
    },
    "Chill Lofi": {
        "genre": "lofi", "mood": "chill", "energy": 0.35, "likes_acoustic": True,
        "favorite_decade": 2020, "favorite_mood_tag": "mellow",
        "preferred_language": "instrumental", "prefers_popular": False,
        "likes_instrumental": True,
    },
    "Deep Intense Rock": {
        "genre": "rock", "mood": "intense", "energy": 0.9, "likes_acoustic": False,
        "favorite_decade": 2010, "favorite_mood_tag": "aggressive",
        "preferred_language": "english", "prefers_popular": True,
        "likes_instrumental": False,
    },
    "Adversarial: High-Energy Sad Folk": {
        "genre": "folk", "mood": "sad", "energy": 0.9, "likes_acoustic": True,
        "favorite_decade": 2010, "favorite_mood_tag": "bittersweet",
        "preferred_language": "english", "prefers_popular": False,
        "likes_instrumental": True,
    },
}


def print_recommendations(name: str, user_prefs: dict, songs: list) -> None:
    """Print the top-5 recommendations for one named profile."""
    print(f"\n=== {name} ===")
    print(
        f"Profile: genre={user_prefs['genre']}, mood={user_prefs['mood']}, "
        f"energy={user_prefs['energy']}, likes_acoustic={user_prefs['likes_acoustic']}\n"
    )
    for rank, (song, score, explanation) in enumerate(
        recommend_songs(user_prefs, songs, k=5), start=1
    ):
        print(f"{rank}. {song['title']} — {song['artist']}  (score: {score:.2f})")
        print(f"   Because: {explanation}\n")


def main() -> None:
    songs = load_songs("data/songs.csv")
    print(f"Loaded songs: {len(songs)}")

    for name, prefs in PROFILES.items():
        print_recommendations(name, prefs, songs)


if __name__ == "__main__":
    main()
