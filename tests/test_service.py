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
# W12 第一輪
def test_w12_count_waiting(sample_db):
    assert service.count_waiting(sample_db) == 3
    # W12 第二輪
@pytest.mark.parametrize("claim_ids, expected", [
    ([], 3),
    ([1], 2),
    ([1, 2], 1),
])
def test_w12_count_waiting_after_claims(sample_db, claim_ids, expected):
    for item_id in claim_ids:
        service.claim(sample_db, item_id, "小明")
    assert service.count_waiting(sample_db) == expected

# ---------------- 加分 B：mutant 檢查補強 ----------------
def test_claim_limit_per_person(sample_db):
    # 每人最多認領 2 件：第 3 件應被拒絕（P-S1）
    assert service.claim(sample_db, 1, "小明")["ok"] is True
    assert service.claim(sample_db, 2, "小明")["ok"] is True
    assert service.claim(sample_db, 3, "小明")["ok"] is False
    # 上限是算「每個人」的：換別人認領同一件仍可成功
    assert service.claim(sample_db, 3, "李大華")["ok"] is True


def test_report_found_description_length_limit(db):
    # 描述上限 50 字：剛好 50 字可以，51 字應被拒絕（P-S2）
    assert service.report_found(db, "雨傘", "圖書館", "傘" * 50)["ok"] is True
    assert service.report_found(db, "雨傘", "圖書館", "傘" * 51)["ok"] is False
