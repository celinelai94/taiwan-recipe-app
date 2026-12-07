"""食譜資料的讀取與整理。

資料來源優先順序：
1. Google 試算表（在 config 裡設定 SHEET_CSV_URL，且試算表要開「知道連結的人都能檢視」）
2. 本機的 data/recipes.csv（離線或試算表讀不到時使用）
"""

import io
import re
import urllib.request
from pathlib import Path

import pandas as pd
import streamlit as st

BASE_DIR = Path(__file__).resolve().parent.parent
DATA_DIR = BASE_DIR / "data"
PHOTO_DIR = BASE_DIR / "photos"
LOCAL_CSV = DATA_DIR / "recipes.csv"
SHARES_CSV = DATA_DIR / "shares.csv"
NEW_RECIPES_CSV = DATA_DIR / "new_recipes.csv"

# 組員的「食譜資料庫」Google 試算表，匯出成 CSV 的網址
SHEET_ID = "1afcfo3_gUN2A27dtpWx3NqepVBHXBctMohztzvCbfBQ"
SHEET_GID = "984007551"
SHEET_CSV_URL = (
    f"https://docs.google.com/spreadsheets/d/{SHEET_ID}/export?format=csv&gid={SHEET_GID}"
)

# 試算表欄位名稱 → 程式裡用的英文名稱
COLUMNS = {
    "菜名": "name",
    "分類": "category",
    "難度": "difficulty",
    "時間（分鐘）": "minutes",
    "份量（人）": "servings",
    "食材": "ingredients",
    "步驟": "steps",
    "替代食材": "substitutes",
    "照片": "photo",
    "來源": "source",
}


def _split_ingredients(text: str) -> list[str]:
    """食材用全形分號「；」或半形「;」分開。"""
    parts = re.split(r"[；;]", str(text))
    return [p.strip() for p in parts if p.strip()]


def _split_steps(text: str) -> list[str]:
    """步驟用「｜」或「|」分開，並去掉開頭的「1.」「2.」編號。"""
    parts = re.split(r"[｜|]", str(text))
    steps = []
    for p in parts:
        p = re.sub(r"^\s*\d+\s*[\.、．]\s*", "", p.strip())
        if p:
            steps.append(p)
    return steps


def _split_substitutes(text: str) -> list[str]:
    if not text or str(text).strip() in ("", "nan") or "無替代需求" in str(text):
        return []
    return [p.strip() for p in re.split(r"[；;]", str(text)) if p.strip()]


def _clean(df: pd.DataFrame) -> pd.DataFrame:
    df = df.rename(columns=COLUMNS)
    df = df[[c for c in COLUMNS.values() if c in df.columns]].copy()
    df = df.fillna("")
    # 只保留食材和步驟都填好的菜，還在整理中的先不放進抽籤
    df["ready"] = (df["ingredients"].astype(str).str.strip() != "") & (
        df["steps"].astype(str).str.strip() != ""
    )
    df["difficulty"] = pd.to_numeric(df["difficulty"], errors="coerce").fillna(1).astype(int)
    df["minutes"] = pd.to_numeric(df["minutes"], errors="coerce").fillna(0).astype(int)
    df["servings"] = pd.to_numeric(df["servings"], errors="coerce").fillna(1).astype(int)
    df["ingredient_list"] = df["ingredients"].apply(_split_ingredients)
    df["step_list"] = df["steps"].apply(_split_steps)
    df["substitute_list"] = df["substitutes"].apply(_split_substitutes)
    df["name"] = df["name"].astype(str).str.strip()
    df = df[df["name"] != ""]
    return df.reset_index(drop=True)


@st.cache_data(ttl=600, show_spinner=False)
def load_recipes() -> tuple[pd.DataFrame, str]:
    """回傳 (食譜表, 資料來源說明)。試算表每 10 分鐘重新讀一次。"""
    try:
        with urllib.request.urlopen(SHEET_CSV_URL, timeout=5) as resp:
            df = pd.read_csv(io.BytesIO(resp.read()), dtype=str)
        if "菜名" not in df.columns:  # 試算表沒開放分享時，會拿到登入頁而不是 CSV
            raise ValueError("not a recipe sheet")
        source = "Google 試算表（即時）"
    except Exception:
        df = pd.read_csv(LOCAL_CSV, dtype=str)
        source = "本機備份 data/recipes.csv"
    return _clean(df), source


def ready_recipes() -> pd.DataFrame:
    df, _ = load_recipes()
    return df[df["ready"]].reset_index(drop=True)


def get_recipe(name: str) -> pd.Series | None:
    df = ready_recipes()
    match = df[df["name"] == name]
    return None if match.empty else match.iloc[0]


def difficulty_label(level: int) -> str:
    return {1: "簡單", 2: "普通", 3: "挑戰"}.get(int(level), "簡單")


def load_shares() -> pd.DataFrame:
    if SHARES_CSV.exists():
        return pd.read_csv(SHARES_CSV, dtype=str).fillna("")
    return pd.DataFrame(columns=["time", "nickname", "country", "dish", "comment", "photo"])


def save_share(row: dict) -> None:
    df = pd.concat([load_shares(), pd.DataFrame([row])], ignore_index=True)
    df.to_csv(SHARES_CSV, index=False)


def save_new_recipe(row: dict) -> None:
    """使用者投稿的新食譜先存在 new_recipes.csv，組員確認後再搬進正式的試算表。"""
    old = (
        pd.read_csv(NEW_RECIPES_CSV, dtype=str)
        if NEW_RECIPES_CSV.exists()
        else pd.DataFrame(columns=list(COLUMNS.keys()) + ["投稿人", "投稿時間"])
    )
    pd.concat([old, pd.DataFrame([row])], ignore_index=True).to_csv(NEW_RECIPES_CSV, index=False)
