# MIoT Explorer 🔍

Xiaomi MIoT-Spec-V2 设备规范查询工具。

查询和分析小米智能家居设备的 MIoT-Spec-V2 技术规范。**无需小米硬件设备**。

```bash
miot-explorer info          # 查看统计信息
miot-explorer ld            # 列出所有设备类型
miot-explorer ls            # 列出所有服务类型
miot-explorer s 音箱         # 搜索包含"音箱"的设备和服务
miot-explorer instances     # 查看所有设备实例
```

## 安装

```bash
pip install miot-explorer
```

或从源码运行：

```bash
git clone https://github.com/YOUR_USERNAME/miot-explorer.git
cd miot-explorer
pip install -e .
```

## 功能

| 命令 | 说明 |
|------|------|
| `miot-explorer list-devices` / `ld` | 列出所有设备类型（灯、空调、音箱……） |
| `miot-explorer list-services` / `ls` | 列出所有服务类型 |
| `miot-explorer list-properties` / `lp` | 列出所有属性类型 |
| `miot-explorer instances` | 查看指定设备类型的实例列表 |
| `miot-explorer search <keyword>` / `s` | 跨类型搜索关键词 |
| `miot-explorer urn-parse <urn>` | 解析 URN 为可读字段 |
| `miot-explorer info` | 工具信息与数据统计 |
| `miot-explorer clear-cache` | 清除本地 API 缓存 |
| `miot-explorer --no-cache <cmd>` | 强制刷新数据 |

## 使用示例

### 列出所有设备类型

```bash
$ miot-explorer ld
┌──────────────────────────┬──────────────┬──────────┐
│ 设备名 (EN)              │ 设备名 (CN)  │ 类型代码 │
├──────────────────────────┼──────────────┼──────────┤
│ Air Conditioner          │ 空调         │ 0000A004 │
│ Air Purifier             │ 空气净化器   │ 0000A007 │
│ Camera                   │ 摄像机       │ 0000A01C │
│ Curtain                  │ 窗帘         │ 0000A00C │
│ Fan                      │ 风扇         │ 0000A005 │
│ Light                    │ 灯           │ 0000A001 │
│ Lock                     │ 门锁         │ 0000A038 │
│ Robot Cleaner            │ 扫地机器人   │ 0000A006 │
│ Speaker                  │ 音箱         │ 0000A015 │
│ ...                      │ ...          │ ...      │
└──────────────────────────┴──────────────┴──────────┘
```

### 搜索

```bash
$ miot-explorer s 净化器

设备类型搜索结果: 2 个
┌──────────────┬──────────────┬──────────────────────────────────────────────┐
│ 英文名       │ 中文名       │ URN                                          │
├──────────────┼──────────────┼──────────────────────────────────────────────┤
│ Air Purifier │ 空气净化器   │ urn:miot-spec-v2:device:air-purifier:0000A007│
│ Water Purifier│ 净水器      │ urn:miot-spec-v2:device:water-purifier:...   │
└──────────────┴──────────────┴──────────────────────────────────────────────┘
```

### 查看设备实例

```bash
$ miot-explorer instances --type urn:miot-spec-v2:device:speaker:0000A015
┌──────────────┬────────┬──────────┬──────────┐
│ 设备类型     │ 厂商   │ 型号     │ 版本     │
├──────────────┼────────┼──────────┼──────────┤
│ speaker      │ miot   │ miot-a1  │ 1        │
│ speaker      │ xiaomi │ xiaomi-s12│         │
│ ...          │ ...    │ ...      │ ...      │
└──────────────┴────────┴──────────┴──────────┘
```

## 项目架构

```
miot-explorer/
├── miot_explorer/
│   ├── __init__.py     # 版本号
│   ├── cli.py          # CLI 入口和子命令
│   └── api.py          # MIoT-Spec 公开 API 客户端
├── tests/
│   └── test_api.py     # 单元测试
├── README.md
└── pyproject.toml
```

## 数据来源

所有数据来自 [miot-spec.org](https://miot-spec.org) 的公开 API，无需认证。

## License

MIT
