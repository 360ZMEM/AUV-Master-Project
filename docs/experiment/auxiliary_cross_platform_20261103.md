# 辅助工具与跨平台可用验证（2026-11-03）

本机为 Ubuntu 22.04 / Linux x86-64，业务 smoke 使用 `/usr/bin/python3` 3.10、NumPy 1.24.4、PySide6 6.6.0。开始时 HEAD 为 `929c68a`，Mag 子模块 pin `c71ca94`、ADC pin `4439784`；两个子模块工作区无改动。根仓库已有并行论文、架构图、文档治理及未跟踪研究工具修改，均保留。本次只修改桌面 smoke 入口、依赖锁、Beamer 的 PGF 兼容代码及关联说明。

当前状态为 **OFFLINE_TESTED / MOCK_VALIDATED**；macOS 与 Windows 原生运行仍为 **NOT_RUN**。`field_release_authorized=false`。

| 项目 | 本次结果 | 证据边界 |
| --- | --- | --- |
| 共享协议、Foxglove 布局、TMR 分析、控制台状态 | 26 项通过 | 本机离线测试 |
| ADC 子模块 | 56 项通过 | 本机测试，不连接 ADC |
| 控制台明暗主题、ADC 窗口、PCAP 回放 | 离屏与新增脚本的本机桌面 smoke 通过 | 合成界面，两份 PCAP 各 57 包 |
| GUI 按钮到 UDP | 两个 72 字节 CKTH 包通过 | 仅本机回环，不发送到 AUV |
| Foxglove inspection-v2 | JSON 生成通过 | 未新增 Foxglove Desktop 交互验收 |
| MCAP | Python 包、ROS 插件、已有当前 bag 读取通过 | 读取另一会话本日 bag：59.451675842 秒、21249 条；本任务没有重新录包 |
| 旧 C# 控制台 | Mono Release/x86 编译通过，24 warning / 0 error | 未执行 Windows 原生程序 |
| Windows x64 依赖 | 45 个 wheel 下载/哈希及目标依赖闭包通过 | CPython 3.10，不是原生安装/运行 |
| macOS 12 Intel / Apple Silicon 依赖 | 各 44 个 wheel 下载/哈希及目标依赖闭包通过 | CPython 3.10，不是原生安装/运行 |
| 主论文、学院中期、上游中期 | 独立构建为 145 / 38 / 38 页，三个严格检查门均通过 | 当前工作区版本，不沿用旧记录页数；不覆盖正式发布 PDF |
| 答辩 Beamer | 20 页，缺字、未定义引用及 Overfull 均为零 | 已消除旧 nullfont 问题，抽查系统图和参考文献；未做逐页终审 |

82 是两组测试的唯一用例总数。新增脚本在本机桌面和最终离屏模式复跑同一组用例，重复执行不累加为新增用例。

## 修正与原生复跑

新增[桌面 smoke 脚本](../../tools/smoke_auxiliary_desktop.py)及[三份目标依赖锁](../../tools/desktop_smoke/README.md)，取代只能从本地忽略目录取得的旧验收脚本。按该 README 在目标机器建立独立环境后执行：

```bash
python tools/smoke_auxiliary_desktop.py --desktop
```

每次产生独立结果目录。`AUV_DATA_ROOT` 仅给本次子进程指向新目录的 `data/`；不修改 shell 配置和仓库通信配置。真实串口、系统权限、不同 DPI/字体、C# 原生运行及 HoloOcean 引擎仍需对应环境核验。

Beamer 的首次诊断将 `\tracinglostchars` 提升为 3，确认错误来自 TeX Live 2022 的 `pgfsys-dvipdfmx.def`：遮罩缓存末尾的 `\expandafter\let` 序列把 PDF 对象编号泄漏为文本。`thubeamer-1.2/auv-defense.tex` 现以精确匹配补丁将该缓存改为展开后的编号；只作用于匹配此实现的 XeTeX 驱动，不改系统 TeX。保留 `\tracinglostchars=3`，未来真实缺字直接使构建失败，不屏蔽告警。修正前的致命诊断退出 1，修正后完整构建退出 0。

仍保留的告警为 Fandol 字体的 `Script CJK` 声明提示，以及 xdvipdfmx 提示被引用图片 PDF 版本 1.7 高于输出默认 1.5。Poppler 提取 PDF 文本时另有字体类型与嵌入字体不匹配提示，命令退出 0，已查看的页面可读；不据此声称全部版面终审通过。控制台的部分图标显示也需在目标系统复查。

## 本机证据与复现

详细原始记录保存在本地忽略目录 `.auv_data/cross-platform/20261103-resume/`：

- `checks.json`、`regression.xml`、`adc-tests.xml`：原组合检查。
- `portable-run/result.json`、`portable-final/result.json`：新增入口的桌面与最终离屏复跑；最终脚本另外固定子进程 UTF-8 输出，避免 Windows 重定向日志的默认编码差异。
- `current-<target>.json`、`current-<target>.log`、`current-target-marker-audit.json`：本次逐包 dry-run 和目标 marker/版本/wheel 标签复核；使用 Conda 中 pip 25.3，仅 dry-run，不安装到 Conda。系统 pip 22.0.2 不支持 dry-run、pip 23.0.1 初次缺少 target 参数的失败记录均保留。
- `beamer-diagnostic/`、`beamer-build.log`：未修正的失败与修正后的成功记录。
- `pdf-inspection.json`、抽查 PNG、`source-protection.json`：PDF 路径、页数、SHA-256 与源码保护核对。开始核对的 309 个相关源码中，本任务仅修改 Beamer 入口。
- `current-ros-mcap-info.log`：读取 `.auv_data/bags/20261103_224423/rosbag` 的输出。

这些日志与构建 PDF 不作为新正式交付提交。新增脚本、依赖锁及本记录可由 Git 获取，其他机器可重新生成本地证据。TeX Live 没有重装或升级；本机业务依赖的 `pip check` 已通过，无需重复安装。APT 两个自动更新 timer 仍 disabled，最终生效的 `APT::Periodic::Enable` 和 `Unattended-Upgrade` 均为 0；本轮只读取状态，没有中止任何更新进程。

三份 TeX 复现命令如下，在 `thuthesis/` 中执行，每个输出分别传给 `python3 ../tools/check_middle_build.py <输出目录>/<入口>`：

```bash
latexmk -recorder -outdir=build/cross-platform-20261103/auv-thesis auv-thesis.tex
latexmk -recorder -outdir=build/cross-platform-20261103/auv-middle-defense-school auv-middle-defense-school.tex
latexmk -recorder -outdir=build/cross-platform-20261103/auv-middle-defense-main auv-middle-defense-main.tex
```

Beamer 在 `thubeamer-1.2/` 执行 `latexmk -xelatex -recorder -interaction=nonstopmode -halt-on-error -outdir=build/cross-platform-20261103 auv-defense.tex`。以上是本机已执行的构建命令，不代表 macOS/Windows 的 TeX 环境已经验证。
