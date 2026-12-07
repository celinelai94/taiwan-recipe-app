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
                background: #fffaf3; margin: 8px 0 16px;}
    .dish-name {font-size: 2rem; font-weight: 700; margin: 0 0 6px;}
    .tag {display: inline-block; padding: 2px 10px; margin-right: 6px; border-radius: 999px;
          background: #f3e6d3; font-size: 0.85rem;}
    .roulette {font-size: 2.2rem; font-weight: 700; text-align: center; padding: 28px 0;
               border: 2px dashed #e0c9a6; border-radius: 16px; margin: 8px 0 16px;}
    .sub-box {border-left: 4px solid #d9822b; background: #fff4e6; padding: 10px 14px;
              border-radius: 6px; margin: 6px 0;}
    </style>
    """,
    unsafe_allow_html=True,
)

pages = [
    st.Page("pages/draw.py", title="今天煮什麼", icon="🎲", default=True),
    st.Page("pages/recipe.py", title="食譜", icon="📖"),
    st.Page("pages/share.py", title="料理分享", icon="📸"),
]
st.navigation(pages).run()
