from __future__ import annotations

import os
import pickle
from pathlib import Path
from typing import Any

import requests
import streamlit as st


ROOT = Path(__file__).resolve().parent
POSTER_URL = "https://image.tmdb.org/t/p/w500"
TMDB_API_URL = "https://api.themoviedb.org/3/movie/{}"

st.set_page_config(page_title="Movie Recommender", page_icon="🎬", layout="wide")


def data_file(filename: str) -> Path:
    """Find model assets at the repository root or in the legacy model/ folder."""
    for candidate in (ROOT / filename, ROOT / "model" / filename):
        if candidate.is_file():
            return candidate
    raise FileNotFoundError(
        f"Could not find {filename}. Place it in the repository root or model/ directory."
    )


@st.cache_resource(show_spinner="Loading movie data…")
def load_assets() -> tuple[Any, Any]:
    with data_file("movie_list.pkl").open("rb") as file:
        movies = pickle.load(file)
    with data_file("similarity.pkl").open("rb") as file:
        similarity = pickle.load(file)
    return movies, similarity


def get_tmdb_api_key() -> str | None:
    """Read the API key from Streamlit secrets or the environment."""
    key = os.getenv("TMDB_API_KEY")
    if key:
        return key
    try:
        return st.secrets.get("TMDB_API_KEY")
    except Exception:
        # No secrets.toml is expected in a clean local or cloud deployment.
        return None


def fetch_poster(movie_id: Any, api_key: str | None) -> str | None:
    if not api_key:
        return None
    try:
        response = requests.get(
            TMDB_API_URL.format(movie_id),
            params={"api_key": api_key, "language": "en-US"},
            timeout=10,
        )
        response.raise_for_status()
        poster_path = response.json().get("poster_path")
        return f"{POSTER_URL}{poster_path}" if poster_path else None
    except (requests.RequestException, ValueError):
        return None


def recommend(movie_title: str, movies: Any, similarity: Any, api_key: str | None):
    matches = movies.index[movies["title"] == movie_title]
    if len(matches) == 0:
        return []
    movie_index = int(matches[0])
    scores = similarity[movie_index]
    ranked = sorted(enumerate(scores), key=lambda item: item[1], reverse=True)

    recommendations = []
    for index, _score in ranked:
        if index == movie_index:
            continue
        movie = movies.iloc[index]
        recommendations.append(
            {
                "title": movie["title"],
                "poster": fetch_poster(movie["movie_id"], api_key)
                if "movie_id" in movies.columns
                else None,
            }
        )
        if len(recommendations) == 5:
            break
    return recommendations


st.title("🎬 Movie Recommender System")
st.write("Choose a movie and discover five similar films.")

try:
    movies, similarity = load_assets()
except (FileNotFoundError, OSError, pickle.UnpicklingError) as error:
    st.error(f"Unable to load the recommender data: {error}")
    st.info("Make sure `movie_list.pkl` and `similarity.pkl` are committed to the repository.")
    st.stop()

if "title" not in movies.columns or len(movies) == 0:
    st.error("The movie data must contain a non-empty `title` column.")
    st.stop()

movie_titles = movies["title"].dropna().astype(str).tolist()
selected_movie = st.selectbox("Type or select a movie", movie_titles)

if st.button("Show recommendations", type="primary"):
    api_key = get_tmdb_api_key()
    if not api_key:
        st.caption("Set `TMDB_API_KEY` in Streamlit secrets to display movie posters.")
    with st.spinner("Finding recommendations…"):
        results = recommend(selected_movie, movies, similarity, api_key)
    if not results:
        st.warning("No recommendations were found for that movie.")
    else:
        columns = st.columns(len(results))
        for column, movie in zip(columns, results):
            with column:
                st.subheader(movie["title"])
                if movie["poster"]:
                    st.image(movie["poster"], use_container_width=True)
                else:
                    st.caption("Poster unavailable")
