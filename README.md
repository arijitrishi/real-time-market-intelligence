# Real‑Time Market Intelligence (Twitter/X) – Assignment Solution

This repository contains a **production‑style, end‑to‑end pipeline** to collect, process, store, analyze, and visualize tweets related to the Indian stock market (e.g., `#nifty50`, `#sensex`, `#intraday`, `#banknifty`) **without using any paid APIs**.

> ⚖️ **Compliance note:** This project demonstrates techniques using publicly available web data for educational/assessment purposes. When running it, ensure you comply with the target site's Terms of Service, robots directives, and local laws. Do not bypass CAPTCHAs or technical access controls. Rate-limit your requests and prefer cached/replayable artifacts where possible.

---

## 🧱 Tech Stack

- **Python 3.10+**
- **snscrape** for X/Twitter search scraping (no paid API)
- **pandas**, **numpy**, **pyarrow** for memory‑efficient processing & **Parquet** storage
- **scikit‑learn** for TF‑IDF vectorization
- **matplotlib** for memory‑efficient plotting (with downsampling helpers)
- **logging** for structured logs

---

## 🚀 Quickstart (Step‑by‑Step)

1. **Create & activate a virtual environment**
   ```bash
   python -m venv .venv
   # Windows
   .venv\Scripts\activate
   # macOS/Linux
   source .venv/bin/activate
   ```

2. **Install dependencies**
   ```bash
   pip install --upgrade pip
   pip install -r requirements.txt
   ```

3. **Run the full pipeline** (collect → clean → store → signals → plot)
   ```bash
     python -m src.main --hashtags "#nifty50,#sensex,#intraday,#banknifty" --limit 2200 --hours 24 --out data\runs\run1
   ```

   - By default, it fetches tweets from the **last 24 hours** for the given hashtags.
   - Output includes: `raw.parquet`, `clean.parquet`, `signals.parquet`, and `signal_plot.png`.

4. **Explore results**
   - Parquet files in `data/runs/...`
   - Plot image: `signal_plot.png` shows a time series of the aggregated composite trading signal.

---

## 📁 Repository Layout

```
qode_assignment/
├─ README.md
├─ requirements.txt
├─ docs/
│  └─ TECHNICAL_NOTES.md
├─ src/
│  ├─ main.py
│  ├─ collect.py
│  ├─ process.py
│  ├─ store.py
│  ├─ signals.py
│  └─ plot.py
└─ data/
   └─ samples/
      ├─ sample_raw.parquet
      └─ sample_clean.parquet
```

---

## 🧪 Sample Data

We provide `data/samples/*.parquet` with a **tiny synthetic sample** to validate the pipeline stages without network access.

---

## ❗ Fallback Strategy

If scraping is temporarily unavailable (e.g., site changes), the code will:
- Log the failure and **continue** processing any available cached/previous data in `data/`.
- Allow you to **ingest CSV/JSON** via `--ingest` to run downstream steps for demonstration.

See **docs/TECHNICAL_NOTES.md** for scalability, complexity, and design trade‑offs.
