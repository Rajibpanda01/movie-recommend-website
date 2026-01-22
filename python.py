import streamlit as st
import pickle
import pandas as pd
import requests
import numpy as np

# -----------------------
# Load data
# -----------------------
try:
    # Load movies and similarity data
    with open('movies_dict.pkl', 'rb') as f:
        movies_data = pickle.load(f)

    if isinstance(movies_data, dict) and 'movies' in movies_data:
        movies = pd.DataFrame(movies_data['movies'])
        cosine_sim = movies_data['cosine_sim']
    else:
        movies = pd.DataFrame(movies_data)
        with open('similarity.pkl', 'rb') as f:
            cosine_sim = pickle.load(f)

except Exception as e:
    st.error(f"Error loading data: {e}")
    st.stop()

# -----------------------
# Fetch movie poster from OMDb API
# -----------------------
API_KEY = "3ae68c78"  # ✅ Your OMDb API key

def fetch_poster(movie_title):
    """Fetches the poster image URL for a given movie title from OMDb API."""
    try:
        url = f"https://www.omdbapi.com/?t={movie_title}&apikey={API_KEY}"
        response = requests.get(url, timeout=10)
        response.raise_for_status()
        data = response.json()

        if data.get("Poster") and data["Poster"] != "N/A":
            return data["Poster"]
        else:
            return "https://via.placeholder.com/500x750.png?text=No+Poster"
    except requests.exceptions.RequestException as e:
        print(f"Error fetching poster for movie '{movie_title}': {e}")
        return "https://via.placeholder.com/500x750.png?text=Error"

# -----------------------
# Movie Recommendation Function
# -----------------------
def get_recommendations(title, cosine_sim=cosine_sim):
    """Returns top 10 similar movies and their posters."""
    try:
        idx = movies[movies['title'].str.lower() == title.lower()].index[0]
    except IndexError:
        return [], []

    sim_scores = list(enumerate(cosine_sim[idx]))
    sim_scores = sorted(sim_scores, key=lambda x: x[1], reverse=True)[1:11]
    movie_indices = [i[0] for i in sim_scores]

    recommended_movies = movies.iloc[movie_indices]
    recommended_titles = recommended_movies['title'].values.tolist()  # ✅ convert to list
    recommended_posters = [fetch_poster(name) for name in recommended_titles]

    return recommended_titles, recommended_posters

# -----------------------
# Streamlit UI
# -----------------------
st.set_page_config(page_title="🎬 Movie Recommender", layout="wide")

st.title("🎥 Movie Recommendation System")
st.markdown("##### Find movies similar to your favorite one!")

selected_movie = st.selectbox("🎞️ Select a movie:", sorted(movies['title'].values))

if st.button("🔍 Recommend"):
    names, posters = get_recommendations(selected_movie)

    # ✅ FIX: Explicitly check if list is not empty
    if len(names) > 0:
        st.subheader(f"🎬 Recommended movies similar to **{selected_movie}**")
        for i in range(0, len(names), 5):
            cols = st.columns(5)
            for col, name, poster in zip(cols, names[i:i+5], posters[i:i+5]):
                with col:
                    st.image(poster, width=150)
                    st.caption(name)
    else:
        st.warning("❌ Movie not found or no recommendations available.")
