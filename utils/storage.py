"""使用者分享與投稿的存放位置。

- 有設定 Supabase 金鑰（雲端網站）：存到 Supabase，主機重新啟動也不會消失
- 沒設定（在自己電腦測試）：存到本機的 data/ 和 photos/ 資料夾

金鑰放在 .streamlit/secrets.toml（本機）或 Streamlit Cloud 的 Secrets 設定，格式：
    [supabase]
    url = "https://xxxx.supabase.co"
    key = "sb_publishable_..."
"""

from datetime import datetime
from pathlib import Path

import pandas as pd
import streamlit as st

from utils.data import DATA_DIR, PHOTO_DIR

SHARES_CSV = DATA_DIR / "shares.csv"
NEW_RECIPES_CSV = DATA_DIR / "new_recipes.csv"
SHARE_COLUMNS = ["time", "nickname", "country", "dish", "comment", "photo"]


@st.cache_resource(show_spinner=False)
def _connect(url: str, key: str):
    """同一組網址＋金鑰只連線一次；金鑰換了就會重新連線。"""
    from supabase import create_client

    return create_client(url, key)


def _client():
    """有金鑰就連線 Supabase，沒有就回傳 None（改用本機檔案）。"""
    try:
        conf = st.secrets["supabase"]
        url, key = conf["url"].strip(), conf["key"].strip()
    except Exception:
        return None
    return _connect(url, key)


def using_cloud() -> bool:
    return _client() is not None


# ---------- 分享 ----------
def load_shares() -> pd.DataFrame:
    """回傳所有分享，新的在前面。photo 欄位是網址或本機檔名。"""
    db = _client()
    if db:
        rows = db.table("shares").select("*").order("created_at", desc=True).limit(200).execute().data
        df = pd.DataFrame(rows)
        if df.empty:
            return pd.DataFrame(columns=SHARE_COLUMNS)
        df["time"] = pd.to_datetime(df["created_at"]).dt.tz_convert("Asia/Taipei").dt.strftime("%Y-%m-%d %H:%M")
        df = df.rename(columns={"photo_url": "photo"})
        return df[SHARE_COLUMNS].fillna("")

    if SHARES_CSV.exists():
        return pd.read_csv(SHARES_CSV, dtype=str).fillna("").iloc[::-1].reset_index(drop=True)
    return pd.DataFrame(columns=SHARE_COLUMNS)


def save_share(nickname: str, country: str, dish: str, comment: str, photo=None) -> None:
    """photo 是 st.file_uploader 回傳的檔案，可以是 None。"""
    stamp = f"{datetime.now():%Y%m%d%H%M%S%f}"
    db = _client()

    if db:
        photo_url = ""
        if photo:
            path = f"{stamp}{Path(photo.name).suffix.lower()}"
            db.storage.from_("photos").upload(
                path, photo.getvalue(), {"content-type": photo.type or "image/jpeg"}
            )
            photo_url = db.storage.from_("photos").get_public_url(path)
        db.table("shares").insert(
            {"nickname": nickname, "country": country, "dish": dish, "comment": comment, "photo_url": photo_url}
        , returning="minimal").execute()
        return

    photo_name = ""
    if photo:
        PHOTO_DIR.mkdir(exist_ok=True)
        photo_name = f"{stamp}{Path(photo.name).suffix.lower()}"
        (PHOTO_DIR / photo_name).write_bytes(photo.getvalue())
    old = pd.read_csv(SHARES_CSV, dtype=str) if SHARES_CSV.exists() else pd.DataFrame(columns=SHARE_COLUMNS)
    row = {
        "time": f"{datetime.now():%Y-%m-%d %H:%M}",
        "nickname": nickname,
        "country": country,
        "dish": dish,
        "comment": comment,
        "photo": photo_name,
    }
    pd.concat([old, pd.DataFrame([row])], ignore_index=True).to_csv(SHARES_CSV, index=False)


# ---------- 投稿新食譜 ----------
def save_new_recipe(name, category, difficulty, minutes, ingredients, steps, substitutes, author) -> None:
    """投稿先存起來，組員確認後再手動搬進正式的食譜試算表。"""
    db = _client()
    if db:
        db.table("new_recipes").insert(
            {
                "name": name,
                "category": category,
                "difficulty": int(difficulty),
                "minutes": int(minutes),
                "ingredients": ingredients,
                "steps": steps,
                "substitutes": substitutes,
                "author": author,
            }
        , returning="minimal").execute()
        return

    row = {
        "菜名": name,
        "分類": category,
        "難度": difficulty,
        "時間（分鐘）": minutes,
        "份量（人）": 1,
        "食材": ingredients,
        "步驟": steps,
        "替代食材": substitutes,
        "照片": "",
        "來源": f"使用者投稿：{author}",
        "投稿時間": f"{datetime.now():%Y-%m-%d %H:%M}",
    }
    old = pd.read_csv(NEW_RECIPES_CSV, dtype=str) if NEW_RECIPES_CSV.exists() else pd.DataFrame()
    pd.concat([old, pd.DataFrame([row])], ignore_index=True).to_csv(NEW_RECIPES_CSV, index=False)
