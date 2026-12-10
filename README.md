# Movie Recommender (Streamlit)

A Streamlit interface for the TMDB-metadata movie recommender.

## Run locally

Python 3.10 or newer is recommended.

```bash
python -m venv .venv
source .venv/bin/activate  # Windows: .venv\\Scripts\\activate
pip install -r requirements.txt
streamlit run app.py
```

The app expects the model assets `movie_list.pkl` and `similarity.pkl` in the repository root (or in a `model/` directory). The repository currently tracks these assets with Git LFS, so make sure the actual LFS objects are available when cloning or deploying; a small LFS pointer file is not a usable model.

## Deploy on Streamlit Community Cloud

1. Push this repository to GitHub with `app.py`, `requirements.txt`, and both model assets available.
2. In [Streamlit Community Cloud](https://share.streamlit.io/), create an app from this repository and select `master` as the branch and `app.py` as the main file.
3. To enable TMDB posters, create a TMDB API key and add it under **App settings → Secrets**:

   ```toml
   TMDB_API_KEY = "your_tmdb_api_key"
   ```

The recommender still shows movie recommendations without a TMDB key; poster images are simply omitted. Do not commit API keys or secrets to the repository.
