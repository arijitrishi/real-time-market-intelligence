import argparse, os, sys, logging
from datetime import datetime, timedelta, timezone
import pandas as pd

from .collect import build_queries, collect_tweets
from .process import clean_dataframe
from .store import write_parquet
from .signals import compute_per_tweet_signals, aggregate_signals
from .plot import plot_signal

UTC = timezone.utc

def _now_utc():
    return datetime.now(tz=UTC)

def parse_args():
    ap = argparse.ArgumentParser(description="Market Intel Pipeline (Twitter/X)")
    ap.add_argument("--hashtags", type=str, default="#nifty50,#sensex,#intraday,#banknifty", help="comma‑separated hashtags/queries")
    ap.add_argument("--limit", type=int, default=2200, help="target total tweets (split per query)")
    ap.add_argument("--hours", type=int, default=24, help="lookback window in hours")
    ap.add_argument("--out", type=str, default="data/runs/run", help="output directory")
    ap.add_argument("--ingest", type=str, default="", help="optional CSV/JSONL path to ingest instead of scraping")
    return ap.parse_args()

def main():
    logging.basicConfig(level=logging.INFO, format="%(asctime)s %(levelname)s %(message)s")
    args = parse_args()
    os.makedirs(args.out, exist_ok=True)

    if args.ingest:
        logging.info(f"Ingesting from local file: {args.ingest}")
        if args.ingest.endswith(".json") or args.ingest.endswith(".jsonl"):
            df_raw = pd.read_json(args.ingest, lines=args.ingest.endswith(".jsonl"))
        else:
            df_raw = pd.read_csv(args.ingest)
    else:
        until = _now_utc()
        since = until - timedelta(hours=args.hours)
        hashtags = [h.strip() for h in args.hashtags.split(",") if h.strip()]
        queries = build_queries(hashtags, since, until)
        per_query = max(1, args.limit // max(1, len(queries)))
        rows = []
        for row in collect_tweets(queries, limit_per_query=per_query):
            rows.append(row)
        df_raw = pd.DataFrame(rows)

 
    if not df_raw.empty:
        write_parquet(df_raw, args.out, "raw")
    else:
        logging.warning("No data collected. Proceeding with empty frames.")


    df_clean = clean_dataframe(df_raw)
    write_parquet(df_clean, args.out, "clean")


    df_signals = compute_per_tweet_signals(df_clean)
    df_agg = aggregate_signals(df_signals, freq="5min")
    write_parquet(df_signals, args.out, "signals")
    write_parquet(df_agg, args.out, "agg_signals")

 
    plot_path = os.path.join(args.out, "signal_plot.png")
    plot_signal(df_agg, plot_path)
    logging.info(f"Pipeline completed. Outputs in: {args.out}")

if __name__ == "__main__":
    sys.exit(main())
