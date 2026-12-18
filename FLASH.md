# BRY88BBA15G 安装与恢复

[官网图文与分平台命令](https://phicomm-io.github.io/guides/daikin-g3-flash.html) · [版本目录](firmware/) · [原厂部件](STOCK.md)

## 先选路径

- 原厂能联网且支持 HTTP OTA 时，优先查看[免拆迁移](upstream/beta/tools/daikin_g3_migrate/README.md)。同批次 migration 工具包用于迁移 ESP32。保存好本机配置，不要把 Wi-Fi 或蓝牙配对资料提交到 Git。
- 已运行社区固件时，在设备局域网网页的「设置 → 固件升级」上传对应型号的签名包。普通版选 `.ota.bin.signed`，米家版选 `-mi-home.signed.bin`。先看该版本的跨版本说明。v1.0.0 普通版转 v1.1.2-beta.1 米家版已有成功实测。重启后核对设备 ID、版本、诊断里的 firmware_variant 和签名验证状态。
- 需要备份、无法联网或原厂不支持迁移时，按下节串口操作。全量镜像可能覆盖设置。不要把 raw、屏幕镜像或字库当作 ESP32 网页升级包。

## 拆机串口

断开电池和设备 USB 后接线。CH340G 等 USB-TTL 需确认 TX 为 3.3 V 逻辑，使用独立稳定 3.3 V 电源。禁止接 5 V。不要同时用多路电源向板子供电。

|板上信号|连接|
|---|---|
|3V3|独立 3.3 V 正极|
|GND|电源负极及 USB-TTL GND|
|GPIO1 / U0TXD|转换器 RX|
|GPIO3 / U0RXD|转换器 TX|
|GPIO0|下载时接 GND，完成断电后解除|
|EN / CHIP_PU|需要复位时短暂拉低再释放|

GPIO16/17 留给屏幕。GPIO0 接地后上电。Linux 示例使用 Python 3.10+，在专属备份目录中执行，每块设备使用新目录。把端口换成实际值，关闭串口终端。

```bash
python3 -m venv .venv
.venv/bin/python -m pip install 'esptool>=5,<6'
esp=(.venv/bin/python -m esptool --chip esp32 --port /dev/ttyUSB0 --baud 115200 --before no-reset --after no-reset)
"${esp[@]}" flash-id
```

核对 MAC 和 8 MB Flash。两次读取在 115200 下共需约 27 分钟。备份可能含网络配置和设备凭据，另存到私有位置。

```bash
umask 077
"${esp[@]}" read-flash 0 0x800000 stock-1.bin &&
"${esp[@]}" read-flash 0 0x800000 stock-2.bin &&
test "$(wc -c < stock-1.bin)" -eq 8388608 &&
cmp stock-1.bin stock-2.bin && sha256sum stock-*.bin
```

两次一致后，将同一发布目录中的 SHA256SUMS 和选定的完整镜像放在当前目录。下面默认普通版。米家版改用 `daikin_BRY88BBA15G-mi-home.all.bin`。若任一步失败，停下检查，不要继续写入。

```bash
image=daikin_BRY88BBA15G.all.bin
awk -v f="$image" '$2 == f' SHA256SUMS | sha256sum -c - &&
"${esp[@]}" write-flash 0x0 "$image" &&
"${esp[@]}" verify-flash 0x0 "$image"
```

校验后断电，解除 GPIO0 接地，移除下载线，再恢复电池与 USB。长按正面键约 2 秒开机。读写中断时先排查供电、共地和焊点，再重新进入下载模式。整片恢复只使用同机、校验通过的 8 MiB 备份，操作前确认目标 MAC。

## 屏幕和字库

ESP32 与 SWM34S 分开升级。先确保 USB 稳定、屏幕在线且诊断允许安装。局域网直连设备 IP，进入「设置 → 屏幕 → 资源与升级」。选择同版本 `daikin_G3_screen.bin`（421888 字节），上传并安装。正常路径保留原厂引导区。不要上传 recovery.bin。可选 `daikin_G3_zh32.iotfnt` 单独上传至字库入口。

遇到“设备忙”时先看诊断 screen.ota。transferring 且 sent 递增时不要断电、刷新上传或再次安装。完成后核对 installed、摘要、MCU 新会话与传感器更新。持续失联时参阅官网 J-Link 恢复章节，需要支持 STAR-MC1 的 J-Link、Synwit 插件与独立电源。

## 换网

优先在原网络的「设置 → Wi-Fi」验证并保存新 2.4 GHz 网络。短按背面网络键可请求配网。以 v1.1.2-beta.1 为例，若本次启动一直未联网，约 5 分钟后会自动开放 BRY88BBA15G-AP-加 MAC 后六位大写的热点。连接后打开 http://192.168.0.1/ 。内置电池仍供电时拔 USB 不一定关机，正面键长按约 3 秒关机，松开后再长按约 2 秒开机。
