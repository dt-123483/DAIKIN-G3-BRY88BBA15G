# 归档声明与许可边界

首次归档 2026-12-18 · dt-123483/DAIKIN-G3-BRY88BBA15G

这是独立整理的社区资料归档，与大金、小米及上游维护者无隶属或官方认证关系。名称和商标归各自权利人，使用它们是为了识别机型和兼容目标。原作者及贡献者保留版权。

- 当前快照来源与上游提交见[同步记录](SYNC.md)。以下为首次归档来源。
- [ESP32 工程原始提交](https://github.com/phicomm-io/iotcloud-community-firmware/tree/3478fb2ff7dc2e12fc9cfb6b7e275e4fdbd0aff3) 与 [屏幕工程原始提交](https://github.com/phicomm-io/iotcloud-bry88bba15g-screenmcu/tree/c59386c429871bc26339c7a6a19cfd5623241814) 随附各自 LICENSE。社区自有代码按 GPL-3.0 发布。本仓新增的原创说明、索引编排与脚本采用 GNU GPL 第 3 版，见 [LICENSE](LICENSE)。
- 归档变更包括拆分目录、编写中文使用说明、生成版本索引和校验表。上游源码快照保留文件内容，省略 GitHub 工作流与管理文件、站点附带的原厂二进制和安装程序。原仓的多机型目录用于保留相对路径、构建脚本和第三方声明。仓内镜像没有重新编译、修改或重新签名。
- 参阅[原始第三方声明](upstream/beta/THIRD_PARTY_NOTICES.md)、[许可文本](upstream/beta/licenses/)、[HomeSpan MIT 许可](upstream/beta/DAIKIN/lib/HomeSpan/LICENSE)、[屏幕工程说明](upstream/screen/README.md)。SDK、字体、图形、第三方库和依赖的权利分别由各自条款确定。下载或本地构建前请核对相应版本许可。
- **米家组件有独立限制。** 请一并阅读 [MIoT BLE SDK 许可](upstream/beta/common/xiaomi_iot/miot-ble-sdk/LICENSE)及[使用声明](upstream/beta/common/xiaomi_iot/miot-ble-sdk/NOTICE.md)。该组件只允许约定的非商业学习、研究、教学与技术交流，保留版权和声明。该限制仅适用于其覆盖的材料。不得由本仓 GPL 文本推定组合固件的商业授权或再分发权。米家二进制仅提供上游地址、大小和摘要。
- 原厂部件仅提供来源和摘要。字库与屏幕源码所附资源完全一致，参阅[字体版权与许可](upstream/screen/licenses/README.md)。个人 Flash 备份、账号、密钥与设备配置不属于归档。资料按现状提供，无适销性或特定用途担保。请先备份，核实板型与供电。

## 对应源码

每份[发布目录](firmware/)均列出该批次 ESP32、屏幕工程的完整提交和上游下载地址。可免费从对应 GitHub 提交页的 Code → Download ZIP 获取源码，或用 Git 检出该提交。构建与安装脚本、前端及协议依赖版本见该提交中的锁文件和 [构建说明](BUILD.md)。使用历史固件时以对应提交为准。若上游链接失效，请通过本仓 Issues 提供版本、文件名与摘要。
