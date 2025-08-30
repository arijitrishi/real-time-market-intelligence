import os, logging
import pandas as pd

def ensure_dir(path: str):
    os.makedirs(path, exist_ok=True)

def write_parquet(df: pd.DataFrame, out_dir: str, name: str):
    ensure_dir(out_dir)
    path = os.path.join(out_dir, f"{name}.parquet")
    df.to_parquet(path, index=False)
    logging.info(f"Wrote {path}")
    return path
