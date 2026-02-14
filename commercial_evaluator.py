import json
from collections import Counter

with open("structured_movies.json","r",encoding="utf-8") as f:
    movies = json.load(f)

TOTAL = len(movies)

interval_dist = Counter(m["interval_pattern"] for m in movies)
climax_dist = Counter(m["climax_type"] for m in movies)
motivation_dist = Counter(m["hero_motivation"] for m in movies)

def probability(label, dist):
    return dist[label] / TOTAL

def evaluate(features):

    interval_score = probability(features["interval_pattern"], interval_dist)
    climax_score = probability(features["climax_type"], climax_dist)
    motive_score = probability(features["hero_motivation"], motivation_dist)

    final_score = (interval_score*0.4 + climax_score*0.4 + motive_score*0.2) * 100

    return round(final_score,2)
