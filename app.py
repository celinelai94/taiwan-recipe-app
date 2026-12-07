"""海外台灣學生食譜 App — 入口檔。

執行方式：streamlit run app.py
"""

import streamlit as st

st.set_page_config(page_title="今天煮台灣味", page_icon="🍳", layout="centered")

# 全站共用的樣式
st.markdown(
    """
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
    .post-dish {font-size: 1.6rem; font-weight: 800; color: #c0392b; line-height: 1.3;
                margin: 4px 0 2px;}
    .post-meta {font-size: 0.9rem; color: #a08a74; margin-bottom: 10px;}
    .post-body {font-size: 1.05rem; color: inherit; line-height: 1.6; white-space: pre-wrap;
                margin-bottom: 8px;}
    .post-time {font-size: 0.8rem; color: #999;}
    </style>
    """,
    unsafe_allow_html=True,
)

pages = [
    st.Page("pages/draw.py", title="今天煮什麼", icon="🎲", default=True),
    st.Page("pages/recipe.py", title="食譜", icon="📖"),
    st.Page("pages/share.py", title="料理分享", icon="📸"),
    st.Page("pages/meetup.py", title="揪蹭飯", icon="🍲"),
]
st.navigation(pages).run()
