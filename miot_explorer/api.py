"""MIoT-Spec-V2 公开 API 客户端。"""

import json
import os
import time
from pathlib import Path
from typing import Any, Optional

import requests

BASE_URL = "https://miot-spec.org/miot-spec-v2"
CACHE_DIR = Path.home() / ".cache" / "miot-explorer"
CACHE_TTL = 3600  # 缓存有效期 1 小时


def _cache_path(name: str) -> Path:
    return CACHE_DIR / f"{name}.json"


def _load_cache(name: str) -> Optional[Any]:
    path = _cache_path(name)
    if not path.exists():
        return None
    try:
        data = json.loads(path.read_text(encoding="utf-8"))
        if time.time() - data.get("_cached_at", 0) > CACHE_TTL:
            return None
        return data.get("data")
    except (json.JSONDecodeError, OSError):
        return None


def _save_cache(name: str, data: Any) -> None:
    CACHE_DIR.mkdir(parents=True, exist_ok=True)
    payload = {"_cached_at": time.time(), "data": data}
    _cache_path(name).write_text(
        json.dumps(payload, ensure_ascii=False, indent=2), encoding="utf-8"
    )


def _fetch_json(url: str) -> Any:
    """请求 JSON 接口。"""
    resp = requests.get(url, timeout=15)
    resp.raise_for_status()
    return resp.json()


# ── 模板列表 ──────────────────────────────────────────────


def get_device_types(use_cache: bool = True) -> list[dict]:
    """获取所有设备类型模板列表。"""
    cache_name = "device_types"
    if use_cache:
        cached = _load_cache(cache_name)
        if cached is not None:
            return cached

    data = _fetch_json(f"{BASE_URL}/template/list/device")
    result = data.get("result", [])

    # 规范化为统一格式
    items = []
    for item in result:
        desc = item.get("description", {})
        items.append({
            "type": item["type"],
            "name_en": desc.get("en", ""),
            "name_zh": desc.get("zh_cn", desc.get("zh-Hans", "")),
            "urn": item["type"],
        })

    _save_cache(cache_name, items)
    return items


def get_service_types(use_cache: bool = True) -> list[dict]:
    """获取所有服务类型模板。"""
    cache_name = "service_types"
    if use_cache:
        cached = _load_cache(cache_name)
        if cached is not None:
            return cached

    data = _fetch_json(f"{BASE_URL}/template/list/service")
    result = data.get("result", [])

    items = []
    for item in result:
        desc = item.get("description", {})
        items.append({
            "type": item["type"],
            "name_en": desc.get("en", ""),
            "name_zh": desc.get("zh_cn", desc.get("zh-Hans", "")),
        })

    _save_cache(cache_name, items)
    return items


def get_property_types(use_cache: bool = True) -> list[dict]:
    """获取所有属性类型模板。"""
    cache_name = "property_types"
    if use_cache:
        cached = _load_cache(cache_name)
        if cached is not None:
            return cached

    data = _fetch_json(f"{BASE_URL}/template/list/property")
    result = data.get("result", [])

    items = []
    for item in result:
        desc = item.get("description", {})
        items.append({
            "type": item["type"],
            "name_en": desc.get("en", ""),
            "name_zh": desc.get("zh_cn", desc.get("zh-Hans", "")),
        })

    _save_cache(cache_name, items)
    return items


def get_all_instances(use_cache: bool = True) -> list[str]:
    """获取所有设备实例 URN 列表。"""
    cache_name = "all_instances"
    if use_cache:
        cached = _load_cache(cache_name)
        if cached is not None:
            return cached

    data = _fetch_json(f"{BASE_URL}/instances")
    instances = data.get("instances", [])

    _save_cache(cache_name, instances)
    return instances


def get_instances_by_type(device_type: str, use_cache: bool = True) -> list[str]:
    """按设备类型 URN 获取实例列表。"""
    cache_name = f"instances_{device_type.replace(':','_')}"
    if use_cache:
        cached = _load_cache(cache_name)
        if cached is not None:
            return cached

    data = _fetch_json(f"{BASE_URL}/instances?type={device_type}")
    instances = data.get("instances", [])

    _save_cache(cache_name, instances)
    return instances


# ── 解析辅助 ──────────────────────────────────────────────


def parse_urn(urn: str) -> dict:
    """解析 URN 为可读的字段。"""
    # urn:miot-spec-v2:device:speaker:0000A015:miot-a1:1
    parts = urn.split(":")
    result = {
        "full": urn,
        "namespace": parts[1] if len(parts) > 1 else "",
        "version": parts[2] if len(parts) > 2 else "",
        "kind": parts[3] if len(parts) > 3 else "",
        "category": parts[4] if len(parts) > 4 else "",
        "category_code": parts[5] if len(parts) > 5 else "",
    }

    # 提取型号 (vendor-model)
    if len(parts) > 6:
        model_parts = parts[6].split("-")
        result["vendor"] = model_parts[0] if model_parts else ""
        result["model"] = parts[6]
        result["version_num"] = parts[7] if len(parts) > 7 else ""
    else:
        result["vendor"] = ""
        result["model"] = ""
        result["version_num"] = ""

    result["device_type"] = parts[4] if len(parts) > 4 else ""
    return result


def search_device_types(keyword: str) -> list[dict]:
    """搜索设备类型（匹配英文或中文名）。"""
    devices = get_device_types()
    keyword_lower = keyword.lower()
    results = []
    for d in devices:
        if (keyword_lower in d["name_en"].lower()
                or keyword_lower in d["name_zh"]
                or keyword_lower in d["type"].lower()):
            results.append(d)
    return results


def search_service_types(keyword: str) -> list[dict]:
    """搜索服务类型。"""
    services = get_service_types()
    keyword_lower = keyword.lower()
    results = []
    for s in services:
        if (keyword_lower in s["name_en"].lower()
                or keyword_lower in s["name_zh"]
                or keyword_lower in s["type"].lower()):
            results.append(s)
    return results
