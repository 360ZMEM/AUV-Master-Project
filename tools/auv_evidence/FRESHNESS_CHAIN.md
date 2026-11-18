# AE-S3-02-G003：原方法体与源时间观察

本工具是补充源码审计，状态 OFFLINE_TESTED；不增加实验 run、预登记 F/T/M 或物理试次。G003 保持 OPEN，`field_release_authorized=false`。当前有效部署参数、消息头与真实采样的关系、ROS executor/DDS 和独立物理反馈均未验证。

## 入口与复算

```bash
python -X utf8 tools/auv_evidence/audit_freshness_chain.py --scenario all
# 用上条命令返回的绝对 scope 路径；只追加图和报告，不重做 raw/derived
python -X utf8 tools/auv_evidence/audit_freshness_chain.py --reuse /绝对路径/scope__...
python -X utf8 -m pytest -q tools/auv_evidence/tests/test_freshness_chain.py tools/auv_evidence/tests/test_freshness_chain_artifacts.py
```

复用根证据工具环境及 NumPy/Matplotlib，无新增依赖。输出在本地忽略目录 `artifacts/auv-evidence/freshness_chain/`；可用进程级 `AUV_EVIDENCE_ROOT` 指向另一个本地证据目录。UTF-8 只作用于本次命令。命令启用既有离线钩子，不导入或构造 ROS 节点，不连接或发送设备数据。

## 执行边界

`freshness_chain.py` 从冻结的原文件 AST 选取回调/门禁方法体；原纯 `CommandArbiter` 和 `AutonomyGuard` 直接执行。六个方法来源分别为旧磁跟踪节点、设定值监督器、基础控制器、巡检控制器、基础 bridge 和巡检 bridge。V2 继承路径、launch、passive YAML、IDL 另作参考；源码声明不是目标机有效配置。

消息是按 IDL 字段构造的 namespace，父类、时钟、发布器和连线是内存测试替身；正向 PID/MPC 内核未执行，25% 是声明的正向测试输入。负向保持分支调用原零指令发布方法。bridge 父类发送/keepalive 和 guard 刷新替身另在合同列明；没有实际传输、进程调度、执行器或停机试验。

每条件 321 点，步长 10 ms，脚本坐标 0–3.2 s；1–2.7 s 为 170 点条件窗口，包含未注入故障的新鲜基线。ROS/time.time 原点 1000 s、monotonic 原点 50 s，不是实测同步。旧输入的 50 Hz 字段仅保留原名义值，不把 10 ms 消息到达当成信号处理采样率。源码浮点秒运算可使边界落在相邻观察点，不报告为真实响应时延。

15 个条件涵盖新鲜基线、冻结磁/导航/候选消息头、未接源时间门、控制器源时间门、监督器/控制器停止输出、忽略保持仍新发正向输入、未来/零磁时间戳、无效协方差、预算锁存、旧测量重打消息头、原采样时刻未知。独立合成采样标注从未传给运行方法；不把它当独立实物真值。

## 字段与完整性

`scope.json` 固定全部条件和 19 份原源码 SHA。`original_sources/` 保存全文，`tooling_snapshot/` 保存执行时工具。`raw/*.jsonl` 是原始生成的逻辑消息/API 观察，不是传感器或原生 ROS 序列化字节；`.contract.json` 保存完整选定 AST、参数、时钟、方法与替身清单。纳秒用十进制字符串；无效协方差的原浮点位保留为 IEEE-754 hex。

每点记录输入消息头、独立合成采样标注、接收脚本坐标、旧算法输入时刻、监督器原因/交付、控制器问题/原零发布分支、纯 guard 许可、桥接原因、仲裁源、命令有效性和所选名义百分比。`physical_feedback=null`；不得升级 REAL 或物理结果。

`raw_manifest.json` 与根校验表锁定原件，分析、图、报告按 revision 各自封口并绑定原 manifest。复用先检查封口、完整 raw 清单及分析；缺点、改源、额外 raw 或篡改派生均拒绝。所有首次零选择等统计只是未登记的审计描述，**不重新定义 AE-S3-02-M01–M06**。

## 结论与目标端接手

旧磁回调没有保留源 header，输入构建将当前 ROS 时刻赋给算法输入；同时，巡检 V2 的监督器与后续门禁可以独立识别保留旧消息头的输入。不能由旧纯 guard 反例推定整条部署链失效。反过来，测量重打新消息头与新鲜基线在运行方法看来不可区分，原采样未知也不会自动变为已知新鲜。

纯 guard 仍允许时，下游可以拒绝命令；不能把二者合称 guard 撤权。零选择也不等于实体停稳。先核现有有效启动参数与接线、设备 boot/序号和源时刻、源/接收 clock 映射及误差、同次命令接纳与独立动作反馈，再独立评审保护修复；本工具不改变生产参数、许可或故障注入流程。

图使用统一中文样式，PDF 与 600 dpi PNG 双份输出，保留 SYNTHETIC、脚本网格和无物理反馈标记。它们是未登记诊断图；自动边界检查、实际看图、人工发布和论文页审查分别记录，后两者仍 NOT_RUN。实际验收路径和测试结果见根 OUTPUT 的 G003 续接段。
