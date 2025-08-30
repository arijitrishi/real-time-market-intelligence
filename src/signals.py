import logging, math
from typing import Tuple
import numpy as np
import pandas as pd
from sklearn.feature_extraction.text import TfidfVectorizer

BULL_WORDS = {"buy", "breakout", "rally", "uptrend", "bull", "bullish", "boom", "long"}
BEAR_WORDS = {"sell", "crash", "dump", "downtrend", "bear", "bearish", "short"}

def _lexicon_score(texts: pd.Series, lex: set) -> np.ndarray:
    scores = []
    for t in texts.fillna("").astype(str):
        toks = t.split()
        count = sum(1 for tok in toks if tok in lex)
        scores.append(count / max(1, len(toks)))
    return np.array(scores, dtype=np.float32)

def tfidf_features(texts: pd.Series, max_features: int = 2000) -> Tuple[np.ndarray, TfidfVectorizer]:
    vect = TfidfVectorizer(max_features=max_features, ngram_range=(1,2), min_df=2)
    X = vect.fit_transform(texts.fillna("").astype(str))
   
    row_norms = np.sqrt((X.multiply(X)).sum(axis=1)).A1.astype(np.float32)
    return row_norms, vect

def compute_per_tweet_signals(df: pd.DataFrame) -> pd.DataFrame:
    if df.empty:
        df["tfidf_norm"] = np.array([], dtype=np.float32)
        df["bullish_lex"] = np.array([], dtype=np.float32)
        df["bearish_lex"] = np.array([], dtype=np.float32)
        df["engagement"] = np.array([], dtype=np.float32)
        df["composite_signal"] = np.array([], dtype=np.float32)
        return df

    tfidf_norm, _ = tfidf_features(df["clean_text"])
    bull = _lexicon_score(df["clean_text"], BULL_WORDS)
    bear = _lexicon_score(df["clean_text"], BEAR_WORDS)

    engagement = (df["like_count"].fillna(0) + 2*df["retweet_count"].fillna(0) + df["reply_count"].fillna(0)).astype("float32").values
    base = 0.5*(bull - bear) + 0.5*tfidf_norm
    composite = base * np.log1p(engagement + 1.0)

    out = df.copy()
    out["tfidf_norm"] = tfidf_norm
    out["bullish_lex"] = bull
    out["bearish_lex"] = bear
    out["engagement"] = engagement
    out["composite_signal"] = composite.astype("float32")
    return out

def aggregate_signals(df: pd.DataFrame, freq: str = "5min") -> pd.DataFrame:
    if df.empty:
        return df
   
    ts = pd.to_datetime(df["timestamp"], utc=True, errors="coerce")
    g = df.assign(timestamp=ts).set_index("timestamp").groupby(pd.Grouper(freq=freq))
    agg = g["composite_signal"].agg(["mean", "count", "std"]).reset_index().rename(columns={"mean": "signal_mean"})
    
    agg["stderr"] = (agg["std"] / np.sqrt(agg["count"].clip(lower=1))).fillna(0.0)
    z = 1.96
    agg["signal_ci_low"] = (agg["signal_mean"] - z*agg["stderr"]).astype("float32")
    agg["signal_ci_high"] = (agg["signal_mean"] + z*agg["stderr"]).astype("float32")
    agg = agg.drop(columns=["std", "stderr"])
    agg = agg.rename(columns={"timestamp": "t_window_start"})
    return agg
