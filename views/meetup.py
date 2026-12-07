"""功能 4b：揪蹭飯——同一個國家的台灣學生約一起煮飯、吃飯"""

from datetime import date, time

import streamlit as st

from utils.style import apply as apply_style

from utils.countries import COUNTRIES
from utils.data import ready_recipes
from utils.storage import join_meetup, load_meetups, save_meetup

FEE_TYPES = ["免費", "分攤食材費", "各自付費", "自備一道菜（Potluck）"]
FEE_HINTS = {
    "分攤食材費": "例如：每人約 1000 日圓",
    "各自付費": "例如：餐廳人均約 1500 日圓",
    "自備一道菜（Potluck）": "例如：每人帶一道菜或飲料",
}

apply_style()

st.title("🍲 揪蹭飯")
st.caption("同在國外的台灣人，一起煮一頓家鄉味")

if msg := st.session_state.pop("meetup_flash", None):
    st.success(msg)

st.info(
    "🛡️ 安全提醒：第一次見面建議約在公共空間或宿舍交誼廳；"
    "地點只寫大概區域，詳細地址等報名後再私下告訴對方。",
)

tab_list, tab_new = st.tabs(["📅 聚會列表", "📣 我要揪團"])

# ---- 聚會列表 ----
with tab_list:
    try:
        meetups = load_meetups()
    except Exception:
        meetups = None

    if meetups is None:
        st.warning("聚會列表暫時無法載入，請稍後再試 🙏")
    elif meetups.empty:
        st.info("目前還沒有聚會，到「我要揪團」當第一個發起人吧！")
    else:
        countries = [c for c in COUNTRIES if c in set(meetups["country"])]
        default = st.session_state.get("my_country")
        options = ["全部"] + countries
        pick = st.selectbox(
            "看哪個國家的聚會？",
            options,
            index=options.index(default) if default in options else 0,
        )
        if pick != "全部":
            meetups = meetups[meetups["country"] == pick]

        for _, m in meetups.iterrows():
            joined = m["participants"]
            left = m["capacity"] - len(joined)
            with st.container(border=True):
                st.markdown(f"### {m['title']}")
                if m["dish"]:
                    st.markdown(f"🍳 要煮：**{m['dish']}**")
                fee = m["fee_type"]
                if m["fee_note"] and fee != "免費":
                    fee += f"：{m['fee_note']}"
                st.markdown(
                    f"🙋 發起人：**{m['host']}**  \n"
                    f"📅 **{m['event_date']} {m['event_time']}**（當地時間）  \n"
                    f"📍 {m['country']}・{m['city']}・{m['place']}  \n"
                    f"💰 {fee}  \n"
                    f"👥 {len(joined)} / {m['capacity']} 人"
                )
                if m["note"]:
                    st.caption(m["note"])
                if joined:
                    st.caption("已報名：" + "、".join(joined))

                if left <= 0:
                    st.button("已額滿", key=f"full-{m['id']}", disabled=True)
                else:
                    with st.form(f"join-{m['id']}", clear_on_submit=True):
                        nick = st.text_input("你的暱稱", key=f"nick-{m['id']}")
                        go = st.form_submit_button(f"我要參加（還剩 {left} 位）", type="primary")
                    if go:
                        if not nick.strip():
                            st.warning("請填暱稱")
                        elif nick.strip() in joined:
                            st.warning("這個暱稱已經報名過了")
                        else:
                            try:
                                join_meetup(m["id"], nick.strip())
                            except Exception:
                                st.error("報名沒有成功，請稍後再試一次 🙏")
                            else:
                                st.session_state["meetup_flash"] = (
                                    f"報名成功！記得用發起人留的聯絡方式打聲招呼：{m['contact']}"
                                )
                                st.rerun()
                if m["contact"]:
                    st.caption(f"📮 聯絡發起人：{m['contact']}")

# ---- 我要揪團 ----
with tab_new:
    st.caption("🔒 聚會資訊會公開給所有人看，請用暱稱，聯絡方式建議用 IG 或 LINE ID，不要留電話或住址")
    n = st.session_state.get("meetup_n", 0)  # 發起成功後換一組 key，表單就會清空
    with st.container(border=True):
        title = st.text_input("聚會名稱", placeholder="例如：週五一起包水餃！", key=f"title-{n}")
        host = st.text_input("發起人暱稱", key=f"host-{n}")
        country = st.selectbox(
            "在哪個國家？",
            COUNTRIES,
            index=None,
            placeholder="選擇或輸入國家（英文、中文都可以搜尋）",
            key=f"country-{n}",
        )
        c1, c2 = st.columns(2)
        city = c1.text_input("城市", placeholder="例如：Tokyo 東京", key=f"city-{n}")
        place = c2.text_input("大概地點", placeholder="例如：早稻田宿舍交誼廳", key=f"place-{n}")
        dish = st.selectbox(
            "要煮什麼？（選填）",
            ready_recipes()["name"].tolist(),
            index=None,
            accept_new_options=True,
            placeholder="選一道，或直接輸入料理名稱",
            key=f"dish-{n}",
        )
        c3, c4, c5 = st.columns(3)
        day = c3.date_input("日期", min_value=date.today(), key=f"day-{n}")
        at = c4.time_input("時間（當地）", value=time(18, 30), step=900, key=f"time-{n}")
        capacity = c5.number_input("人數上限", min_value=2, max_value=30, value=6, key=f"cap-{n}")
        fee_type = st.radio("費用", FEE_TYPES, horizontal=True, key=f"fee-{n}")
        fee_note = ""
        if fee_type != "免費":
            fee_note = st.text_input("費用說明（選填）", placeholder=FEE_HINTS[fee_type], key=f"feenote-{n}")
        contact = st.text_input("發起人聯絡方式", placeholder="例如：IG @celine_cooks 或 LINE ID", key=f"contact-{n}")
        note = st.text_area("備註（選填）", placeholder="例如：會準備電鍋，歡迎自帶飲料", key=f"note-{n}")
        sent = st.button("發起聚會", type="primary", key=f"send-{n}")

    if sent:
        if not (title and host and country and city and place and contact):
            st.warning("聚會名稱、發起人暱稱、國家、城市、地點、聯絡方式都要填喔")
        else:
            try:
                save_meetup(
                    {
                        "host": host.strip(),
                        "country": country,
                        "city": city.strip(),
                        "title": title.strip(),
                        "dish": dish or "",
                        "place": place.strip(),
                        "event_date": day.isoformat(),
                        "event_time": at.strftime("%H:%M"),
                        "capacity": int(capacity),
                        "fee_type": fee_type,
                        "fee_note": fee_note.strip(),
                        "contact": contact.strip(),
                        "note": note.strip(),
                    }
                )
            except Exception:
                st.error("發起沒有成功，請稍後再試一次 🙏")
            else:
                st.session_state["meetup_n"] = st.session_state.get("meetup_n", 0) + 1  # 換一張空白表單
                st.session_state["my_country"] = country
                st.session_state["meetup_flash"] = "聚會發起成功！到「聚會列表」看看吧"
                st.rerun()
