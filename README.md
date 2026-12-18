# 大金 G3 空气质量检测仪 · BRY88BBA15G

面向带屏幕的第三代 SENSOR3_ESP32。这里整理了 ESP32 联网固件、SWM34S 屏幕固件、编译依赖、安装与恢复资料。**G1、G2 的引脚与镜像不能套用到 G3。**

[固件总表](firmware/) · [烧录与换网](FLASH.md) · [构建环境](BUILD.md) · [原厂部件](STOCK.md) · [许可声明](NOTICE.md)

## 选固件

归档日期为 2026-12-18。下表固定到当日版本，不会自动追随上游。每个发布目录包含本地镜像、上游直链、校验表和两颗芯片的对应源码。

|场景|入口|使用建议|
|---|---|---|
|普通版稳定版|[v1.0.0](firmware/v1.0.0/)|新装先看此版。需要米家功能时另选有米家包的 Beta|
|普通版与米家版 Beta|[v1.1.2-beta.2](firmware/v1.1.2-beta.2/)|本次归档最新 Beta，含树色 SS006 实时读数修复。查看[上游说明](https://github.com/phicomm-io/iotcloud-community-firmware/releases/tag/v1.1.2-beta.2)|
|已有米家版设备|[v1.1.2-beta.1](firmware/v1.1.2-beta.1/)|保存对应版本，便于对照和复现|
|历史 Beta、RC 和测试批次|[全部 18 批](firmware/README.md)|只含源码的标签另列，避免将标签误认为刷机包|

串口首次安装用 `.all.bin`。ESP32 网页升级用同型号签名包。屏幕网页升级用同批次的 `daikin_G3_screen.bin`。**先做双份备份，绝不要把屏幕恢复镜像写进 ESP32。**

## 离线文件和校验

[机器可读清单](firmware/index.json) 共 256 条附件记录，按 SHA-256 去重后为 205 个内容。216 项直接入库，包括普通版全量、OTA、屏幕应用、字库、恢复、迁移和发布元数据。米家附件及历史 direct-uart 工具保留上游原始下载地址与摘要。原厂资料另列。请先阅读[米家许可与限制](NOTICE.md)。

在仓库根目录使用 Python 3.10+，无需第三方包。下载模式会复制已归档原件，并从 GitHub 补齐所选版本的外部文件，逐项核对大小和 SHA-256。下载仅保存文件，不会自动刷机。

```bash
python archive.py
python archive.py v1.1.2-beta.2 --download
python archive.py all --download
```

默认核验 Git 内镜像。完整下载位于 downloads/版本号/。每个版本中的 MIRROR.sha256 只列本仓实存附件，SHA256SUMS 列上游全部 G3 附件。校验值来自上游 Release API 的 digest 字段，不能替代设备自身的签名检查。

## 按任务查资料

|主题|本地材料|官网|
|---|---|---|
|安装、串口、J-Link|[安装教程](FLASH.md) · [刷机准备](upstream/beta/docs/public/flash-prep.md)|[完整分平台教程](https://phicomm-io.github.io/guides/daikin-g3-flash.html)|
|按键、传感器、校准|[功能指南](upstream/beta/docs/public/daikin-g3-guide.md)|[操作说明](https://phicomm-io.github.io/guides/daikin-g3-guide.html)|
|屏幕组件和布局|[布局指南](upstream/beta/docs/public/daikin-g3-layout.md) · [屏幕源码](upstream/screen/)|[布局说明](https://phicomm-io.github.io/guides/daikin-g3-layout.html)|
|网络和联动|[扩展服务](upstream/beta/docs/public/daikin-g3-services.md) · [服务协议](upstream/beta/BRY88BBA15G/SERVICES.md)|[服务说明](https://phicomm-io.github.io/guides/daikin-g3-services.html)|
|异常排查|[诊断指南](upstream/beta/docs/public/daikin-g3-diagnostics.md) · [屏幕恢复](upstream/screen/docs/RECOVERY-WDT.md)|[在线诊断说明](https://phicomm-io.github.io/guides/daikin-g3-diagnostics.html)|
|开发、SDK、接线协议|[构建步骤](BUILD.md) · [硬件与协议](upstream/beta/docs/public/daikin-g3-development.md)|[开发资料](https://phicomm-io.github.io/guides/daikin-g3-development.html)|

上游文档源文件保留站点占位符和相对路由，阅读渲染版请使用官网链接。[官网首页](https://phicomm-io.github.io/) · [G3 下载页](https://phicomm-io.github.io/downloads/daikin-g3/) · [原始固件仓库](https://github.com/phicomm-io/iotcloud-community-firmware) · [屏幕仓库](https://github.com/phicomm-io/iotcloud-bry88bba15g-screenmcu)

独立归档，非厂商官方发布。社区自有代码采用 [GPL-3.0](LICENSE)。第三方 SDK、米家 BLE、字体和原厂资源按各自许可使用，详见 [NOTICE](NOTICE.md)。
