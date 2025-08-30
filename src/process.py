import logging, re
from typing import List, Dict
import pandas as pd

MENTION_RE = re.compile(r'@([A-Za-z0-9_]{1,15})')
HASHTAG_RE = re.compile(r'#(\w+)')
URL_RE = re.compile(r'https?://\S+|www\.\S+')

def normalize_text(s: str) -> str:
    if not isinstance(s, str):
        return ""
    s = URL_RE.sub("", s)
    s = s.replace("\n", " ").strip()
    s = re.sub(r"\s+", " ", s, flags=re.UNICODE)
    return s.lower()

def extract_entities(s: str):
    mentions = MENTION_RE.findall(s) if s else []
    hashtags = HASHTAG_RE.findall(s) if s else []
    return mentions, hashtags

def clean_dataframe(df: pd.DataFrame) -> pd.DataFrame:
    if df.empty:
        return df
    df = df.copy()
    df["clean_text"] = df["content"].apply(normalize_text)
    ents = df["clean_text"].apply(extract_entities)
    df["mentions"] = ents.apply(lambda x: x[0])
    df["hashtags"] = ents.apply(lambda x: x[1])
    df["is_retweet"] = df["clean_text"].str.startswith("rt @")
   
    before = len(df)
    df = df.drop_duplicates(subset=["tweet_id"])
    df = df.drop_duplicates(subset=["username", "clean_text"])
    logging.info(f"Deduped from {before} to {len(df)} rows")
    return df
