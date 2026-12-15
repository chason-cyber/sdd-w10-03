"""0C 負責：AI 解讀層（ai_parser.py）的測試。

這一層不呼叫真的 AI：直接把「AI 可能的回覆」交給 parse_reply()，檢查整理出來的欄位。
上面兩個是老師的範例；請在「第一輪」「第二輪」下面加上你的測試。
"""
import pytest

import ai_parser


# ---------------- 範例（老師提供）----------------
def test_parse_standard_reply():
    result = ai_parser.parse_reply("登記|雨傘|圖書館", "我在圖書館撿到一把傘")
    assert result["action"] == "登記"
    assert result["category"] == "雨傘"


@pytest.mark.parametrize("reply, user_text, field, expected", [
    ("", "隨便說說", "action", "未知"),          # AI 沒回覆
])
def test_parse_reply_fields(reply, user_text, field, expected):
    assert ai_parser.parse_reply(reply, user_text)[field] == expected


# ---------------- 第一輪：請從這裡開始加 ----------------
@pytest.mark.parametrize("reply, user_text, expected", [
    ("認領|雨傘|圖書館", "我要認領 12 號的雨傘", {
        "action": "認領",
        "category": "雨傘",
        "location": "圖書館",
        "item_id": 12,
    }),
    ("查詢|耳機|體育館", "請問有人撿到 3 號耳機嗎？", {
        "action": "查詢",
        "category": "耳機",
        "location": "體育館",
        "item_id": 3,
    }),
])
def test_parse_reply_extracts_fields_and_item_id_from_user_text(reply, user_text, expected):
    assert ai_parser.parse_reply(reply, user_text) == expected


@pytest.mark.parametrize("user_text, replies, expected", [
    (
        "我在餐廳掉了水壺",
        {"我在餐廳掉了水壺": "查詢|水壺|餐廳"},
        {"action": "查詢", "category": "水壺", "location": "餐廳", "item_id": None},
    ),
    (
        "我在操場撿到一把鑰匙",
        {"我在操場撿到一把鑰匙": "登記|鑰匙|操場"},
        {"action": "登記", "category": "鑰匙", "location": "操場", "item_id": None},
    ),
])
def test_parse_message_with_fake_ai(fake_ai, user_text, replies, expected):
    ask = fake_ai(replies)
    assert ai_parser.parse_message(user_text, ask) == expected


@pytest.mark.parametrize("user_text, expected_action, expected_category, expected_location", [
    ("我昨天掉的雨傘，現在有人撿到嗎？", "查詢", "雨傘", "未知"),
    ("在教室不見的學生證，有人撿到請通知", "查詢", "學生證", "教室"),
])
def test_keyword_ask_prioritizes_query_over_register(user_text, expected_action, expected_category, expected_location):
    ask = ai_parser.make_keyword_ask()
    result = ai_parser.parse_message(user_text, ask)
    assert result["action"] == expected_action
    assert result["category"] == expected_category
    assert result["location"] == expected_location

# ---------------- 第二輪：邊界與錯誤情況 ----------------

# ---------------- W12 第一輪 ----------------
@pytest.mark.parametrize("text, expected", [
    ("我要認領３號", "我要認領3號"),
    ("認領１２號", "認領12號"),
    ("沒有數字", "沒有數字"),
])
def test_w12_to_halfwidth_digits(text, expected):
    assert ai_parser.to_halfwidth_digits(text) == expected

# ---------------- W12 第二輪 ----------------
@pytest.mark.parametrize("text, expected", [
    ("０", "0"),
    ("２０２６年", "2026年"),
    ("abc", "abc"),
])
def test_w12_to_halfwidth_more(text, expected):
    assert ai_parser.to_halfwidth_digits(text) == expected

# 抓 P-A2：AI 回覆出現多個類別時，必須取「最早出現」的那一個
@pytest.mark.parametrize("reply, user_text, expected_category", [
    ("登記|雨傘或水壺|圖書館", "我在圖書館撿到東西", "雨傘"),
    ("查詢|是水壺還是雨傘？|教室", "請問有人撿到嗎", "水壺"),
    ("登記|耳機與鑰匙|操場", "撿到物品", "耳機"),
])
def test_parse_reply_picks_first_occurring_category(reply, user_text, expected_category):
    result = ai_parser.parse_reply(reply, user_text)
    assert result["category"] == expected_category

# -------------- W14 第一輪 --------------
@pytest.mark.parametrize("text, expected", [
    ("我在圖書館撿到一把傘", "登記|雨傘|圖書館"),
    ("有人撿到學生卡嗎", "查詢|學生證|未知"),
    ("我在餐廳撿到一把雨傘", "登記|雨傘|餐廳"),
])
def test_w14_keyword_alias(text, expected):
    assert ai_parser.make_keyword_ask()(text) == expected
