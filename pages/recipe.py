"""功能 2、3：食材清單與烹飪教學（負責：技術負責人）"""

import streamlit as st

from utils.style import apply as apply_style

from utils.data import difficulty_label, ready_recipes

apply_style()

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
CATEGORY_ICONS = {"家常菜": "🍳", "麵飯": "🍜", "湯品": "🥣", "點心": "🥞"}

if str(r["photo"]).startswith("http"):
    st.image(r["photo"], use_container_width=True)
    # 照片來源格式：作者｜授權｜原始頁面網址（免費授權照片一定要標註）
    credit = [x.strip() for x in str(r["photo_credit"]).split("｜")]
    if len(credit) == 3:
        st.caption(f"照片：{credit[0]}／{credit[1]}，取自[維基共享資源]({credit[2]})")
else:
    icon = CATEGORY_ICONS.get(r["category"], "🍽️")
    st.markdown(f"<div class='photo-placeholder'>{icon}</div>", unsafe_allow_html=True)

if str(r["source"]).startswith("http"):
    st.link_button("看原始食譜 ↗", r["source"])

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
    # 放進有 key 的容器，樣式（utils/style.py 的 .st-key-steps）才能讓「步驟 N」和說明分成兩欄
    with st.container(key="steps"):
        for i, step in enumerate(steps, start=1):
            if st.checkbox(f"**步驟 {i}** {step}", key=f"step-{name}-{i}"):
                done += 1
    st.progress(done / len(steps) if steps else 0, text=f"完成 {done} / {len(steps)} 步")
    if steps and done == len(steps):
        st.balloons()
        st.success("完成了！要不要拍張照分享給大家？")
        if st.button("📸 去分享我的料理"):
            st.switch_page("pages/share.py")

