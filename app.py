import ast
import os
from pathlib import Path

import pandas as pd
import requests
import streamlit as st
from sklearn.feature_extraction.text import CountVectorizer
from sklearn.metrics.pairwise import cosine_similarity

MOVIES_URL = "https://raw.githubusercontent.com/missvicki/TMDb-movie-data/master/tmdb_5000_movies.csv"
CREDITS_URL = "https://raw.githubusercontent.com/missvicki/TMDb-movie-data/master/tmdb_5000_credits.csv"
TMDB_IMAGE_BASE = "https://image.tmdb.org/t/p/w500"


@st.cache_data(ttl=24 * 60 * 60, show_spinner="Loading and processing TMDB data...")
def load_recommender():
    movies = pd.read_csv(MOVIES_URL)
    credits = pd.read_csv(CREDITS_URL)
    movies = movies.merge(credits, on="title")

    movies = movies[["movie_id", "title", "overview", "genres", "keywords", "cast", "crew"]].dropna()

    def parse_names(text):
        try:
            items = ast.literal_eval(text)
            return [str(item["name"]).replace(" ", "") for item in items]
        except (ValueError, SyntaxError, TypeError, KeyError):
            return []

    def parse_cast(text):
        try:
            items = ast.literal_eval(text)
            return [str(item["name"]).replace(" ", "") for item in items[:3]]
        except (ValueError, SyntaxError, TypeError, KeyError):
            return []

    def parse_directors(text):
        try:
            items = ast.literal_eval(text)
            return [str(item["name"]).replace(" ", "") for item in items if item.get("job") == "Director"]
        except (ValueError, SyntaxError, TypeError, KeyError):
            return []

    movies["genres"] = movies["genres"].apply(parse_names)
    movies["keywords"] = movies["keywords"].apply(parse_names)
    movies["cast"] = movies["cast"].apply(parse_cast)
    movies["crew"] = movies["crew"].apply(parse_directors)
    movies["overview"] = movies["overview"].apply(lambda text: str(text).split())
    movies["tags"] = movies.apply(
        lambda row: " ".join(row["overview"] + row["genres"] + row["keywords"] + row["cast"] + row["crew"]),
        axis=1,
    )

    vectorizer = CountVectorizer(max_features=5000, stop_words="english")
    vectors = vectorizer.fit_transform(movies["tags"])
    similarity = cosine_similarity(vectors)
    return movies.reset_index(drop=True), similarity


@st.cache_data(ttl=24 * 60 * 60)
def fetch_poster(movie_id):
    tmdb_api_key = ""
    try:
        tmdb_api_key = st.secrets.get("TMDB_API_KEY", "")
    except Exception:
        tmdb_api_key = os.getenv("TMDB_API_KEY", "")

    if not tmdb_api_key:
        return None

    try:
        response = requests.get(
            f"https://api.themoviedb.org/3/movie/{movie_id}",
            params={"api_key": tmdb_api_key, "language": "en-US"},
            timeout=8,
        )
        response.raise_for_status()
        poster_path = response.json().get("poster_path")
        return TMDB_IMAGE_BASE + poster_path if poster_path else None
    except requests.RequestException:
        return None


def recommend(movie, movies, similarity, count=5):
    matches = movies.index[movies["title"] == movie].tolist()
    if not matches:
        return [], []

    index = matches[0]
    distances = sorted(enumerate(similarity[index]), key=lambda item: item[1], reverse=True)
    names = []
    posters = []
    for row_index, _ in distances[1 : count + 1]:
        recommended = movies.iloc[row_index]
        names.append(recommended["title"])
        posters.append(fetch_poster(recommended["movie_id"]))
    return names, posters


st.set_page_config(page_title="Movie Recommender", page_icon="🎬", layout="wide")
st.header("🎬 Movie Recommender System")

try:
    movies, similarity = load_recommender()
except Exception as exc:
    st.error("The recommender data could not be loaded.")
    st.caption(str(exc))
    st.stop()

selected_movie = st.selectbox("Type or select a movie", movies["title"].tolist())

if st.button("Show Recommendation", type="primary"):
    names, posters = recommend(selected_movie, movies, similarity)
    columns = st.columns(5)
    for column, name, poster in zip(columns, names, posters):
        with column:
            st.markdown(f"**{name}**")
            if poster:
                st.image(poster, use_container_width=True)
            else:
                st.caption("Poster unavailable")
