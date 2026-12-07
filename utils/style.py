"""全站共用樣式：茄芷袋配色＋米白暖底＋思源宋體。

每一頁開頭都呼叫 apply()，直接用網址打開某一頁時樣式才不會漏掉。
"""

import streamlit as st

# 茄芷袋配色
RED = "#C8262B"     # 袋紅：重點（料理名稱、主要按鈕）
BLUE = "#1F4E9A"    # 袋藍：替代食材、連結
GREEN = "#2F8A4E"   # 袋綠：分類、時間等補充資訊
INK = "#2E2620"     # 文字（帶暖的深咖啡黑）
BROWN = "#6B4426"   # 標題棕
MUTED = "#7D7064"   # 次要文字
PAPER = "#F7F3EC"   # 米白底
CARD = "#FFFDF9"    # 卡片底（比米白再亮一點）
CLOTH = "#EFE8DC"   # 淺米色塊
LINE = "#E3D9CA"    # 邊框

# 茄芷袋條紋：紅、藍、綠三條橫向粗線疊在一起，中間夾細白線（像袋子的編織紋）
BAND_H = 20  # 條紋總高度（px）
BAND = (
    f"linear-gradient(180deg, {RED} 0 5px, {CARD} 5px 7.5px, {BLUE} 7.5px 12.5px, "
    f"{CARD} 12.5px 15px, {GREEN} 15px 20px)"
)

CSS = f"""
<style>
/* 思源宋體（Noto Serif TC，SIL OFL 1.1），切成小檔，瀏覽器只下載用到的字 */
@import url("/app/static/fonts/noto-serif-tc/400.css");
@import url("/app/static/fonts/noto-serif-tc/700.css");
html, body, [data-testid="stApp"] {{letter-spacing: 0.04em;}}
h1, h2, h3, .dish-name, .post-dish, .photo-placeholder .name {{font-weight: 700 !important;}}
h1, h2, h3 {{color: {BROWN} !important;}}
.site-name {{color: {BROWN} !important;}}
/* 提示框（st.info）原本是冷藍色，改成米色底＋棕色左線，配合暖色調 */
[data-testid="stAlert"]:has([data-testid="stAlertContentInfo"]) > div {{
  background: {CLOTH} !important; border-left: 4px solid {BROWN}; border-radius: 4px;}}
[data-testid="stAlertContentInfo"], [data-testid="stAlertContentInfo"] p {{color: {INK} !important;}}
/* 隱藏 Streamlit 的開發者按鈕，讓網站像獨立的 App */
[data-testid="stToolbarActions"], [data-testid="stMainMenu"],
[data-testid="stAppDeployButton"] {{display: none !important;}}

/* 頁首：茄芷袋條紋＋網站名稱 */
.bag-stripe {{height: {BAND_H}px; background: {BAND}; margin: 0 0 10px;}}
/* 電腦版：頂端列放導覽，內容從頂端列下方開始 */
[data-testid="stMainBlockContainer"] {{padding-top: 4.5rem;}}
/* 手機版：頂端列只剩用不到的側邊欄按鈕，整個藏起來，條紋直接貼在最上面 */
@media (max-width: 767px) {{
  header[data-testid="stHeader"] {{display: none !important;}}
  [data-testid="stMainBlockContainer"] {{padding-top: 1.25rem;}}
}}
.site-name {{font-size: 0.95rem; color: {RED}; letter-spacing: 0.08em; margin: 0;}}
h1 {{letter-spacing: 0.02em;}}

/* 抽籤：轉動中的名字、抽到的結果卡片（四邊是茄芷袋條紋） */
.roulette {{font-size: 2.4rem; text-align: center; margin: 8px 0 16px; color: {INK};
           padding: calc({BAND_H}px + 28px) 0;
           background: {BAND} top / 100% {BAND_H}px no-repeat, {BAND} bottom / 100% {BAND_H}px no-repeat, {CARD};}}
.dish-card {{background: {BAND} top / 100% {BAND_H}px no-repeat, {CARD}; color: {INK};
            border: 1px solid {LINE}; border-top: 0;
            padding: calc({BAND_H}px + 18px) 22px 20px; margin: 8px 0 16px;}}
.dish-card .hint {{color: {MUTED}; font-size: 0.9rem; margin: 0;}}
.dish-name {{font-size: 2.6rem; color: {RED}; line-height: 1.25; margin: 4px 0 8px;}}
.meta {{color: {GREEN}; font-size: 0.95rem; margin: 0 0 4px;}}
.dish-card .count {{color: {MUTED}; font-size: 0.9rem; margin: 0;}}

/* 食譜頁 */
.sub-box {{border-left: 4px solid {BLUE}; background: #EEF2F9; padding: 10px 14px;
          margin: 6px 0; color: #183C77;}}
.photo-placeholder {{background: {BAND} top / 100% {BAND_H}px no-repeat, {CLOTH}; text-align: center;
                    padding: calc({BAND_H}px + 36px) 12px 40px; margin-bottom: 8px;}}
.photo-placeholder .name {{font-size: 2rem; color: {MUTED}; margin: 0;}}
.photo-placeholder .note {{font-size: 0.9rem; color: {MUTED}; margin: 4px 0 0;}}

/* 分享牆卡片 */
.post-dish {{font-size: 1.6rem; color: {RED}; line-height: 1.3; margin: 4px 0 2px;}}
.post-meta {{font-size: 0.9rem; color: {GREEN}; margin-bottom: 10px;}}
.post-body {{font-size: 1.05rem; color: inherit; line-height: 1.7; white-space: pre-wrap;
            margin-bottom: 8px;}}
.post-time {{font-size: 0.8rem; color: {MUTED};}}

/* 烹飪步驟：「步驟 N」固定一欄，說明文字在右邊一欄，換行時對齊說明欄 */
.st-key-steps [data-testid="stCheckbox"] p {{display: grid; grid-template-columns: 4.2em 1fr;
                                            column-gap: 0.3em; margin: 0;}}
.st-key-steps [data-testid="stCheckbox"] p strong {{white-space: nowrap; color: {RED};
                                                   font-weight: 400;}}

/* 手機版導覽列：Streamlit 在 768px 以下會把上方導覽收進側邊欄，所以手機另外顯示一排 */
.st-key-mobile-nav {{gap: 2px !important; margin-bottom: 2px; flex-wrap: nowrap !important;}}
.st-key-mobile-nav > div {{width: auto !important; flex: 0 0 auto !important; min-width: 0 !important;}}
.st-key-mobile-nav a {{padding: 2px 8px !important; border-radius: 0 !important;
                      border-bottom: 3px solid transparent;}}
.st-key-mobile-nav a p, .st-key-mobile-nav a span {{font-size: 0.95rem !important; white-space: nowrap;}}
@media (min-width: 768px) {{.st-key-mobile-nav {{display: none !important;}}}}
</style>
"""

PAGES = [
    ("views/draw.py", "抽一道"),
    ("views/recipe.py", "食譜"),
    ("views/share.py", "分享"),
    ("views/meetup.py", "揪蹭飯"),
]


def apply() -> None:
    """載入共用樣式、頁首條紋，並在手機版放一排頁面按鈕。"""
    st.html(CSS)
    st.html("<div class='bag-stripe'></div><p class='site-name'>今天煮台灣味</p>")
    with st.container(horizontal=True, key="mobile-nav"):
        for path, label in PAGES:
            st.page_link(path, label=label)
