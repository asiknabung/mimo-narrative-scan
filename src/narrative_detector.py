"""Detect emerging narratives from social media data using keyword clustering."""
import re
from collections import Counter
from datetime import datetime

import numpy as np
from sklearn.feature_extraction.text import TfidfVectorizer
from sklearn.cluster import AgglomerativeClustering

from .models import Narrative


class NarrativeDetector:
    """Cluster social media posts into narrative groups."""

    STOP_WORDS = {
        "the", "a", "an", "is", "it", "to", "and", "of", "in", "for",
        "on", "this", "that", "with", "was", "but", "are", "be", "has",
        "http", "https", "com", "rt", "amp", "just", "like", "get",
    }

    def __init__(self, similarity_threshold: float = 0.45, min_cluster_size: int = 3):
        self.threshold = similarity_threshold
        self.min_cluster_size = min_cluster_size

    def _extract_keywords(self, text: str) -> list[str]:
        """Pull hashtags and meaningful tokens from text."""
        hashtags = re.findall(r"#(\w+)", text.lower())
        words = re.findall(r"[a-z]{3,}", text.lower())
        return hashtags + [w for w in words if w not in self.STOP_WORDS]

    def detect(self, posts: list[dict]) -> list[Narrative]:
        """Cluster posts into narratives.

        Args:
            posts: List of {"text": str, "timestamp": str, "likes": int}

        Returns:
            List of detected Narrative objects.
        """
        if len(posts) < self.min_cluster_size:
            return []

        texts = [p["text"] for p in posts]
        vectorizer = TfidfVectorizer(max_features=500, stop_words="english")
        tfidf = vectorizer.fit_transform(texts)

        n_clusters = max(1, len(posts) // self.min_cluster_size)
        clustering = AgglomerativeClustering(
            n_clusters=min(n_clusters, len(posts)),
            distance_threshold=None if n_clusters < len(posts) else self.threshold,
            metric="cosine",
            linkage="average",
        )
        labels = clustering.fit_predict(tfidf.toarray())

        narratives = []
        for cid in set(labels):
            indices = [i for i, l in enumerate(labels) if l == cid]
            if len(indices) < self.min_cluster_size:
                continue
            cluster_posts = [posts[i] for i in indices]
            cluster_texts = [texts[i] for i in indices]

            all_kw = []
            for t in cluster_texts:
                all_kw.extend(self._extract_keywords(t))
            top_kw = [w for w, _ in Counter(all_kw).most_common(8)]

            sentiments = [p.get("sentiment", 0.0) for p in cluster_posts]
            likes = sum(p.get("likes", 0) for p in cluster_posts)

            ts_key = "timestamp"
            times = []
            for p in cluster_posts:
                try:
                    times.append(datetime.fromisoformat(p[ts_key]))
                except (KeyError, ValueError):
                    times.append(datetime.utcnow())

            name = top_kw[0] if top_kw else f"cluster_{cid}"
            span_hours = max((max(times) - min(times)).total_seconds() / 3600, 1)

            narratives.append(Narrative(
                name=name,
                keywords=top_kw,
                mention_count=len(indices),
                sentiment_score=float(np.mean(sentiments)),
                first_seen=min(times),
                last_seen=max(times),
                velocity=len(indices) / span_hours,
            ))

        return sorted(narratives, key=lambda n: n.velocity, reverse=True)
