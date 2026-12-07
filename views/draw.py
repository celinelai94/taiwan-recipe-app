"""功能 1：每日料理抽籤（負責：技術負責人）"""

import random
import time

import streamlit as st

from utils.style import apply as apply_style

from utils.data import difficulty_label, ready_recipes

apply_style()

st.title("今天煮什麼？")
st.caption("在國外不知道煮什麼，就從家常菜裡抽一道。")

recipes = ready_recipes()

# ---- 篩選條件 ----
with st.expander("設定條件（可不填）", expanded=False):
    categories = sorted(c for c in recipes["category"].unique() if c)
    picked_cats = st.multiselect("想吃哪一類？", categories, default=categories)
    max_minutes = st.select_slider(
        "最多願意花幾分鐘？", options=[10, 15, 20, 30, 45, 60], value=60
    )
    max_level = st.radio(
        "難度上限", options=[1, 2, 3], index=2, horizontal=True, format_func=difficulty_label
    )

pool = recipes[
    recipes["category"].isin(picked_cats)
    & (recipes["minutes"] <= max_minutes)
    & (recipes["difficulty"] <= max_level)
]
st.write(f"符合條件的料理有 **{len(pool)}** 道")

# ---- 抽籤 ----
label = "換一道" if st.session_state.get("drawn") else "開始抽籤"
clicked = st.button(label, type="primary", use_container_width=True, disabled=pool.empty)
slot = st.empty()
if clicked:
    names = pool["name"].tolist()
    # 名字快速輪轉、越轉越慢，做出輪盤的感覺
    for delay in [0.05] * 10 + [0.08] * 5 + [0.15] * 3 + [0.25] * 2:
        slot.markdown(f"<div class='roulette'>{random.choice(names)}</div>", unsafe_allow_html=True)
        time.sleep(delay)
    st.session_state["drawn"] = random.choice(names)
    st.rerun()  # 重新整理畫面，讓按鈕變成「再抽一次」

if pool.empty:
    st.info("沒有符合條件的料理，放寬時間或難度再抽一次。")

drawn = st.session_state.get("drawn")
if drawn and drawn in pool["name"].values:
    r = pool[pool["name"] == drawn].iloc[0]
    slot.markdown(
        f"""
        <div class='dish-card'>
          <p class='hint'>今天就煮這道</p>
          <div class='dish-name'>{r['name']}</div>
          <p class='meta'>{r['category']}｜{difficulty_label(r['difficulty'])}｜約 {r['minutes']} 分鐘｜{r['servings']} 人份</p>
          <p class='count'>{len(r['ingredient_list'])} 樣食材、{len(r['step_list'])} 個步驟</p>
        </div>
        """,
        unsafe_allow_html=True,
    )
    if st.button("就煮這道，看食譜", use_container_width=True):
        st.session_state["selected"] = drawn
        st.switch_page("views/recipe.py")
