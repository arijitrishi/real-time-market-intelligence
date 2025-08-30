import logging
import time
import random
from datetime import datetime, timedelta, timezone
from typing import Iterable, Dict, List, Optional

try:
    from snscrape.modules import twitter as sntwitter
except Exception as e:
    sntwitter = None

UTC = timezone.utc

def _fmt_dt(dt: datetime) -> str:
   
    return dt.astimezone(UTC).strftime("%Y-%m-%d")

def build_queries(hashtags: List[str], since: datetime, until: datetime) -> List[str]:
    base = []
    for tag in hashtags:
        tag = tag.strip()
        if not tag:
            continue
      
        q = f'({tag}) since:{_fmt_dt(since)} until:{_fmt_dt(until)}'
        base.append(q)
    return base

def collect_tweets(queries: List[str], limit_per_query: int = 1000, delay_range=(0.5, 1.5)) -> Iterable[Dict]:
    """Yield tweet dicts using snscrape. Falls back to no-op if snscrape missing."""
    if sntwitter is None:
        logging.error("snscrape not available. Install it via `pip install snscrape`.")
        return

    for q in queries:
        logging.info(f"Collecting for query: {q}")
        try:
            scraper = sntwitter.TwitterSearchScraper(q)
            count = 0
            for tweet in scraper.get_items():
             
                yield {
                    "tweet_id": int(tweet.id),
                    "username": str(getattr(tweet.user, "username", "")),
                    "user_id": int(getattr(tweet.user, "id", 0) or 0),
                    "timestamp": getattr(tweet, "date", None),
                    "content": tweet.rawContent if hasattr(tweet, "rawContent") else tweet.content,
                    "like_count": int(getattr(tweet, "likeCount", 0) or 0),
                    "retweet_count": int(getattr(tweet, "retweetCount", 0) or 0),
                    "reply_count": int(getattr(tweet, "replyCount", 0) or 0),
                    "quote_count": int(getattr(tweet, "quoteCount", 0) or 0),
                    "lang": getattr(tweet, "lang", None),
                    "source": "collector/snscrape",
                    "query": q,
                    "url": f"https://x.com/{getattr(tweet.user, 'username', '')}/status/{tweet.id}",
                }
                count += 1
                if count >= limit_per_query:
                    break
           
            time.sleep(random.uniform(*delay_range))
        except Exception as e:
            logging.exception(f"Error collecting for query: {q}: {e}")
          
            time.sleep(random.uniform(2.0, 4.0))
            continue
