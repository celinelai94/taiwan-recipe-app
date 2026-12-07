"""功能 4：料理分享（雲端網站存到 Supabase；自己電腦測試時存在本機）"""

import html

import streamlit as st

from utils.style import apply as apply_style

from utils.data import PHOTO_DIR, ready_recipes
from utils.countries import COUNTRIES
from utils.storage import load_shares, save_new_recipe, save_share, using_cloud

apply_style()

st.title("📸 料理分享")
st.caption("同在國外的台灣人，看看大家今天煮了什麼")
if not using_cloud():
    st.caption("（本機測試模式：分享內容存在這台電腦的 data/ 和 photos/ 資料夾）")

# 送出表單後會重新整理頁面，成功訊息先暫存起來，重整後再顯示
if msg := st.session_state.pop("flash", None):
    st.success(msg)


def _known(value: str) -> bool:
    """舊資料裡的「其他」不顯示，避免分享牆看不懂。"""
    return bool(value) and not value.startswith("其他")


tab_wall, tab_post, tab_new = st.tabs(["🍱 分享牆", "✍️ 分享我的料理", "➕ 投稿新食譜"])

# ---- 分享牆 ----
with tab_wall:
    try:
        shares = load_shares()
    except Exception:
        shares = None
    if shares is None:
        st.warning("分享牆暫時無法載入，請稍後再試 🙏")
    elif shares.empty:
        st.info("還沒有人分享，當第一個吧！")
    else:
        posted = [c for c in COUNTRIES if c in set(shares["country"])]
        country = st.selectbox("看哪個國家的分享？", ["全部"] + posted)
        if country != "全部":
            shares = shares[shares["country"] == country]
        for _, s in shares.iterrows():  # 新的在上面
            with st.container(border=True):
                if s["photo"].startswith("http"):
                    st.image(s["photo"], use_container_width=True)
                elif s["photo"] and (PHOTO_DIR / s["photo"]).exists():
                    st.image(str(PHOTO_DIR / s["photo"]), use_container_width=True)
                # 使用者輸入的文字一律先 escape，避免被塞進網頁程式碼
                dish = html.escape(s["dish"]) if _known(s["dish"]) else ""
                meta = f"👤 {html.escape(s['nickname'])}"
                if _known(s["country"]):
                    meta += f"　📍 {html.escape(s['country'])}"
                st.markdown(
                    (f"<div class='post-dish'>{dish}</div>" if dish else "")
                    + f"<div class='post-meta'>{meta}</div>"
                    + (f"<div class='post-body'>{html.escape(s['comment'])}</div>" if s["comment"] else "")
                    + f"<div class='post-time'>{html.escape(s['time'])}</div>",
                    unsafe_allow_html=True,
                )

# ---- 分享我的料理 ----
with tab_post:
    st.caption("🔒 分享會公開給所有人看，請用暱稱，也不要上傳有臉或個人資料的照片")
    with st.form(f"share-form-{st.session_state.get('share_n', 0)}"):
        nickname = st.text_input("暱稱")
        country = st.selectbox(
            "你在哪個國家？",
            COUNTRIES,
            index=None,
            placeholder="選擇或輸入國家（英文、中文都可以搜尋）",
        )
        dish = st.selectbox(
            "煮了哪道菜？",
            ready_recipes()["name"].tolist(),
            index=None,
            accept_new_options=True,  # 清單裡沒有的料理，可以直接輸入名稱
            placeholder="選一道，或直接輸入料理名稱",
        )
        comment = st.text_area("心得", placeholder="例如：用清酒代替米酒，味道也很像！")
        photo = st.file_uploader("料理照片", type=["jpg", "jpeg", "png"])
        sent = st.form_submit_button("分享", type="primary")

    if sent:
        if not nickname or not country or not dish:
            st.warning("暱稱、國家和料理都要填喔")
        else:
            try:
                with st.spinner("上傳中…"):
                    save_share(nickname, country, dish, comment, photo)
            except Exception:
                st.error("分享沒有成功，請稍後再試一次 🙏")
            else:
                st.session_state["share_n"] = st.session_state.get("share_n", 0) + 1  # 換一張空白表單
                st.session_state["flash"] = "分享成功！到「分享牆」看看吧"
                st.rerun()

# ---- 投稿新食譜 ----
with tab_new:
    st.caption("有私房台灣菜？投稿經團隊確認後，就會加進抽籤名單")
    with st.form(f"new-recipe-form-{st.session_state.get('recipe_n', 0)}"):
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
            try:
                save_new_recipe(
                    name=name,
                    category=category,
                    difficulty=level,
                    minutes=minutes,
                    ingredients="；".join(lines(ingredients)),
                    steps="｜".join(f"{i}. {s}" for i, s in enumerate(lines(steps), 1)),
                    substitutes=subs,
                    author=author,
                )
            except Exception:
                st.error("投稿沒有成功，請稍後再試一次 🙏")
            else:
                st.session_state["recipe_n"] = st.session_state.get("recipe_n", 0) + 1
                st.session_state["flash"] = "投稿成功，謝謝你！經團隊確認後就會加進抽籤 🙌"
                st.rerun()
