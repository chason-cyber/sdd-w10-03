"""0A 負責：資料存取層（repository.py）的測試。

上面兩個是老師的範例；請在「第一輪」「第二輪」下面加上你的測試。
提示：sample_db 裡有 1 號雨傘（圖書館）、2 號水壺（餐廳）、3 號雨傘（教室）。
"""
import pytest

import repository


# ---------------- 範例（老師提供）----------------
def test_add_item_returns_new_id(db):
    assert repository.add_item(db, "雨傘", "圖書館", "黑傘") == 1


def test_get_item_not_found_returns_none(db):
    assert repository.get_item(db, 99) is None


# ---------------- 第一輪：請從這裡開始加 ----------------
def test_add_item_inserts_and_sets_defaults(sample_db):
    new_id = repository.add_item(sample_db, "水壺", "圖書館", "藍色保溫瓶")
    item = repository.get_item(sample_db, new_id)

    assert isinstance(new_id, int) and new_id > 0
    assert item is not None
    assert item["category"] == "水壺"
    assert item["location"] == "圖書館"
    assert item["description"] == "藍色保溫瓶"
    assert item["status"] == "待認領"
    assert item["claimer"] is None


def test_get_item_nonexistent_returns_none(sample_db):
    assert repository.get_item(sample_db, 999) is None


@pytest.mark.parametrize(
    "category,location,expected_ids",
    [
        ("雨傘", "圖書館", [1]),
        ("雨傘", "教室", [3]),
        ("水壺", "圖書館", []),
    ],
)
def test_find_items_filters_by_category_and_location(sample_db, category, location, expected_ids):
    items = repository.find_items(sample_db, category=category, location=location)
    assert [row["id"] for row in items] == expected_ids


def test_mark_claimed_prevents_second_claim(sample_db):
    first_result = repository.mark_claimed(sample_db, 1, "王小明")
    second_result = repository.mark_claimed(sample_db, 1, "李小華")
    item = repository.get_item(sample_db, 1)

    assert first_result is True
    assert second_result is False
    assert item["status"] == "已認領"
    assert item["claimer"] == "王小明"


def test_category_stats_empty_items_keeps_zero_counts(db):
    stats = repository.category_stats(db)

    assert len(stats) > 0
    assert all(
        row["總件數"] == 0 and row["待認領"] == 0 and row["已認領"] == 0
        for row in stats
    )

# ---------------- 第二輪：邊界與錯誤情況 ----------------
# 抓 P-R2：物品被標記為已認領後，find_items 查詢時應排除該筆物品
def test_find_items_excludes_claimed_item(sample_db):
    assert repository.mark_claimed(sample_db, 1, "王小明") is True
    items = repository.find_items(sample_db, category="雨傘", location="圖書館")
    assert [row["id"] for row in items] == []


# 邊界案例：找不到指定編號的物品時，mark_claimed 應回傳 False
def test_mark_claimed_nonexistent_item_returns_false(sample_db):
    assert repository.mark_claimed(sample_db, 999, "王小明") is False


# 邊界案例：查詢沒有認領紀錄的人員時，count_claimed_by 應回傳 0
def test_count_claimed_by_unknown_claimer_returns_zero(sample_db):
    assert repository.count_claimed_by(sample_db, "查無此人") == 0


# W12 第一輪
def test_w12_category_stats_after_claim(sample_db):
    repository.mark_claimed(sample_db, 1, "小明")
    stats = {s["類別"]: s for s in repository.category_stats(sample_db)}
    assert stats["雨傘"]["總件數"] == 2
    assert stats["雨傘"]["已認領"] == 1
    assert stats["雨傘"]["待認領"] == 1


# W12 第二輪
@pytest.mark.parametrize("location, expected_ids", [
    ("圖書館", [1]),
    ("教室", [3]),
    ("操場", []),
])
def test_w12_find_items_by_location(sample_db, location, expected_ids):
    items = repository.find_items(sample_db, None, location)
    assert [it["id"] for it in items] == expected_ids


# W14 第一輪
def test_w14_stats_has_raincoat(sample_db):
    names = [s["類別"] for s in repository.category_stats(sample_db)]
    assert "雨衣" in names