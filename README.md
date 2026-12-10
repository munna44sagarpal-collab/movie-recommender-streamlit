# Movie Recommender Streamlit App

A content-based movie recommender built with TMDB metadata, pandas, scikit-learn, and Streamlit.

## Run locally

```bash
python -m pip install -r requirements.txt
streamlit run app.py
```

The app downloads the TMDB datasets and builds the recommendation model in memory. No model pickle files are required.

## Optional poster support

Add a TMDB API key in Streamlit Community Cloud:

1. Open the app's dashboard.
2. Choose **Settings** > **Secrets**.
3. Add:

```toml
TMDB_API_KEY = "your_api_key"
```

For local development, copy `.streamlit/secrets.toml.example` to `.streamlit/secrets.toml` and add the key.

## Deploy on Streamlit Community Cloud

1. Push this repository to GitHub.
2. Open <https://share.streamlit.io/>.
3. Select **New app**.
4. Choose this repository and set the main file to `app.py`.
5. Deploy.
