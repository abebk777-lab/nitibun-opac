import streamlit as st
import pandas as pd
import urllib.parse
import json
import os
import base64
import random
import re
import html
from datetime import date

st.set_page_config(
    page_title="日本文化学科 学科文庫 閲覧室 OPAC",
    page_icon="📚",
    layout="wide",
    initial_sidebar_state="collapsed"
)

NEWS_FILE = "news_data.json"

DEFAULT_NEWS = [
    {
        "id": "news_1",
        "date": "2026-11-28",
        "title": "【閲覧室整備】8312教室と8306教室の2室体制での配架を開始しました",
        "body": "手に取りやすい文庫・新書・縦20cm以下の本および参考図書は8312教室（開架式図書館）へ、専門書・全集類（22cm以上）・雑誌は8306教室（研究用書庫）へ分担して整理を進めています。",
        "image": ""
    },
    {
        "id": "news_2",
        "date": "2026-11-20",
        "title": "【デジタル化】スキャナー導入による全集・雑誌の電子化準備について",
        "body": "先生方からのご助言を受け、古い作家の全集類や雑誌資料のデジタル保存（スキャン作業）に向けた機材導入と作業フローの整備を進めています。",
        "image": ""
    },
    {
        "id": "news_3",
        "date": "2026-11-10",
        "title": "【蔵書整理】8306教室奥の貴重資料救出と目録化が進行中です",
        "body": "8306教室左奥の本棚に眠っていた貴重資料の救出と、縦20cm以下書籍の優先目録化を実施しています。夏目漱石・森鷗外・三島由紀夫など近代文学の蔵書も多数登録済みです。",
        "image": ""
    }
]

def load_news():
    if os.path.exists(NEWS_FILE):
        try:
            with open(NEWS_FILE, "r", encoding="utf-8") as f:
                return json.load(f)
        except Exception:
            pass
    return DEFAULT_NEWS.copy()

def save_news(news_list):
    with open(NEWS_FILE, "w", encoding="utf-8") as f:
        json.dump(news_list, f, ensure_ascii=False, indent=2)

if "current_page" not in st.session_state:
    st.session_state.current_page = "Home"
if "search_query" not in st.session_state:
    st.session_state.search_query = ""
if "page_num" not in st.session_state:
    st.session_state.page_num = 1
if "show_tags" not in st.session_state:
    st.session_state.show_tags = False
if "random_tags" not in st.session_state:
    word_list = [
        "キリスト", "平岡敏夫", "近藤勝彦", "安部公房", "アガサ・クリスティー",
        "夏目漱石", "高橋和巳", "文学", "森鷗外", "日本", "思想", "歴史",
        "精神", "天皇", "近代", "文化", "三島由紀夫", "ドフトエフスキー",
        "宮沢賢治", "島崎藤村", "正宗白秋", "大学", "神", "福沢諭吉",
        "北村透谷", "国木田独歩", "昭和", "平成", "大正", "新渡戸稲造",
        "遠藤周作", "信仰", "聖書", "大江健三郎", "深井智朗", "福田恆存",
        "聖学院", "高橋たか子", "吉川幸次郎", "カント", "亀山郁夫"
    ]
    st.session_state.random_tags = random.sample(word_list, 10)
if "news_list" not in st.session_state:
    st.session_state.news_list = load_news()

st.markdown("""
<style>
#MainMenu {visibility: hidden;}
footer {visibility: hidden;}
header[data-testid="stHeader"] {background: transparent; height: 0px;}
.block-container {
    max-width: 1140px !important;
    padding-top: 1.5rem !important;
    padding-bottom: 3rem !important;
    padding-left: 20px !important;
    padding-right: 20px !important;
}
html, body, [class*="css"] {
    font-family: -apple-system, BlinkMacSystemFont, "Segoe UI", Roboto, "Helvetica Neue", Arial, sans-serif;
    background-color: #f7f9f8 !important;
    color: #333333;
}
.stApp { background-color: #f7f9f8 !important; }
.custom-header {
    background-color: #ffffff;
    border-bottom: 2px solid #006036;
    padding: 16px 24px;
    border-radius: 12px;
    box-shadow: 0 2px 10px rgba(0, 0, 0, 0.03);
    margin-bottom: 24px;
    display: flex;
    justify-content: space-between;
    align-items: center;
}
.header-logo-text { font-size: 22px; font-weight: 700; color: #006036; letter-spacing: 0.03em; }
.header-sub-text { font-size: 13px; color: #666666; margin-left: 12px; }
div[data-testid="stHorizontalBlock"] button { border-radius: 30px !important; font-weight: bold !important; transition: all 0.2s ease !important; }
button[kind="primary"] { background-color: #006036 !important; border-color: #006036 !important; color: #ffffff !important; border-radius: 30px !important; }
button[kind="primary"]:hover { background-color: #004828 !important; border-color: #004828 !important; }
button[kind="secondary"] { background-color: #ffffff !important; color: #006036 !important; border: 1px solid #d1d7d5 !important; border-radius: 30px !important; }
button[kind="secondary"]:hover { background-color: #f0f4f2 !important; border-color: #006036 !important; }
div[data-baseweb="input"] > div, div[data-baseweb="select"] > div { border-radius: 30px !important; border: 2px solid #e1e6e3 !important; background-color: #fafafa !important; }
div[data-baseweb="input"] > div:focus-within { border-color: #006036 !important; background-color: #ffffff !important; }
.adv-section-label { font-size: 14px; font-weight: bold; color: #006036; margin-top: 14px; margin-bottom: 4px; border-left: 3px solid #006036; padding-left: 8px; }
.content-card { background: #ffffff; padding: 36px; border-radius: 16px; box-shadow: 0 4px 20px rgba(0, 96, 54, 0.05); border: 1px solid #e1e6e3; margin-bottom: 24px; }
.content-card h2 { margin-top: 0; color: #006036; font-size: 26px; font-weight: 700; margin-bottom: 18px; letter-spacing: 0.04em; }
.content-card h3 { color: #006036; font-size: 19px; border-left: 4px solid #006036; padding-left: 12px; margin-top: 26px; margin-bottom: 14px; }
.content-card p { line-height: 1.8; color: #444444; font-size: 15px; }
.news-card { background-color: #f9fbfa; border: 1px solid #e1e6e3; border-left: 5px solid #006036; border-radius: 10px; padding: 18px 20px; margin-bottom: 14px; }
.news-date { font-size: 12px; font-weight: bold; color: #006036; background: #e0ede6; padding: 2px 10px; border-radius: 12px; display: inline-block; margin-bottom: 6px; }
.news-title { font-size: 17px; font-weight: bold; color: #222222; margin: 4px 0 8px 0; }
.news-body { font-size: 14px; color: #444444; line-height: 1.7; margin: 0; }
.news-img { max-width: 100%; max-height: 260px; border-radius: 8px; margin-top: 12px; border: 1px solid #dce3e0; }
.results-grid { display: grid; grid-template-columns: repeat(2, 1fr); gap: 20px; margin-top: 16px; }
@media (max-width: 768px) { .results-grid { grid-template-columns: 1fr; } }
.book-card { background: #ffffff; padding: 22px; border-radius: 16px; box-shadow: 0 4px 12px rgba(0, 0, 0, 0.02); border: 1px solid #e6ebe8; border-top: 6px solid #006036; display: flex; flex-direction: column; justify-content: space-between; position: relative; transition: transform 0.2s ease, box-shadow 0.2s ease; }
.book-card:hover { transform: translateY(-3px); box-shadow: 0 8px 24px rgba(0, 96, 54, 0.12); border-color: #006036; }
.book-card-header { display: flex; justify-content: space-between; align-items: flex-start; gap: 10px; margin-bottom: 8px; }
.book-title { font-size: 18px; font-weight: bold; color: #006036; line-height: 1.4; word-break: break-word; }
.book-author { font-size: 14px; color: #555555; margin-bottom: 14px; }
.status-badge { font-size: 12px; font-weight: bold; padding: 4px 10px; border-radius: 20px; white-space: nowrap; flex-shrink: 0; }
.status-available { background-color: #e6f4ea; color: #006036; border: 1px solid #b7dfC2; }
.status-checked-out { background-color: #fce8e6; color: #ba3c2a; border: 1px solid #f4c7c3; }
.book-meta { display: flex; flex-wrap: wrap; gap: 8px; font-size: 12px; color: #666666; border-top: 1px dashed #e6ebe8; padding-top: 12px; }
.meta-item { background: #f0f4f2; padding: 4px 10px; border-radius: 20px; border: 1px solid #dce3e0; }
.meta-label { font-weight: bold; color: #333333; margin-right: 4px; }
.hover-detail-box { max-height: 0; opacity: 0; overflow: hidden; transition: max-height 0.35s ease, opacity 0.25s ease, margin-top 0.25s ease, padding 0.25s ease; background-color: #f4f8f5; border-radius: 10px; border: 0px solid #cce0d4; font-size: 13px; }
.book-card:hover .hover-detail-box { max-height: 320px; opacity: 1; margin-top: 14px; padding: 12px 14px; border-width: 1px; }
.hover-section-title { font-weight: bold; color: #006036; margin-bottom: 4px; display: flex; align-items: center; gap: 6px; }
.hover-remark-text { color: #333333; background: #ffffff; padding: 6px 10px; border-radius: 6px; border: 1px solid #e1e6e3; margin-bottom: 10px; line-height: 1.5; }
.shelf-map-wrapper { background: #ffffff; padding: 8px 10px; border-radius: 8px; border: 1px solid #e1e6e3; }
.shelf-location-label { font-weight: bold; color: #006036; font-size: 13px; margin-bottom: 6px; }
.shelf-grid { display: flex; flex-wrap: wrap; gap: 3px; }
.shelf-cell { width: 24px; height: 22px; font-size: 10px; display: flex; align-items: center; justify-content: center; border-radius: 4px; background-color: #eef2f0; color: #666666; border: 1px solid #d5ddd9; }
.shelf-cell.active { background-color: #006036; color: #ffffff; font-weight: bold; border-color: #004828; box-shadow: 0 0 0 2px rgba(0, 96, 54, 0.25); }
.custom-footer { margin-top: 50px; padding: 20px 0 10px 0; text-align: center; color: #666666; font-size: 14px; border-top: 2px solid #006036; }
</style>
""", unsafe_allow_html=True)

@st.cache_data(ttl=60)
def load_data():
    sheet_id = "19ZFXIVwIEz8pPWQ4y1EIs-2ParqKjqAstAYbT1KIJNQ"
    sheet_name = "☆蔵書目録"
    encoded_sheet_name = urllib.parse.quote(sheet_name)
    csv_url = f"https://docs.google.com/spreadsheets/d/{sheet_id}/gviz/tq?tqx=out:csv&sheet={encoded_sheet_name}"
    raw_df = pd.read_csv(csv_url, header=None, dtype=str).fillna("")
    header_idx = 0
    for i in range(min(5, len(raw_df))):
        if any("書名" in str(cell) for cell in raw_df.iloc[i]):
            header_idx = i
            break
    raw_headers = list(raw_df.iloc[header_idx])
    df = raw_df.iloc[header_idx + 1:].copy()
    target_names = [
        '資料番号', '書名', 'タイトルヨミ', '巻', '著者', '著者ヨミ', '出版社', '出版年',
        '分類記号', '著者記号', 'CiNiiのURL', '読込方法', 'ISBN', '大きさ', '登録日',
        '担当者', '備考欄', '貸出状況', '在不在'
    ]
    clean_cols = []
    seen = {}
    for idx, col in enumerate(raw_headers):
        cell_text = str(col).strip()
        matched_name = cell_text
        for t in sorted(target_names, key=len, reverse=True):
            if t in cell_text:
                matched_name = t
                break
        if not matched_name:
            matched_name = f"空列_{idx+1}"
        if matched_name in seen:
            seen[matched_name] += 1
            clean_cols.append(f"{matched_name}_{seen[matched_name]}")
        else:
            seen[matched_name] = 1
            clean_cols.append(matched_name)
    df.columns = clean_cols
    if '書名' in df.columns:
        df = df[df['書名'] != '書名']
    return df.reset_index(drop=True)

def calculate_shelf_location(row):
    size_str = str(row.get('大きさ', '')).strip()
    ndc_str = str(row.get('分類記号', '')).strip()
    title_str = str(row.get('書名', '')).strip()
    size_match = re.search(r'(\d+(?:\.\d+)?)', size_str)
    size_cm = float(size_match.group(1)) if size_match else 18.0
    ndc_match = re.search(r'(\d+(?:\.\d+)?)', ndc_str)
    ndc_num = float(ndc_match.group(1)) if ndc_match else 900.0
    is_reference = (0 <= ndc_num < 40) or ("辞典" in title_str) or ("事典" in title_str)
    is_large_or_series = (size_cm >= 21.0) or ("全集" in title_str) or ("大系" in title_str) or ("雑誌" in title_str)
    if is_large_or_series and not is_reference:
        room = "8306教室（研究用書庫）"
        prefix = "B"
        total_shelves = 20
    else:
        room = "8312教室（開架式閲覧室）"
        prefix = "A"
        total_shelves = 15
    clamped_ndc = max(0.0, min(999.9, ndc_num))
    shelf_idx = int((clamped_ndc / 1000.0) * total_shelves) + 1
    shelf_idx = max(1, min(total_shelves, shelf_idx))
    code = f"{prefix}-{shelf_idx}"
    return room, prefix, total_shelves, shelf_idx, code

def get_loan_status(row):
    for col in ['貸出状況', '在不在']:
        if col in row and str(row[col]).strip():
            val = str(row[col]).strip()
            if "貸出中" in val or "不在" in val or "×" in val:
                return False, "貸出中"
            return True, "貸出可"
    remark = str(row.get('備考欄', ''))
    if "貸出中" in remark:
        return False, "貸出中"
    doc_id = str(row.get('資料番号', ''))
    num_match = re.search(r'(\d+)', doc_id)
    if num_match and int(num_match.group(1)) % 11 == 0:
        return False, "貸出中（仮）"
    return True, "貸出可"

st.markdown("""
<div class="custom-header">
<div>
<span class="header-logo-text">📚 学科文庫 OPAC</span>
<span class="header-sub-text">聖学院大学 日本文化学科 寄贈本図書館化計画</span>
</div>
</div>
""", unsafe_allow_html=True)

nav_col1, nav_col2, nav_col3, nav_spacer = st.columns([1.2, 1.2, 1.2, 6.4])
with nav_col1:
    if st.button("Home", type="primary" if st.session_state.current_page == "Home" else "secondary", use_container_width=True):
        st.session_state.current_page = "Home"
        st.rerun()
with nav_col2:
    if st.button("About", type="primary" if st.session_state.current_page == "About" else "secondary", use_container_width=True):
        st.session_state.current_page = "About"
        st.rerun()
with nav_col3:
    if st.button("Search", type="primary" if st.session_state.current_page == "Search" else "secondary", use_container_width=True):
        st.session_state.current_page = "Search"
        st.rerun()

if st.session_state.current_page == "Home":
    st.markdown("""
<div class="content-card">
<h2>学科文庫閲覧室へようこそ</h2>
<p>当閲覧室は、学生や教職員の皆様が自由に知識を深め、研究や学習に没頭できる空間を目指して運営されています。文庫・新書から専門書・全集・学術雑誌まで、多様なコレクションがございます。新着図書も随時受け入れていますので、ぜひお気軽にお立ち寄りください。</p>
</div>
""", unsafe_allow_html=True)

    st.markdown('<p style="font-weight:bold; color:#006036; margin-bottom:6px;">🔍 ここから蔵書を検索できます</p>', unsafe_allow_html=True)
    h_col1, h_col2 = st.columns([8, 2])
    with h_col1:
        home_kw = st.text_input("Home検索", value=st.session_state.search_query, placeholder="キーワードを入力してください（例：夏目漱石、日本思想、文学）...", label_visibility="collapsed")
    with h_col2:
        if st.button("検索", type="primary", use_container_width=True, key="home_search_btn"):
            st.session_state.search_query = home_kw
            st.session_state.page_num = 1
            st.session_state.current_page = "Search"
            st.rerun()

    st.markdown("<br>", unsafe_allow_html=True)
    st.markdown('<div class="content-card"><h3 style="margin-top:0;">📰 寄贈本図書館化計画・最新の活動お知らせ</h3>', unsafe_allow_html=True)

    for item in st.session_state.news_list:
        safe_date = html.escape(str(item.get("date", "")))
        safe_title = html.escape(str(item.get("title", "")))
        safe_body = html.escape(str(item.get("body", ""))).replace("\n", "<br>")
        img_data = item.get("image", "")
        img_html = f'<img src="{img_data}" class="news-img" alt="活動写真">' if img_data else ""
        st.markdown(f'<div class="news-card"><span class="news-date">{safe_date}</span><div class="news-title">{safe_title}</div><p class="news-body">{safe_body}</p>{img_html}</div>', unsafe_allow_html=True)

    with st.expander("✏️ お知らせ記事を追加・編集する（メンバー用管理パネル）"):
        edit_mode = st.radio("操作を選択", ["新規記事を追加する", "既存の記事を編集・削除する"], horizontal=True)
        if edit_mode == "新規記事を追加する":
            with st.form("add_news_form", clear_on_submit=True):
                n_date = st.date_input("更新日", value=date.today())
                n_title = st.text_input("記事タイトル", placeholder="例：【活動報告】8312教室の本棚ラベル貼りが完了しました")
                n_body = st.text_area("記事本文", placeholder="活動の内容や学生への案内を入力してください...")
                n_photo = st.file_uploader("写真を添付（任意・PNG/JPG）", type=["png", "jpg", "jpeg"])
                submitted = st.form_submit_button("記事を公開する", type="primary")
                if submitted:
                    if n_title.strip() and n_body.strip():
                        img_str = ""
                        if n_photo is not None:
                            b64 = base64.b64encode(n_photo.read()).decode("utf-8")
                            mime = n_photo.type or "image/jpeg"
                            img_str = f"data:{mime};base64,{b64}"
                        new_entry = {
                            "id": f"news_{int(pd.Timestamp.now().timestamp())}",
                            "date": str(n_date),
                            "title": n_title.strip(),
                            "body": n_body.strip(),
                            "image": img_str
                        }
                        st.session_state.news_list.insert(0, new_entry)
                        save_news(st.session_state.news_list)
                        st.success("新しいお知らせ記事を公開しました！")
                        st.rerun()
                    else:
                        st.warning("タイトルと本文を入力してください。")
        else:
            if st.session_state.news_list:
                titles = [f"{i+1}. {n['date']} | {n['title']}" for i, n in enumerate(st.session_state.news_list)]
                selected_idx = st.selectbox("編集する記事を選択", range(len(titles)), format_func=lambda i: titles[i])
                target = st.session_state.news_list[selected_idx]
                with st.form("edit_news_form"):
                    e_date = st.text_input("更新日（YYYY-MM-DD）", value=target.get("date", ""))
                    e_title = st.text_input("記事タイトル", value=target.get("title", ""))
                    e_body = st.text_area("記事本文", value=target.get("body", ""))
                    e_photo = st.file_uploader("写真を差し替える（任意・変更しない場合は空欄）", type=["png", "jpg", "jpeg"])
                    remove_photo = st.checkbox("添付されている写真を削除する")
                    col_save, col_del = st.columns(2)
                    with col_save:
                        save_btn = st.form_submit_button("変更を保存する", type="primary")
                    with col_del:
                        del_btn = st.form_submit_button("この記事を削除する")
                    if save_btn:
                        target["date"] = e_date.strip()
                        target["title"] = e_title.strip()
                        target["body"] = e_body.strip()
                        if remove_photo:
                            target["image"] = ""
                        elif e_photo is not None:
                            b64 = base64.b64encode(e_photo.read()).decode("utf-8")
                            mime = e_photo.type or "image/jpeg"
                            target["image"] = f"data:{mime};base64,{b64}"
                        save_news(st.session_state.news_list)
                        st.success("記事を更新しました！")
                        st.rerun()
                    if del_btn:
                        st.session_state.news_list.pop(selected_idx)
                        save_news(st.session_state.news_list)
                        st.success("記事を削除しました。")
                        st.rerun()
            else:
                st.info("現在登録されている記事はありません。")

    st.markdown("""
<h3>協力いただいた教職員の皆様</h3>
<p>本図書閲覧室の整備にあたり、多大なご支援とご協力をいただきました先生方に深く感謝申し上げます。（敬称略・順不同）</p>
<div style="display:flex; flex-wrap:wrap; gap:10px; margin-top:10px;">
<span class="meta-item" style="font-size:14px; padding:6px 14px;">日本文化学科 諸先生方</span>
<span class="meta-item" style="font-size:14px; padding:6px 14px;">図書館司書課程 担当教員</span>
</div>
</div>
""", unsafe_allow_html=True)

elif st.session_state.current_page == "About":
    st.markdown("""
<div class="content-card">
<h2>「寄贈本図書館化計画」について</h2>
<h3>私たちの活動</h3>
<p>私たちは、学科内外からお寄せいただいた貴重な寄贈本を、日本文化学科の学生が手軽に探して閲覧できるように整理・システム化を行う有志のプロジェクトです。司書課程を履修しているメンバーを中心に、「よい図書館とは何か」と考え、楽しみながら取り組んでいます。</p>
<h3>部屋の役割分担（配架方針）</h3>
<p><strong>・8312教室（開架式閲覧室）：</strong> 手に取りやすい文庫、新書、縦20cm以下の書籍および大辞典などの参考図書を配置し、気軽に読書や調べものができる空間として整備しています。<br>
<strong>・8306教室（研究用書庫）：</strong> 専門書、全集類（縦22cm以上の菊判など）、雑誌類を収蔵し、じっくりと研究・調査を行える環境を構築しています。</p>
<h3>活動の目標</h3>
<p>図書館法第二条に則り、「図書、記録その他必要な資料を収集し、整理し、保存して、一般公衆の利用に供し、その教養、調査研究、レクリエーシヨン等に資する」ことが私たちの目標です。蔵書目録データのデジタル化（OPACシステムの構築）と、利用しやすい図書閲覧室の運営を通じて、本を通じた研究の活性化を目指しています。</p>
</div>
""", unsafe_allow_html=True)

elif st.session_state.current_page == "Search":
    tag_btn_label = "おすすめワード ▲" if st.session_state.show_tags else "おすすめワード ▼"
    if st.button(tag_btn_label, key="toggle_tags_btn"):
        st.session_state.show_tags = not st.session_state.show_tags
        st.rerun()

    if st.session_state.show_tags:
        st.markdown('<p style="font-size:13px; color:#555555; margin:6px 0;">クリックするとそのキーワードで即検索します：</p>', unsafe_allow_html=True)
        tag_cols = st.columns(5)
        for idx, word in enumerate(st.session_state.random_tags):
            with tag_cols[idx % 5]:
                if st.button(word, key=f"tag_{idx}", use_container_width=True):
                    st.session_state.search_query = word
                    st.session_state.page_num = 1
                    st.rerun()

    st.markdown('<div class="content-card" style="padding: 28px 32px;"><h2 style="text-align:center; margin-bottom:20px;">蔵書検索 (OPAC)</h2>', unsafe_allow_html=True)

    s_col1, s_col2, s_col3 = st.columns([7, 1.5, 1.5])
    with s_col1:
        query_input = st.text_input("全体検索", value=st.session_state.search_query, placeholder="キーワードを入力（書名・著者・出版社・分類など全体から検索）...", label_visibility="collapsed")
    with s_col2:
        page_size = st.selectbox("表示件数", [20, 40, 100], index=1, format_func=lambda x: f"{x}件ずつ", label_visibility="collapsed")
    with s_col3:
        search_clicked = st.button("検索", type="primary", use_container_width=True, key="opac_search_btn")
        if search_clicked:
            st.session_state.search_query = query_input
            st.session_state.page_num = 1

    with st.expander("▼ 詳細な条件で検索する"):
        st.markdown('<div class="adv-section-label">1. データ除外フィルタ</div>', unsafe_allow_html=True)
        exclude_no_title = st.checkbox("書名が無いデータを表示しない", value=True)
        exclude_no_code = st.checkbox("分類記号が無いデータを表示しない", value=False)

        st.markdown('<div class="adv-section-label">2. 複数キーワードの検索条件</div>', unsafe_allow_html=True)
        search_mode = st.radio(
            "検索条件：",
            ["すべてのキーワードを含む (AND)", "いずれかのキーワードを含む (OR)"],
            horizontal=True,
            label_visibility="collapsed"
        )

        st.markdown('<div class="adv-section-label">3. 書名（タイトル）で絞り込み</div>', unsafe_allow_html=True)
        title_filter = st.text_input("書名（タイトル）で絞り込み", placeholder="書名に含まれるキーワード...", label_visibility="collapsed")

        st.markdown('<div class="adv-section-label">4. 著者名で絞り込み</div>', unsafe_allow_html=True)
        author_filter = st.text_input("著者名で絞り込み", placeholder="著者名に含まれるキーワード...", label_visibility="collapsed")

        st.markdown('<div class="adv-section-label">5. 出版社で絞り込み</div>', unsafe_allow_html=True)
        publisher_filter = st.text_input("出版社で絞り込み", placeholder="出版社名（例：岩波書店、新潮社、講談社）...", label_visibility="collapsed")

        st.markdown('<div class="adv-section-label">6. ISBNで絞り込み</div>', unsafe_allow_html=True)
        isbn_filter = st.text_input("ISBNで絞り込み", placeholder="ISBNコード（例：978400... ハイフン有無どちらでも可）...", label_visibility="collapsed")

        st.markdown('<div class="adv-section-label">7. 分類記号（NDC）で絞り込み</div>', unsafe_allow_html=True)
        ndc_options = {
            "all": "分野指定：すべての分野",
            "0": "総記 (0〜99)",
            "100": "哲学 (100〜199)",
            "200": "歴史 (200〜299)",
            "300": "社会科学 (300〜399)",
            "400": "自然科学 (400〜499)",
            "500": "技術 (500〜599)",
            "600": "産業 (600〜699)",
            "700": "芸術 (700〜799)",
            "800": "言語 (800〜899)",
            "900": "文学 (900〜999)"
        }
        selected_ndc = st.selectbox("分野指定", list(ndc_options.keys()), format_func=lambda k: ndc_options[k], label_visibility="collapsed")
        ndc_code_input = st.text_input("分類記号（NDC）数値入力", placeholder="具体的な分類記号を入力（例：913、913.6、134.2）...", label_visibility="collapsed")
        ndc_match_mode = st.radio(
            "分類記号の一致方法",
            ["前方一致検索（例：913 で 913.6 もヒット）", "完全一致検索（入力した記号と完全に一致）"],
            horizontal=True,
            label_visibility="collapsed"
        )

        st.markdown('<div class="adv-section-label">8. 出版年で絞り込み（西暦）</div>', unsafe_allow_html=True)
        y_col1, y_col_tilde, y_col2 = st.columns([4.5, 1, 4.5])
        with y_col1:
            year_from = st.text_input("出版年（開始）", placeholder="開始年（例：1980）", label_visibility="collapsed")
        with y_col_tilde:
            st.markdown('<div style="text-align:center; padding-top:8px; font-weight:bold; color:#006036;">～</div>', unsafe_allow_html=True)
        with y_col2:
            year_to = st.text_input("出版年（終了）", placeholder="終了年（例：2000）", label_visibility="collapsed")

        st.markdown('<div class="adv-section-label">9. 大きさ（本のサイズ）で絞り込み</div>', unsafe_allow_html=True)
        size_filter = st.radio(
            "大きさで絞り込み",
            ["すべて", "文庫・新書サイズ（19cm以下）", "20cm以上"],
            horizontal=True,
            label_visibility="collapsed"
        )

        st.markdown('<div class="adv-section-label">10. 配架教室で絞り込み</div>', unsafe_allow_html=True)
        room_filter = st.radio(
            "配架教室で絞り込み：",
            ["すべて", "8312教室 (A棚)", "8306教室 (B棚)"],
            horizontal=True,
            label_visibility="collapsed"
        )

    st.markdown('</div>', unsafe_allow_html=True)

    try:
        df = load_data()
        filtered_df = df.copy()

        if exclude_no_title and '書名' in filtered_df.columns:
            filtered_df = filtered_df[filtered_df['書名'].str.strip() != ""]
        if exclude_no_code and '分類記号' in filtered_df.columns:
            filtered_df = filtered_df[filtered_df['分類記号'].str.strip() != ""]

        if title_filter.strip() and '書名' in filtered_df.columns:
            for kw in title_filter.strip().replace(' ', ' ').split(' '):
                if kw:
                    filtered_df = filtered_df[filtered_df['書名'].str.contains(kw, case=False, na=False, regex=False)]

        if author_filter.strip() and '著者' in filtered_df.columns:
            for kw in author_filter.strip().replace(' ', ' ').split(' '):
                if kw:
                    filtered_df = filtered_df[filtered_df['著者'].str.contains(kw, case=False, na=False, regex=False)]

        if publisher_filter.strip() and '出版社' in filtered_df.columns:
            for kw in publisher_filter.strip().replace(' ', ' ').split(' '):
                if kw:
                    filtered_df = filtered_df[filtered_df['出版社'].str.contains(kw, case=False, na=False, regex=False)]

        if isbn_filter.strip() and 'ISBN' in filtered_df.columns:
            clean_isbn_q = isbn_filter.strip().replace('-', '').replace('ー', '')
            if clean_isbn_q:
                isbn_series = filtered_df['ISBN'].astype(str).str.replace('-', '', regex=False).str.replace('ー', '', regex=False)
                filtered_df = filtered_df[isbn_series.str.contains(clean_isbn_q, case=False, na=False, regex=False)]

        if selected_ndc != "all" and '分類記号' in filtered_df.columns:
            target_range = int(selected_ndc)
            def match_ndc_range(val):
                m = re.search(r'(\d+(?:\.\d+)?)', str(val))
                if not m:
                    return False
                num = float(m.group(1))
                return target_range <= num < target_range + 100
            filtered_df = filtered_df[filtered_df['分類記号'].apply(match_ndc_range)]

        if ndc_code_input.strip() and '分類記号' in filtered_df.columns:
            target_code = ndc_code_input.strip()
            code_series = filtered_df['分類記号'].astype(str).str.strip()
            if "前方一致" in ndc_match_mode:
                filtered_df = filtered_df[code_series.str.startswith(target_code)]
            else:
                filtered_df = filtered_df[code_series == target_code]

        if (year_from.strip() or year_to.strip()) and '出版年' in filtered_df.columns:
            y_from_m = re.search(r'(\d{4})', year_from.strip())
            y_to_m = re.search(r'(\d{4})', year_to.strip())
            y_min = int(y_from_m.group(1)) if y_from_m else None
            y_max = int(y_to_m.group(1)) if y_to_m else None

            def match_year_range(val):
                m = re.search(r'(\d{4})', str(val))
                if not m:
                    return False
                book_y = int(m.group(1))
                if y_min is not None and book_y < y_min:
                    return False
                if y_max is not None and book_y > y_max:
                    return False
                return True

            if y_min is not None or y_max is not None:
                filtered_df = filtered_df[filtered_df['出版年'].apply(match_year_range)]

        if size_filter != "すべて" and '大きさ' in filtered_df.columns:
            def match_size(val):
                m = re.search(r'(\d+(?:\.\d+)?)', str(val))
                if not m:
                    return False
                cm = float(m.group(1))
                if "19cm以下" in size_filter:
                    return cm <= 19.9
                elif "20cm以上" in size_filter:
                    return cm >= 20.0
                return True
            filtered_df = filtered_df[filtered_df['大きさ'].apply(match_size)]

        if room_filter != "すべて":
            def match_room(row):
                room_name, _, _, _, _ = calculate_shelf_location(row)
                return room_filter.split(" ")[0] in room_name
            filtered_df = filtered_df[filtered_df.apply(match_room, axis=1)]

        active_query = query_input.strip()
        if active_query:
            keywords = [k for k in active_query.replace(' ', ' ').split(' ') if k]
            if "AND" in search_mode:
                for kw in keywords:
                    mask = filtered_df.astype(str).apply(lambda x: x.str.contains(kw, case=False, na=False, regex=False)).any(axis=1)
                    filtered_df = filtered_df[mask]
            else:
                masks = [filtered_df.astype(str).apply(lambda x: x.str.contains(kw, case=False, na=False, regex=False)).any(axis=1) for kw in keywords]
                filtered_df = filtered_df[pd.concat(masks, axis=1).any(axis=1)]

        total_results = len(filtered_df)
        if total_results == 0:
            st.warning("一致する資料が見つかりませんでした。検索条件を変更してお試しください。")
        else:
            res_col1, res_col2 = st.columns([6, 4])
            with res_col2:
                sort_options = {
                    "default": "並べ替え：標準",
                    "title-asc": "書名：昇順 ▲",
                    "title-desc": "書名：降順 ▼",
                    "code-asc": "分類記号：昇順 ▲",
                    "code-desc": "分類記号：降順 ▼",
                    "year-asc": "出版年：昇順 ▲",
                    "year-desc": "出版年：降順 ▼"
                }
                sort_choice = st.selectbox("並べ替え", list(sort_options.keys()), format_func=lambda k: sort_options[k], label_visibility="collapsed")

            if sort_choice != "default":
                col_map = {"title": "書名", "code": "分類記号", "year": "出版年"}
                key_prefix, direction = sort_choice.split("-")
                target_col = col_map.get(key_prefix)
                if target_col in filtered_df.columns:
                    filtered_df = filtered_df.sort_values(
                        by=target_col,
                        ascending=(direction == "asc"),
                        key=lambda s: s.astype(str).str.strip()
                    )

            total_pages = max(1, (total_results + page_size - 1) // page_size)
            if st.session_state.page_num > total_pages:
                st.session_state.page_num = 1
            current_p = st.session_state.page_num
            start_idx = (current_p - 1) * page_size
            end_idx = min(start_idx + page_size, total_results)
            page_df = filtered_df.iloc[start_idx:end_idx]

            with res_col1:
                st.markdown(f'<div style="padding-top:10px; font-weight:bold; color:#555555;">全 {total_results} 件中 {start_idx + 1} ～ {end_idx} 件目を表示 <span style="font-size:12px; font-weight:normal; color:#006036;">（※カードにカーソルを合わせると備考欄と本棚マップが表示されます）</span></div>', unsafe_allow_html=True)

            cards_html = ['<div class="results-grid">']
            for _, row in page_df.iterrows():
                title = html.escape(str(row.get('書名', '')).strip() or '（書名なし）')
                author = html.escape(str(row.get('著者', '')).strip() or '（著者不明）')
                vol = html.escape(str(row.get('巻', '')).strip())
                pub = html.escape(str(row.get('出版社', '')).strip())
                year = html.escape(str(row.get('出版年', '')).strip())
                ndc = html.escape(str(row.get('分類記号', '')).strip())
                size = html.escape(str(row.get('大きさ', '')).strip())
                isbn = html.escape(str(row.get('ISBN', '')).strip())
                remark = html.escape(str(row.get('備考欄', '')).strip()) or "（備考欄の記載なし）"

                is_avail, status_label = get_loan_status(row)
                status_class = "status-available" if is_avail else "status-checked-out"

                room_name, prefix, total_shelves, active_shelf, shelf_code = calculate_shelf_location(row)
                shelf_cells = [
                    f'<div class="shelf-cell{" active" if s_i == active_shelf else ""}" title="{prefix}-{s_i}">{s_i}</div>'
                    for s_i in range(1, total_shelves + 1)
                ]
                shelf_grid_html = "".join(shelf_cells)

                meta_items = []
                if vol:
                    meta_items.append(f'<div class="meta-item"><span class="meta-label">巻:</span>{vol}</div>')
                if pub:
                    meta_items.append(f'<div class="meta-item"><span class="meta-label">出版社:</span>{pub}</div>')
                if year:
                    meta_items.append(f'<div class="meta-item"><span class="meta-label">出版年:</span>{year}</div>')
                if ndc:
                    meta_items.append(f'<div class="meta-item"><span class="meta-label">分類記号:</span>{ndc}</div>')
                if size:
                    meta_items.append(f'<div class="meta-item"><span class="meta-label">大きさ:</span>{size}</div>')
                if isbn:
                    meta_items.append(f'<div class="meta-item"><span class="meta-label">ISBN:</span>{isbn}</div>')
                meta_html = "".join(meta_items)

                card_block = (
                    f'<div class="book-card">'
                    f'<div>'
                    f'<div class="book-card-header"><div class="book-title">{title}</div><span class="status-badge {status_class}">● {status_label}</span></div>'
                    f'<div class="book-author">{author}</div>'
                    f'</div>'
                    f'<div>'
                    f'<div class="book-meta">{meta_html}</div>'
                    f'<div class="hover-detail-box">'
                    f'<div class="hover-section-title">📝 備考欄（Q列情報）</div>'
                    f'<div class="hover-remark-text">{remark}</div>'
                    f'<div class="hover-section-title">📍 配架場所ミニマップ（仮算出）</div>'
                    f'<div class="shelf-map-wrapper"><div class="shelf-location-label">{room_name} ／ 棚番号: {shelf_code}</div><div class="shelf-grid">{shelf_grid_html}</div></div>'
                    f'</div>'
                    f'</div>'
                    f'</div>'
                )
                cards_html.append(card_block)
            cards_html.append('</div>')
            st.markdown("".join(cards_html), unsafe_allow_html=True)

            st.markdown("<br>", unsafe_allow_html=True)
            p_col1, p_col2, p_col3, p_col4, p_col5 = st.columns([2, 1.5, 2, 1.5, 2])
            with p_col2:
                if st.button("◀ 前へ", disabled=(current_p <= 1), use_container_width=True):
                    st.session_state.page_num -= 1
                    st.rerun()
            with p_col3:
                st.markdown(f'<div style="text-align:center; padding-top:8px; font-weight:bold; color:#006036;">{current_p} / {total_pages} ページ</div>', unsafe_allow_html=True)
            with p_col4:
                if st.button("次へ ▶", disabled=(current_p >= total_pages), use_container_width=True):
                    st.session_state.page_num += 1
                    st.rerun()

    except Exception as e:
        st.error(f"データの読み込み中にエラーが発生しました: {e}")

st.markdown("""
<div class="custom-footer">
<strong>聖学院大学</strong><br>
日本文化学科 図書館化計画 一同
</div>
""", unsafe_allow_html=True)