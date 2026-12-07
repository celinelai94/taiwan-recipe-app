"""海外台灣學生食譜 App — 入口檔。

執行方式：streamlit run app.py
"""

import streamlit as st

st.set_page_config(page_title="今天煮台灣味", page_icon="🍳", layout="centered")

# 全站共用的樣式在 utils/style.py，每一頁自己載入

pages = [
    st.Page("views/draw.py", title="今天煮什麼", icon="🎲", default=True),
    st.Page("views/recipe.py", title="食譜", icon="📖"),
    st.Page("views/share.py", title="料理分享", icon="📸"),
    st.Page("views/meetup.py", title="揪蹭飯", icon="🍲"),
]
st.navigation(pages, position="top").run()  # 導覽列放在頁面上方，不用打開側邊欄
