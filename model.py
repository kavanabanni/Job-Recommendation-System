import pandas as pd
from sklearn.feature_extraction.text import TfidfVectorizer
from sklearn.metrics.pairwise import cosine_similarity

def clean_text(text):
    return text.lower().replace(",", " ")

def recommend_jobs(user_skills):
    df = pd.read_csv("jobs.csv")

    df["skills_required"] = df["skills_required"].apply(clean_text)
    user_skills = clean_text(user_skills)

    all_skills = df["skills_required"].tolist()
    all_skills.append(user_skills)

    vectorizer = TfidfVectorizer()
    tfidf_matrix = vectorizer.fit_transform(all_skills)

    similarity = cosine_similarity(tfidf_matrix[-1], tfidf_matrix[:-1])
    scores = similarity.flatten()

    df["score"] = scores

    top_jobs = df.sort_values(by="score", ascending=False).head(5)

    return top_jobs