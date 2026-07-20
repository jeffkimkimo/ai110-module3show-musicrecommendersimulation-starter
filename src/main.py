"""
Command line runner for the Music Recommender Simulation.

This file helps you quickly run and test your recommender.

Run it with:  python -m src.main
"""

try:  # works with `python -m src.main` from the project root
    from src.recommender import load_songs, recommend_songs
except ImportError:  # works with `python main.py` from inside src/
    from recommender import load_songs, recommend_songs


def main() -> None:
    songs = load_songs("data/songs.csv")
    print(f"Loaded songs: {len(songs)}")

    # Starter example profile
    user_prefs = {
        "genre": "pop",
        "mood": "happy",
        "energy": 0.8,
        "likes_acoustic": False,
    }

    print(
        f"\nUser profile: genre={user_prefs['genre']}, "
        f"mood={user_prefs['mood']}, energy={user_prefs['energy']}"
    )

    recommendations = recommend_songs(user_prefs, songs, k=5)

    print("\nTop recommendations:\n")
    for rank, (song, score, explanation) in enumerate(recommendations, start=1):
        print(f"{rank}. {song['title']} — {song['artist']}  (score: {score:.2f})")
        print(f"   Because: {explanation}\n")


if __name__ == "__main__":
    main()
