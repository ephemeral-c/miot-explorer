"""MIoT Explorer CLI 入口。"""

import argparse
import sys
from typing import Any

from rich.console import Console
from rich.table import Table
from rich.panel import Panel
from rich import box

from . import __version__
from .api import (
    get_device_types,
    get_service_types,
    get_property_types,
    get_all_instances,
    get_instances_by_type,
    search_device_types,
    search_service_types,
    parse_urn,
)

console = Console()


def cmd_list_devices(args: argparse.Namespace) -> None:
    """列出所有设备类型。"""
    devices = get_device_types(use_cache=not args.no_cache)

    if args.search:
        devices = [d for d in devices if
                   args.search.lower() in d["name_en"].lower()
                   or args.search.lower() in d["name_zh"]
                   or args.search.lower() in d["type"].lower()]

    table = Table(title=f"MIoT 设备类型 ({len(devices)} 个)", box=box.ROUNDED)
    table.add_column("设备名 (EN)", style="cyan")
    table.add_column("设备名 (CN)", style="green")
    table.add_column("类型代码")

    for d in sorted(devices, key=lambda x: x["name_en"]):
        code = d["type"].split(":")[-2]  # 0000AXXX
        table.add_row(d["name_en"], d["name_zh"], code)

    console.print(table)


def cmd_list_services(args: argparse.Namespace) -> None:
    """列出所有服务类型。"""
    services = get_service_types(use_cache=not args.no_cache)

    if args.search:
        services = [s for s in services if
                    args.search.lower() in s["name_en"].lower()
                    or args.search.lower() in s["name_zh"]
                    or args.search.lower() in s["type"].lower()]

    table = Table(title=f"MIoT 服务类型 ({len(services)} 个)", box=box.ROUNDED)
    table.add_column("服务名 (EN)", style="cyan")
    table.add_column("服务名 (CN)", style="green")
    table.add_column("URN 代码")

    for s in sorted(services, key=lambda x: x["name_en"])[:100]:  # 限制显示
        code = s["type"].split(":")[-2]
        table.add_row(s["name_en"], s["name_zh"], code)

    if len(services) > 100:
        console.print(f"[dim]... 还有 {len(services) - 100} 个未显示[/dim]")

    console.print(table)


def cmd_list_properties(args: argparse.Namespace) -> None:
    """列出所有属性类型。"""
    props = get_property_types(use_cache=not args.no_cache)

    if args.search:
        props = [p for p in props if
                 args.search.lower() in p["name_en"].lower()
                 or args.search.lower() in p["name_zh"]
                 or args.search.lower() in p["type"].lower()]

    table = Table(title=f"MIoT 属性类型 ({len(props)} 个)", box=box.ROUNDED)
    table.add_column("属性名 (EN)", style="cyan")
    table.add_column("属性名 (CN)", style="green")
    table.add_column("URN 代码")

    for p in sorted(props, key=lambda x: x["name_en"])[:100]:
        code = p["type"].split(":")[-2]
        table.add_row(p["name_en"], p["name_zh"], code)

    if len(props) > 100:
        console.print(f"[dim]... 还有 {len(props) - 100} 个未显示[/dim]")

    console.print(table)


def cmd_instances(args: argparse.Namespace) -> None:
    """查询设备实例。"""
    if args.type:
        # 按设备类型查实例
        instances = get_instances_by_type(args.type, use_cache=not args.no_cache)
    else:
        instances = get_all_instances(use_cache=not args.no_cache)

    if not instances:
        console.print("[yellow]未找到实例[/yellow]")
        return

    table = Table(
        title=f"设备实例 ({len(instances)} 个)",
        box=box.ROUNDED,
    )
    table.add_column("设备类型", style="cyan")
    table.add_column("厂商", style="green")
    table.add_column("型号")
    table.add_column("版本")

    for inst in sorted(instances):
        parsed = parse_urn(inst)
        table.add_row(
            parsed["device_type"] or "-",
            parsed["vendor"] or "-",
            parsed["model"] or "-",
            parsed["version_num"] or "-",
        )

    # 搜索过滤
    if args.search:
        console.print(f"[dim]（显示全部，可在结果中 Ctrl+F 搜索 {args.search}）[/dim]")

    console.print(table)


def cmd_search(args: argparse.Namespace) -> None:
    """搜索设备类型。"""
    keyword = args.keyword

    # 设备类型
    devices = search_device_types(keyword)
    if devices:
        console.print(Panel(f"[bold]设备类型搜索结果: {len(devices)} 个[/bold]"))
        table = Table(box=box.SIMPLE)
        table.add_column("英文名", style="cyan")
        table.add_column("中文名", style="green")
        table.add_column("URN")
        for d in sorted(devices, key=lambda x: x["name_en"]):
            table.add_row(d["name_en"], d["name_zh"], d["type"])
        console.print(table)

    # 服务类型
    services = search_service_types(keyword)
    if services:
        console.print(Panel(f"[bold]服务类型搜索结果: {len(services)} 个[/bold]"))
        table = Table(box=box.SIMPLE)
        table.add_column("英文名", style="cyan")
        table.add_column("中文名", style="green")
        table.add_column("URN")
        for s in sorted(services, key=lambda x: x["name_en"])[:30]:
            table.add_row(s["name_en"], s["name_zh"], s["type"])
        console.print(table)

    if not devices and not services:
        console.print(f"[yellow]没有找到包含 '{keyword}' 的结果[/yellow]")


def cmd_urn_parse(args: argparse.Namespace) -> None:
    """解析 URN。"""
    parsed = parse_urn(args.urn)

    table = Table(title=f"URN 解析: {args.urn}", box=box.ROUNDED)
    table.add_column("字段", style="cyan")
    table.add_column("值", style="white")

    for key, value in parsed.items():
        if key == "full":
            continue
        table.add_row(key, str(value) if value else "-")

    console.print(table)

    # 查找对应设备类型名称
    if parsed["kind"] == "device":
        devices = get_device_types(use_cache=not args.no_cache)
        for d in devices:
            if d["type"] == ":".join(parsed["full"].split(":")[:6]):
                console.print(f"\n[dim]→ 设备类型: {d['name_en']} / {d['name_zh']}[/dim]")
                break


def cmd_info(args: argparse.Namespace) -> None:
    """显示工具信息。"""
    console.print(Panel(f"[bold]MIoT Explorer v{__version__}[/bold]"))
    console.print("Xiaomi MIoT-Spec-V2 设备规范查询工具")
    console.print()
    console.print("数据来源: [link]https://miot-spec.org[/link]")
    console.print("缓存目录: ~/.cache/miot-explorer/")
    console.print()

    # 统计数据
    devices = get_device_types(use_cache=not args.no_cache)
    services = get_service_types(use_cache=not args.no_cache)
    props = get_property_types(use_cache=not args.no_cache)
    instances = get_all_instances(use_cache=not args.no_cache)

    table = Table(box=box.SIMPLE)
    table.add_column("项目", style="cyan")
    table.add_column("数量", style="bold yellow")
    table.add_row("设备类型", str(len(devices)))
    table.add_row("服务类型", str(len(services)))
    table.add_row("属性类型", str(len(props)))
    table.add_row("设备实例", str(len(instances)))
    console.print(table)


def cmd_clear_cache(args: argparse.Namespace) -> None:
    """清除本地缓存。"""
    import shutil
    cache_dir = __import__("pathlib").Path.home() / ".cache" / "miot-explorer"
    if cache_dir.exists():
        shutil.rmtree(cache_dir)
        console.print("[green]缓存已清除[/green]")
    else:
        console.print("[yellow]缓存目录不存在[/yellow]")


def build_parser() -> argparse.ArgumentParser:
    """构建 CLI 参数解析器。"""
    parser = argparse.ArgumentParser(
        prog="miot-explorer",
        description="Xiaomi MIoT-Spec-V2 设备规范查询工具",
    )
    parser.add_argument(
        "--no-cache", action="store_true", help="不使用本地缓存，直接从 API 拉取"
    )
    parser.add_argument(
        "--version", action="store_true", help="显示版本号"
    )

    sub = parser.add_subparsers(dest="command", help="子命令")

    # list-devices
    p = sub.add_parser("list-devices", aliases=["ld"], help="列出所有设备类型")
    p.add_argument("--search", "-s", type=str, default="", help="搜索关键词")
    p.set_defaults(func=cmd_list_devices)

    # list-services
    p = sub.add_parser("list-services", aliases=["ls"], help="列出所有服务类型")
    p.add_argument("--search", "-s", type=str, default="", help="搜索关键词")
    p.set_defaults(func=cmd_list_services)

    # list-properties
    p = sub.add_parser("list-properties", aliases=["lp"], help="列出所有属性类型")
    p.add_argument("--search", "-s", type=str, default="", help="搜索关键词")
    p.set_defaults(func=cmd_list_properties)

    # instances
    p = sub.add_parser("instances", aliases=["i"], help="查询设备实例")
    p.add_argument("--type", "-t", type=str, default="",
                   help="设备类型 URN（可选，不传则列出全部）")
    p.add_argument("--search", "-s", type=str, default="", help="搜索关键词")
    p.set_defaults(func=cmd_instances)

    # search
    p = sub.add_parser("search", aliases=["s"], help="搜索设备/服务类型")
    p.add_argument("keyword", type=str, help="关键词")
    p.set_defaults(func=cmd_search)

    # urn-parse
    p = sub.add_parser("urn-parse", aliases=["urn"], help="解析 URN")
    p.add_argument("urn", type=str, help="URN 字符串")
    p.set_defaults(func=cmd_urn_parse)

    # info
    p = sub.add_parser("info", help="显示工具信息和统计")
    p.set_defaults(func=cmd_info)

    # clear-cache
    p = sub.add_parser("clear-cache", aliases=["cc"], help="清除本地缓存")
    p.set_defaults(func=cmd_clear_cache)

    return parser


def main() -> None:
    """主入口。"""
    parser = build_parser()
    args = parser.parse_args()

    if args.version:
        console.print(f"miot-explorer v{__version__}")
        return

    if not hasattr(args, "func"):
        parser.print_help()
        return

    try:
        args.func(args)
    except KeyboardInterrupt:
        console.print("\n[yellow]已取消[/yellow]")
        sys.exit(1)
    except Exception as e:
        console.print(f"[red]错误: {e}[/red]")
        if args.no_cache:
            console.print(
                "[dim]提示: 尝试去掉 --no-cache 使用缓存，或检查网络连接[/dim]"
            )
        sys.exit(1)


if __name__ == "__main__":
    main()
