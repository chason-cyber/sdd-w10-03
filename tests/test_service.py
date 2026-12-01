"""0B 負責：商業規則層（service.py）的測試。

上面兩個是老師的範例；請在「第一輪」「第二輪」下面加上你的測試。
提示：service 的每個函式都回傳 {"ok": ..., "message": ..., "data": ...}，大多只要檢查 ["ok"]。
"""
import pytest

import service


# ---------------- 範例（老師提供）----------------
def test_report_found_normal(db):
    assert service.report_found(db, "雨傘", "圖書館")["ok"] is True


@pytest.mark.parametrize("item_id, claimer, expected_ok", [
    (1, "王小明", True),      # 正常：認領 1 號
    (99, "王小明", False),    # 錯誤：沒有 99 號
])
def test_claim(sample_db, item_id, claimer, expected_ok):
    assert service.claim(sample_db, item_id, claimer)["ok"] is expected_ok


# ---------------- 第一輪：請從這裡開始加 ----------------
def test_report_found_normal(db):
    res = service.report_found(db, "雨傘", "圖書館", "黑色折疊傘")
    assert res["ok"] is True
    assert res["data"]["id"] == 1


@pytest.mark.parametrize("category, location", [
    ("", "圖書館"),
    (None, "圖書館"),
    ("不存在的物品", "圖書館"),
    ("雨傘", ""),
    ("雨傘", None),
    ("雨傘", "不存在的地點"),
])
def test_report_found_invalid_category_or_location(db, category, location):
    res = service.report_found(db, category, location, "測試描述")
    assert res["ok"] is False


def test_claim_already_claimed_item(sample_db):
    assert service.claim(sample_db, 1, "王小明")["ok"] is True
    res = service.claim(sample_db, 1, "李大華")
    assert res["ok"] is False

# ---------------- 第二輪：邊界與錯誤情況 ----------------
# 測試每人認領數量剛好等於上限時再次認領會被拒絕（抓 P-S1 上限少算一件）
def test_claim_rejects_when_reaching_max_claims(db, monkeypatch):
    monkeypatch.setattr(service, "MAX_CLAIMS_PER_PERSON", 2)
    assert service.report_found(db, "雨傘", "圖書館")["ok"] is True
    assert service.report_found(db, "水壺", "餐廳")["ok"] is True
    assert service.report_found(db, "耳機", "教室")["ok"] is True
    assert service.claim(db, 1, "王小明")["ok"] is True
    assert service.claim(db, 2, "王小明")["ok"] is True
    res = service.claim(db, 3, "王小明")
    assert res["ok"] is False


# 測試描述長度超過 50 字會被拒絕（抓 P-S2 長度限制變成 60 字）
def test_report_found_rejects_description_over_50_chars(db):
    desc_51 = "a" * 51
    res = service.report_found(db, "雨傘", "圖書館", desc_51)
    assert res["ok"] is False