"""全站共用樣式。每一頁開頭都呼叫 apply()，直接用網址打開某一頁時樣式才不會漏掉。"""

import streamlit as st

CSS = """
<style>
.dish-card {border: 1px solid #e7dccd; border-radius: 16px; padding: 22px 24px;
            background: #fffaf3; color: #2f2d2b; margin: 8px 0 16px;}
.dish-name {font-size: 2rem; font-weight: 700; margin: 0 0 6px; color: #2f2d2b;}
.tag {display: inline-block; padding: 2px 10px; margin-right: 6px; border-radius: 999px;
      background: #f3e6d3; color: #5a4632; font-size: 0.85rem;}
.roulette {font-size: 2.2rem; font-weight: 700; text-align: center; padding: 28px 0;
           border: 2px dashed #e0c9a6; border-radius: 16px; margin: 8px 0 16px;
           background: #fffaf3; color: #2f2d2b;}
.sub-box {border-left: 4px solid #d9822b; background: #fff4e6; padding: 10px 14px;
          border-radius: 6px; margin: 6px 0; color: #4a3520;}
.photo-placeholder {font-size: 4rem; text-align: center; padding: 28px 0;
                     background: #f3e6d3; border-radius: 16px; margin-bottom: 8px;}
.post-dish {font-size: 1.6rem; font-weight: 800; color: #c0392b; line-height: 1.3;
            margin: 4px 0 2px;}
.post-meta {font-size: 0.9rem; color: #a08a74; margin-bottom: 10px;}
.post-body {font-size: 1.05rem; color: inherit; line-height: 1.6; white-space: pre-wrap;
            margin-bottom: 8px;}
.post-time {font-size: 0.8rem; color: #999;}
/* 烹飪步驟：「步驟 N」固定一欄，說明文字在右邊一欄，換行時對齊說明欄 */
.st-key-steps [data-testid="stCheckbox"] p {display: grid; grid-template-columns: 4.2em 1fr;
                                            column-gap: 0.3em; margin: 0;}
.st-key-steps [data-testid="stCheckbox"] p strong {white-space: nowrap;}
/* 手機版導覽列：Streamlit 在 768px 以下會把上方導覽收進側邊欄，所以手機另外顯示一排頁面按鈕 */
.st-key-mobile-nav {gap: 4px !important; margin-bottom: 4px; flex-wrap: nowrap !important;}
.st-key-mobile-nav > div {width: auto !important; flex: 0 0 auto !important; min-width: 0 !important;}
.st-key-mobile-nav a {border: 1px solid #e7dccd; border-radius: 999px; padding: 0 6px !important;
                      background: #fffaf3; gap: 2px !important;}
.st-key-mobile-nav a p, .st-key-mobile-nav a span {font-size: 0.78rem !important; white-space: nowrap;}
@media (min-width: 768px) {.st-key-mobile-nav {display: none !important;}}
</style>
"""


PAGES = [
    ("views/draw.py", "今天煮什麼", "🎲"),
    ("views/recipe.py", "食譜", "📖"),
    ("views/share.py", "料理分享", "📸"),
    ("views/meetup.py", "揪蹭飯", "🍲"),
]


def apply() -> None:
    """載入共用樣式，並在手機版頁面最上方放一排頁面按鈕。"""
    st.html(CSS)
    with st.container(horizontal=True, key="mobile-nav"):
        for path, label, icon in PAGES:
            st.page_link(path, label=label, icon=icon)
