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
# 抓 P-S1：每人認領上限（最多 2 件，第 3 件必須失敗）
def test_claim_exceeds_user_limit(sample_db):
    assert service.claim(sample_db, 1, "王小明")["ok"] is True
    assert service.claim(sample_db, 2, "王小明")["ok"] is True
    # sample_db 裡共有 3 筆待認領物品（從你的 test_w12_count_waiting 得知），直接認領第 3 筆測上限
    res = service.claim(sample_db, 3, "王小明")
    assert res["ok"] is False


# 抓 P-S2：描述長度限制（50 字內允許，超過 50 字必須失敗）
@pytest.mark.parametrize("desc_len, expected_ok", [
    (50, True),    # 邊界值：剛好 50 字應成功
    (51, False),   # 邊界值：51 字應失敗（抓出變成 60 字的 mutant）
])
def test_report_found_description_length_limit(db, desc_len, expected_ok):
    desc = "字" * desc_len
    res = service.report_found(db, "雨傘", "圖書館", desc)
    assert res["ok"] is expected_ok
# W14 第一輪
def test_w14_report_message_has_office_hours(db):
    result = service.report_found(db, "雨傘", "圖書館")
    assert result["ok"] is True
    assert "9:00" in result["message"]