# 开发与编译

## ESP32

当前[源码快照](upstream/beta/)对应的版本见[同步记录](SYNC.md)，[G3 专用代码](upstream/beta/BRY88BBA15G/)与 [DAIKIN 公共工程](upstream/beta/DAIKIN/)共同构建。建议在 Linux 或 WSL2 的 Linux 文件系统中使用 Git 检出。准备 Python 3.11、venv、Git、CMake、Ninja、常用 C/C++ 构建工具和网络。第一次构建会下载依赖。上游 check_version.py 依赖独立 Git 根目录和提交信息，建议按以下命令检出与快照相同的提交构建。不能直接将本仓的子目录视为独立 Git 仓库。

```bash
commit=$(cat upstream/beta/.archive-commit)
git init g3-build
cd g3-build
git remote add origin https://github.com/phicomm-io/iotcloud-community-firmware.git
git fetch --depth=1 origin "$commit"
git checkout --detach FETCH_HEAD
python3 -m venv .venv
source .venv/bin/activate
python -m pip install platformio -r requirements-build.txt
PHICOMM_FIRMWARE_VARIANT=g3 ./DAIKIN/build.sh
```

构建米家研究版前先阅读[许可与使用边界](NOTICE.md)。在同一环境用 `PHICOMM_FIRMWARE_VARIANT=g3-mi-home ./DAIKIN/build.sh`。不设变体会选到 G2。普通环境为 bry88bba15g，米家环境为 bry88bba15g-mi-home。产物按 [package.py](upstream/beta/DAIKIN/package.py) 输出到 build 下。自行编译不含维护者的签名私钥，不能把 raw 文件改名当签名包。

|依赖或组件|版本与入口|
|---|---|
|PlatformIO 平台、ArduinoJson|[espressif32 6.12.0、ArduinoJson 6.21.5](upstream/beta/DAIKIN/platformio.ini)|
|ESP-IDF 与 Arduino-ESP32|[4.4.7 与 2.0.17](upstream/beta/DAIKIN/README.md)，G3 采用组合框架，参见 [CMake](upstream/beta/DAIKIN/CMakeLists.txt) 和 [sdkconfig](upstream/beta/DAIKIN/sdkconfig.defaults)|
|HomeSpan、蓝牙|[HomeSpan](upstream/beta/DAIKIN/lib/HomeSpan/) · [米家 SDK 及适配层](upstream/beta/common/xiaomi_iot/)|
|WebUI|[版本与 SHA-256](upstream/beta/frontend.lock.json) · [对应前端源码](https://github.com/phicomm-io/iotcloud-community-frontend/tree/a582ed4d0fa055cdb809311dec4a2ec20daccbac)，prepare.py 自动获取锁定的归档|
|协议与分区|[协议锁](upstream/beta/protocols.lock.json) · [屏幕协议](upstream/beta/BRY88BBA15G/screen-protocol.lock.json) · [8 MB 分区表](upstream/beta/BRY88BBA15G/partitions.csv)|

## 屏幕 SWM34SVET6-50

[屏幕工程](upstream/screen/) 独立构建。准备 arm-none-eabi-gcc、CMake、Python 和芯片厂商 SWM341_Lib。按 [SDK 文件摘要](upstream/screen/platform/swm34s/sdk.lock.json) 核对 Synwit SWM34S 2025-08-07 版本。另见 [LVGL 等依赖](upstream/screen/dependencies.lock.json) 和 [cJSON](upstream/screen/platform/cjson.lock.json)。厂商 SDK 和编译器需自行取得。

```bash
# 从本仓根目录执行，替换 SDK 绝对路径
cd upstream/screen
cache="$HOME/.cache/phicomm/sources"
mkdir -p "$cache"
git clone --depth 1 --branch v8.3.11 https://github.com/lvgl/lvgl.git "$cache/lvgl-8.3.11"
git clone --depth 1 --branch v1.7.19 https://github.com/DaveGamble/cJSON.git "$cache/cJSON-1.7.19"
python3 tools/check_dependencies.py "$cache/lvgl-8.3.11"
python3 tools/check_cjson.py "$cache/cJSON-1.7.19"
cmake -S . -B build/host -DCMAKE_BUILD_TYPE=Release
cmake --build build/host -j4
ctest --test-dir build/host --output-on-failure
cmake -S . -B build/arm -DCMAKE_TOOLCHAIN_FILE=platform/swm34s/arm-none-eabi.cmake \
  -DSCREEN_BUILD_FIRMWARE=ON -DSCREEN_BUILD_PREVIEW=OFF \
  -DSWM_SDK_DIR=/absolute/path/to/SWM341_Lib
cmake --build build/arm -j4
```

[屏幕应用、字库和恢复镜像锁](upstream/beta/screen-release.lock.json) 记录发行产物摘要。自行编译的文件需要另行验证，不能仅凭长度判断兼容性。
