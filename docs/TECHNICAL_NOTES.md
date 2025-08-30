# Technical Notes & Approach

## Overview
The pipeline is modular and stream‑friendly: **collect → process → store → analyze → visualize**.
It targets **>= 2,000 tweets in the last 24h** for Indian market hashtags, then converts text to **quantitative signals**.

## Design Highlights
- **No paid APIs**: uses `snscrape` to access publicly available search results.
- **Robustness**: graceful fallbacks, structured logging, and clear CLI entry points.
- **Efficiency**: Parquet storage, vectorized ops, minimal materialization, and downsampling for viz.
- **Scalability**: concurrency knobs, chunked writes, stateless stages to scale horizontally.

## Data Model (Parquet schema)
`raw.parquet`
- `tweet_id: int64`
- `username: string`
- `user_id: int64`
- `timestamp: timestamp[ns, UTC]`
- `content: string`
- `like_count: int64`
- `retweet_count: int64`
- `reply_count: int64`
- `quote_count: int64`
- `lang: string`
- `source: string` (collector name/version)
- `query: string` (which query pulled it)
- `url: string`

`clean.parquet` (adds normalized fields)
- `clean_text: string` (urls stripped, whitespace normalized, lowercased)
- `mentions: list[string]`
- `hashtags: list[string]`
- `tokens: list[string]`
- `is_retweet: bool`

`signals.parquet` (per‑tweet features + window aggregations)
- `tfidf_norm: float32` (norm of TF‑IDF vector row)
- `bullish_lex: float32` (lexicon score)
- `bearish_lex: float32`
- `engagement: float32` (weighted: likes + 2*retweets + replies)
- `composite_signal: float32` (weighted blend of features)
- `t_window_start: timestamp` (5‑min bins)
- `signal_mean: float32`
- `signal_ci_low: float32`
- `signal_ci_high: float32`

## Complexity & Performance
- **Collection**: O(N) over tweets, streaming iterator. Concurrency optional (per‑query), with backoff.
- **Cleaning**: O(N * L) where L is average text length, vectorized regex & tokenization.
- **TF‑IDF**: O(N * V) where V is vocabulary size; bounded via `max_features`.
- **Aggregation**: O(N) grouping by 5‑minute windows.
- **Memory**: For 2–20k tweets, a few hundred MB. Use chunked writes and GC pressure relief between stages.

## Signal Construction
- **TF‑IDF**: `TfidfVectorizer(max_features=2000, ngram_range=(1,2), min_df=2)` → row norms as “intensity of information” proxy.
- **Domain lexicon** (tiny example, extendable): bullish words (buy, breakout, rally, uptrend, bullish, boom), bearish words (sell, crash, dump, downtrend, bearish).
- **Engagement weight**: `likes + 2*retweets + replies`.
- **Composite**: `sig = 0.5 * (bullish_lex - bearish_lex) + 0.5 * tfidf_norm` then multiply by `log1p(engagement)`.
- **Confidence intervals**: Normal approximation over per‑window signals with standard error; clamp if low counts.

## Memory‑Efficient Visualization
- **Downsampling**: Largest-Triangle-One-Bucket (LTOB) or simple reservoir sampling if points > 5,000.
- **Streaming**: Incremental writing of aggregated windows → plot from aggregated table, not raw tweets.

## Anti‑Bot & Rate Limiting (High‑Level)
- Respect ToS and robots directives.
- Limit request rate; exponential backoff on errors; cache results where allowed.
- Avoid aggressive parallelization; randomize short delays between queries.
- Do **not** attempt captcha solving or bypass technical controls.

## Scalability to 10×
- Partition Parquet by date/hash of `tweet_id` for parallel reads.
- Use `polars`/`pyarrow.dataset` or `dask` if concurrency across files is needed.
- Persist TF‑IDF model artefacts to avoid recomputation across batches.

## Deliverables Check
- ✅ Codebase with structure & docs
- ✅ README with setup
- ✅ Requirements
- ✅ Sample outputs
- ✅ Technical notes
