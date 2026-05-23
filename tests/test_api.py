"""API 单元测试。"""

import json
from unittest.mock import patch, MagicMock

import pytest

from miot_explorer.api import (
    parse_urn,
    search_device_types,
)

# ── parse_urn ──────────────────────────────────────────────


class TestParseUrn:
    def test_full_urn(self):
        urn = "urn:miot-spec-v2:device:speaker:0000A015:miot-a1:1"
        result = parse_urn(urn)
        assert result["namespace"] == "miot-spec-v2"
        assert result["kind"] == "device"
        assert result["device_type"] == "speaker"
        assert result["vendor"] == "miot"
        assert result["model"] == "miot-a1"
        assert result["version_num"] == "1"

    def test_minimal_urn(self):
        urn = "urn:miot-spec-v2:device:light:0000A001"
        result = parse_urn(urn)
        assert result["device_type"] == "light"
        assert result["vendor"] == ""
        assert result["model"] == ""

    def test_xiaomi_urn(self):
        urn = "urn:miot-spec-v2:device:vacuum:0000A006:rockrobo-v1:1"
        result = parse_urn(urn)
        assert result["device_type"] == "vacuum"
        assert result["vendor"] == "rockrobo"
        assert result["model"] == "rockrobo-v1"


# ── search_device_types ───────────────────────────────────


class TestSearchDeviceTypes:
    @patch("miot_explorer.api.get_device_types")
    def test_search_by_english(self, mock_get):
        mock_get.return_value = [
            {"name_en": "Air Purifier", "name_zh": "空气净化器",
             "type": "urn:...:air-purifier:...", "urn": "urn:..."},
            {"name_en": "Water Purifier", "name_zh": "净水器",
             "type": "urn:...:water-purifier:...", "urn": "urn:..."},
            {"name_en": "Light", "name_zh": "灯",
             "type": "urn:...:light:...", "urn": "urn:..."},
        ]
        results = search_device_types("purifier")
        assert len(results) == 2

    @patch("miot_explorer.api.get_device_types")
    def test_search_by_chinese(self, mock_get):
        mock_get.return_value = [
            {"name_en": "Air Purifier", "name_zh": "空气净化器",
             "type": "urn", "urn": "urn"},
            {"name_en": "Light", "name_zh": "灯",
             "type": "urn", "urn": "urn"},
        ]
        results = search_device_types("净化器")
        assert len(results) == 1
        assert results[0]["name_zh"] == "空气净化器"

    @patch("miot_explorer.api.get_device_types")
    def test_search_no_results(self, mock_get):
        mock_get.return_value = [
            {"name_en": "Light", "name_zh": "灯", "type": "urn", "urn": "urn"},
        ]
        results = search_device_types("冰箱")
        assert len(results) == 0
