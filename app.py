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

# ページの基本設定（ワイドレイアウト・タイトル・アイコン）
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

# ==========================================
# カスタムCSS（深緑 #006036 × 白ベース・ホバー詳細＆ミニマップ）
# ==========================================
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
.stApp {
    background-color: #f7f9f8 !important;
}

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
.header-logo-text {
    font-size: 22px;
    font-weight: 700;
    color: #006036;
    letter-spacing: 0.03em;
}
.header-sub-text {
    font-size: 13px;
    color: #666666;
    margin-left: 12px;
}

div[data-testid="stHorizontalBlock"] button {
    border-radius: 30px !important;
    font-weight: bold !important;
    transition: all 0.2s ease !important;
}
button[kind="primary"] {
    background-color: #006036 !important;
    border-color: #006036 !important;
    color: #ffffff !important;
    border-radius: 30px !important;
}
button[kind="primary"]:hover {
    background-color: #004828 !important;
    border-color: #004828 !important;
}
button[kind="secondary"] {
    background-color: #ffffff !important;
    color: #006036 !important;
    border: 1px solid #d1d7d5 !important;
    border-radius: 30px !important;
}
button[kind="secondary"]:hover {
    background-color: #f0f4f2 !important;
    border-color: #006036 !important;
}

div[data-baseweb="input"] > div, div[data-baseweb="select"] > div {
    border-radius: 30px !important;
    border: 2px solid #e1e6e3 !important;
    background-color: #fafafa !important;
}
div[data-baseweb="input"] > div:focus-within {
    border-color: #006036 !important;
    background-color: #ffffff !important;
}

.adv-section-label {
    font-size: 14px;
    font-weight: bold;
    color: #006036;
    margin-top: 14px;
    margin-bottom: 4px;
    border-left: 3px solid #006036;
    padding-left: 8px;
}

.content-card {
    background: #ffffff;
    padding: 36px;
    border-radius: 16px;
    box-shadow: 0 4px 20px rgba(0, 96, 54, 0.05);
    border: 1px solid #e1e6e3;
    margin-bottom: 24px;
}
.content-card h2 {
    margin-top: 0;
    color: #006036;
    font-size: 26px;
    font-weight: 700;
    margin-bottom: 18px;
    letter-spacing: 0.04em;
}
.content-card h3 {
    color: #006036;
    font-size: 19px;
    border-left: 4px solid #006036;
    padding-left: 12px;
    margin-top: 26px;
    margin-bottom: 14px;
}
.content-card p {
    line-height: 1.8;
    color: #444444;
    font-size: 15px;
}

.news-card {
    background-color: #f9fbfa;
    border: 1px solid #e1e6e3;
    border-left: 5px solid #006036;
    border-radius: 10px;
    padding: 18px 20px;
    margin-bottom: 14px;
}
.news-date {
    font-size: 12px;
    font-weight: bold;
    color: #006036;
    background: #e0ede6;
    padding: 2px 10px;
    border-radius: 12px;
    display: inline-block;
    margin-bottom: 6px;
}
.news-title {
    font-size: 17px;
    font-weight: bold;
    color: #222222;
    margin: 4px 0 8px 0;
}
.news-body {
    font-size: 14px;
    color: #444444;
    line-height: 1.7;
    margin: 0;
}
.news-img {
    max-width: 100%;
    max-height: 260px;
    border-radius: 8px;
    margin-top: 12px;
    border: 1px solid #dce3e0;
}

.results-grid {
    display: grid;
    grid-template-columns: repeat(2, 1fr);
    gap: 20px;
    margin-top: 16px;
}
@media (max-width: 768px) {
    .results-grid {
        grid-template-columns: 1fr;
    }
}
.book-card {
    background: #ffffff;
    padding: 22px;
    border-radius: 16px;
    box-shadow: 0 4px 12px rgba(0, 0, 0, 0