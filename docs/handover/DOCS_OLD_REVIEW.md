# `docs_old/` 逐文件核查与删除记录

> 2026-11-03。本记录只评价旧文档能否继续作为**当前事实或操作入口**，不宣称所有历史想法都已合并。核查了本地 32 份 Markdown、6 个 `.gitkeep`，并与当前 `docs/`、代码及测试入口按主题对照。旧树与 Git 中 `docs_new/` 的逐文件哈希关系见 [比较快照](DOCS_OLD_COMPARISON.json)：19 份字节相同、13 份仅换行不同，无本地独有正文。删除本地镜像后，旧版仍可用 `git show 929c68a:docs_new/相对路径` 取回；`docs_old/` 路径替换为 `docs_new/` 即可。

| 旧文件（相对 `docs_old/`） | 核查结论与当前入口 |
| --- | --- |
| `01_getting_started/01_project_intro.md` | 介绍性概览；当前 [README](../../README.md)、[架构](../internals/01_architecture.md) 更适合入口。 |
| `01_getting_started/02_quick_install.md` | 有效的依赖线索已筛入[安装页](../user-guide/00_install.md)；旧全局 pip、安装脚本和旧机器路径不沿用。 |
| `01_getting_started/03_first_run.md` | 启动组合属旧版本；用[首次运行](../user-guide/01_quick_start.md)和当前脚本。 |
| `01_getting_started/04_faq.md` | 故障问答含过时安装命令；以[安装页](../user-guide/00_install.md)、模块 README 和实际错误为准。 |
| `02_architecture/01_system_architecture.md` | 旧模块拓扑；以[架构](../internals/01_architecture.md)、[ROS 栈](../internals/06_ros2_stack.md)与代码为准。 |
| `02_architecture/02_pvs_architecture.md` | PVS 概念仍可作历史参考；当前[PVS 后端](../internals/02_pvs_backend.md)和仿真代码是入口。 |
| `03_core_concepts/03_message_contract.md` | 协议字段与 Topic 必须按当前代码核对；见[二进制协议](../internals/05_binary_protocol.md)、`common/protocol.py`。 |
| `03_core_concepts/04_mock_amd.md` | Mock 设计的历史说明；当前[Mock AMD](../internals/03_mock_amd.md)及实现是入口，真实硬件差异待实证。 |
| `04_development/03_modification_guide.md` | 通用开发建议；当前模块 README、测试和根 `AGENTS.md` 优先。 |
| `04_development/04_testing_guide.md` | 旧测试清单与命令可能失效；按当前 `tests/`、模块测试及 README 执行。 |
| `05_operations/01_mode_switching.md` | 旧模式切换命令；按[首次运行](../user-guide/01_quick_start.md)及当前配置核对。 |
| `05_operations/02_control_debugging.md` | 诊断思路可参考，话题/参数需按实际实现核对；见[控制器](../internals/08_controllers.md)。 |
| `05_operations/05_log_analysis.md` | 日志说明有历史价值；现行[rosbag 分析](../user-guide/04_rosbag_analysis.md)及实际 bag 元数据优先。 |
| `05_operations/06_protocol_logging_examples.md` | 旧配置与示例需核对；协议调试以 `common/protocol_debug.py`、当前配置为准。 |
| `05_operations/07_raw_format_guide.md` | 旧嗅探器输出格式指南；现行脚本和 `common/protocol_debug.py` 为准。 |
| `05_operations/08_mock_amd_guide.md` | 旧启动和配置说明；见[Mock AMD](../internals/03_mock_amd.md)、当前脚本。 |
| `05_operations/09_mock_amd_protocol.md` | 历史协议细节；按 `common/protocol.py`、[协议文档](../internals/05_binary_protocol.md)及对应测试复核。 |
| `06_reference/02_configuration_reference.md` | 旧配置快照；当前[配置速查](../user-guide/09_config_reference.md)及 `config/` 是入口。 |
| `06_reference/03_command_reference.md` | 旧命令快照；当前 [README](../../README.md)、[首次运行](../user-guide/01_quick_start.md)和实际脚本是入口。 |
| `06_reference/04_legacy_docs.md` | 只记录旧导航，且指向多个缺失文件；无现行入口用途。 |
| `06_reference/05_protocol_parameters_usage.md` | Para1/2 编码线索在 `common/protocol.py` 中可核；但旧表称 Para11 “预留”，当前代码已用作地形坡度，不能作为完整占用表。 |
| `07_development/01_coordinate_polarity_truth_table.md` | 极性/实艇偏转未经同版硬件验证；其“正 pitch 下俯”还与旧 `pid_tuning_guide.md` 的“正 pitch 上仰”冲突。保留 Git 历史供核查，不迁为事实。 |
| `07_development/02_hal_calibration_sop.md` | 提供标定构想，但包含无同次证据的实艇典型值和直接推力命令；现场操作以[实物部署](../real_deployment/INDEX.md)及独立授权验收为准。 |
| `07_development/03_dynamics_and_trim.md` | 配平模型和调参建议属设计/仿真假设；当前参数见 `config/`，实艇数值需现场测量。 |
| `07_development/04_perception_integrity.md` | 杆臂与滤波思路可作研究线索；当前[磁探测杆臂标定](../internals/13_mag_lever_arm_calibration.md)、[ES-EKF](../internals/09_es_ekf.md)及数据证据为准。 |
| `07_development/05_arbiter_and_guard.md` | 仲裁/失鲜设计需按现行[仲裁](../internals/07_arbiter.md)、[实物安全验收](SAFETY_ACCEPTANCE.md)与测试复核。 |
| `07_development/06_field_debugging_toolkit.md` | 含未证实可用的 lifecycle、EKF reset、在线调参及执行器命令；不能当现场 SOP，改用[实物部署](../real_deployment/INDEX.md)。 |
| `QUICK_REFERENCE.md` | 汇总旧启动命令；当前[首次运行](../user-guide/01_quick_start.md)替代。 |
| `README.md` | 旧目录导航，含缺失目标；由[文档总入口](../INDEX.md)替代。 |
| `casadi_install_guide.md` | 可选 MPC 包的历史安装提示；当前[安装页](../user-guide/00_install.md)列为可选，按实际模块需要安装。 |
| `mpc_implementation_guide.md` | 2026-05 设计/调优记录，自己标注“骨架完成，待调优”；当前[控制器](../internals/08_controllers.md)、[基准](../user-guide/05_benchmarks.md)和同版代码/证据优先。 |
| `pid_tuning_guide.md` | 旧 PVS 推导和调参经验可从 Git 查回；与旧极性表的 pitch 定义冲突，数值不可直接套用。当前[控制器](../internals/08_controllers.md)与实验记录优先。 |

结论：旧树没有本地独有正文；其有用部分是历史设计线索，不具备替代当前文档、代码和同版证据的资格。安装知识已迁移，其他内容在需要时从 Git 按文件恢复并重新核验。删除的是被忽略的本地镜像；`docs_new/` 的 38 个既有工作区删除标记与其他会话改动不在本次操作范围。
