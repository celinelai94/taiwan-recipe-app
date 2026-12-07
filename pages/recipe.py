"""功能 2、3：食材清單與烹飪教學（負責：技術負責人）"""

import streamlit as st

from utils.data import difficulty_label, ready_recipes

st.title("📖 食譜")

recipes = ready_recipes()
names = recipes["name"].tolist()

# 從抽籤頁點進來時，自動選好抽到的那道菜
default = st.session_state.get("selected")
index = names.index(default) if default in names else 0
name = st.selectbox("選一道料理", names, index=index)
st.session_state["selected"] = name
r = recipes[recipes["name"] == name].iloc[0]

st.markdown(
    f"<span class='tag'>{r['category']}</span>"
    f"<span class='tag'>{difficulty_label(r['difficulty'])}</span>"
    f"<span class='tag'>約 {r['minutes']} 分鐘</span>"
    f"<span class='tag'>{r['servings']} 人份</span>",
    unsafe_allow_html=True,
)
if str(r["photo"]).startswith("http"):
    st.image(r["photo"], use_container_width=True)

tab_shop, tab_cook = st.tabs(["🛒 食材清單", "👩‍🍳 烹飪步驟"])

# ---- 功能 2：食材清單（可勾選，變成購物清單）----
with tab_shop:
    st.caption("勾選家裡已經有的食材，下方會整理出還要買的東西")
    have = []
    for i, item in enumerate(r["ingredient_list"]):
        if st.checkbox(item, key=f"have-{name}-{i}"):
            have.append(item)
    to_buy = [x for x in r["ingredient_list"] if x not in have]

    if to_buy:
        with st.container(border=True):
            st.markdown("**🛒 還要買：**\n\n" + "\n".join(f"- {x}" for x in to_buy))
    else:
        st.success("食材都備齊了，可以開煮！")

    if r["substitute_list"]:
        st.markdown("**🌍 在國外買不到？可以這樣替代**")
        for s in r["substitute_list"]:
            st.markdown(f"<div class='sub-box'>{s}</div>", unsafe_allow_html=True)

# ---- 功能 3：烹飪教學（一步一步做）----
with tab_cook:
    steps = r["step_list"]
    done = 0
    for i, step in enumerate(steps, start=1):
        if st.checkbox(f"**步驟 {i}**　{step}", key=f"step-{name}-{i}"):
            done += 1
    st.progress(done / len(steps) if steps else 0, text=f"完成 {done} / {len(steps)} 步")
    if steps and done == len(steps):
        st.balloons()
        st.success("完成了！要不要拍張照分享給大家？")
        if st.button("📸 去分享我的料理"):
            st.switch_page("pages/share.py")

if str(r["source"]).startswith("http"):
    st.caption(f"食譜參考來源：[{r['source'][:60]}…]({r['source']})")
