"""功能 4：料理分享（簡化版：資料存在本機 data/shares.csv 和 photos/）"""

from datetime import datetime
from pathlib import Path

import streamlit as st

from utils.data import (
    PHOTO_DIR,
    load_shares,
    ready_recipes,
    save_new_recipe,
    save_share,
)

st.title("📸 料理分享")
st.caption("同在國外的台灣人，看看大家今天煮了什麼")

# 送出表單後會重新整理頁面，成功訊息先暫存起來，重整後再顯示
if msg := st.session_state.pop("flash", None):
    st.success(msg)

COUNTRIES = ["日本", "韓國", "美國", "加拿大", "英國", "德國", "法國", "荷蘭", "澳洲", "其他"]

tab_wall, tab_post, tab_new = st.tabs(["🍱 分享牆", "✍️ 分享我的料理", "➕ 投稿新食譜"])

# ---- 分享牆 ----
with tab_wall:
    shares = load_shares()
    if shares.empty:
        st.info("還沒有人分享，當第一個吧！")
    else:
        country = st.selectbox("看哪個國家的分享？", ["全部"] + COUNTRIES)
        if country != "全部":
            shares = shares[shares["country"] == country]
        for _, s in shares.iloc[::-1].iterrows():  # 新的在上面
            with st.container(border=True):
                photo = PHOTO_DIR / s["photo"] if s["photo"] else None
                if photo and photo.exists():
                    st.image(str(photo), use_container_width=True)
                st.markdown(f"**{s['dish']}**　·　{s['nickname']}（{s['country']}）")
                st.write(s["comment"])
                st.caption(s["time"])

# ---- 分享我的料理 ----
with tab_post:
    with st.form("share-form", clear_on_submit=True):
        nickname = st.text_input("暱稱")
        country = st.selectbox("你在哪個國家？", COUNTRIES)
        dish = st.selectbox(
            "煮了哪道菜？",
            ready_recipes()["name"].tolist() + ["其他（寫在心得裡）"],
            index=None,
            placeholder="選一道料理",
        )
        comment = st.text_area("心得", placeholder="例如：用清酒代替米酒，味道也很像！")
        photo = st.file_uploader("料理照片", type=["jpg", "jpeg", "png"])
        sent = st.form_submit_button("分享", type="primary")

    if sent:
        if not nickname or not dish:
            st.warning("暱稱和料理要填喔")
        else:
            photo_name = ""
            if photo:
                PHOTO_DIR.mkdir(exist_ok=True)
                photo_name = f"{datetime.now():%Y%m%d%H%M%S}{Path(photo.name).suffix.lower()}"
                (PHOTO_DIR / photo_name).write_bytes(photo.getvalue())
            save_share(
                {
                    "time": f"{datetime.now():%Y-%m-%d %H:%M}",
                    "nickname": nickname,
                    "country": country,
                    "dish": dish,
                    "comment": comment,
                    "photo": photo_name,
                }
            )
            st.session_state["flash"] = "分享成功！到「分享牆」看看吧"
            st.rerun()

# ---- 投稿新食譜 ----
with tab_new:
    st.caption("有私房台灣菜？投稿後組員確認，就會加進抽籤名單")
    with st.form("new-recipe-form", clear_on_submit=True):
        name = st.text_input("菜名")
        c1, c2, c3 = st.columns(3)
        category = c1.selectbox("分類", ["家常菜", "麵飯", "湯品", "點心"])
        level = c2.selectbox("難度", [1, 2, 3], format_func=lambda x: ["簡單", "普通", "挑戰"][x - 1])
        minutes = c3.number_input("時間（分鐘）", 5, 180, 20, step=5)
        ingredients = st.text_area("食材（一行一樣，記得寫份量）", placeholder="雞蛋 2 顆\n番茄 1 顆")
        steps = st.text_area("步驟（一行一步）", placeholder="番茄切塊\n蛋打散下鍋")
        subs = st.text_input("國外買不到的話，可以用什麼替代？（選填）")
        author = st.text_input("你的暱稱")
        sent_new = st.form_submit_button("投稿", type="primary")

    if sent_new:
        if not (name and ingredients and steps):
            st.warning("菜名、食材、步驟都要填喔")
        else:
            lines = lambda t: [x.strip() for x in t.splitlines() if x.strip()]
            save_new_recipe(
                {
                    "菜名": name,
                    "分類": category,
                    "難度": level,
                    "時間（分鐘）": minutes,
                    "份量（人）": 1,
                    "食材": "；".join(lines(ingredients)),
                    "步驟": "｜".join(f"{i}. {s}" for i, s in enumerate(lines(steps), 1)),
                    "替代食材": subs,
                    "照片": "",
                    "來源": f"使用者投稿：{author}",
                    "投稿人": author,
                    "投稿時間": f"{datetime.now():%Y-%m-%d %H:%M}",
                }
            )
            st.session_state["flash"] = "投稿成功，謝謝你！組員確認後就會加進抽籤 🙌"
            st.rerun()
