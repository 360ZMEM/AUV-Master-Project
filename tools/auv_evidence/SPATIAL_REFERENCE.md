# AE-S4-03：空间独立参考与原点比较

本入口扩展 [平面评估](EXTERNAL_REFERENCE.md)，不改变旧default/八个平面场景及M01–M07定义。`spatial_*`才使用schema/adapter=`spatial_independent_reference_v1`，scope=`SPATIAL_BODY_ORIGIN_ENU_POSITION_AND_ATTITUDE`。只读规范文件与SYNTHETIC夹具，不连接定位装置、ROS或艇网，不改变控制或标定配置。当前真实装置、外参、时钟与现场精度NOT_RUN，field_release_authorized=false。

```bash
export PYTHONUTF8=1 PYTHONIOENCODING=utf-8 MPLBACKEND=Agg
python -X utf8 tools/auv_evidence/ae.py fixture --id AE-S4-03 --scenario spatial_default --seed 42
# 使用真实输出的run_id
python -X utf8 tools/auv_evidence/ae.py analyze --run RUN_ID
python -X utf8 tools/auv_evidence/ae.py plot --run RUN_ID --figure AE-S4-03-F01
python -X utf8 tools/auv_evidence/ae.py plot --run RUN_ID --figure AE-S4-03-F02
python -X utf8 tools/auv_evidence/ae.py report --run RUN_ID
python -X utf8 -m pytest -q tools/auv_evidence/tests/test_spatial_reference.py tools/auv_evidence/tests/test_external_reference.py
```

分析、图与报告只追加revision，不重写raw。现阶段实际验收进度以永久OUTPUT、命令收据和XML为准；命令存在不等于验收通过。夹具不是外部装置测量，新增数值场景不增加物理重复。

## 坐标、矩阵与标定

所有向量用列向量。导航N是ENU，位置为body原点的东/北/上向m；上向坐标不等于已核水面基准下的水深。body B显式为BODY_FLU。参考装置的局部系L和传感器系S必须有冻结身份。

- `world_from_reference_R`是R_NL：L→N。
- 每行`reference_R_ls`是R_LS：S→L，为独立参考测到的传感器姿态。
- `sensor_from_body_R`是R_SB：B→S，和既有SensorExtrinsics.rotation_b_to_s同向。
- `translation_m`为L原点在N中的三维平移，`lever_body_m`为从body原点到参考传感器原点、在B表达的向量。

独立body姿态R_NB=R_NL R_LS R_SB；p_NB=R_NL p_LS+translation−R_NB lever。杆臂位移实际调用原`common/sensor_extrinsics.py::base_position_to_sensor_world`，传入独立参考姿态；被评导航姿态只参与误差，不用于修正参考。原函数及调用模块随run/派生胶囊冻结。

矩阵须是有限3×3数字列表，拒绝bool、反射、缩放、缺维和非正交；正交与det=1的数值容差均为1e-9。不归一化、不投影到SO(3)，也不从待评轨迹拟合旋转/平移/比例/时延。profile冻结from_frame、to_frame=ENU、sensor_frame、navigation_origin_id与body_frame；每行对应frame/origin身份须匹配。NED、FRD、经纬度或四元数必须先有独立来源的显式适配，不能换标签或猜顺序。

transform的id/provenance_id/verified和SEPARATE_CALIBRATION、与完整评价窗口严格不重叠的标定窗口复用原门槛。verified布尔值不证明装置或标定真实性；真实补采须保留原校准记录与独立复核。

## 字段与按量资格

每行保留core.COMMON及原生钟、原件指针和全部缺测；完整字段/单位字典为spatial_reference.FIELDS。主要输入为nav_east/north/up、nav_R_nb（B→N）、nav_valid（位置）、nav_orientation_valid；reference_x/y/z、reference_R_ls、reference_valid/quality、reference_covariance_local_m2、reference_position_bound_m、reference_orientation_bound_rad和明确来源/独立性。

共同来源、frame、时钟、参考姿态或角度界无效时撤回相应共同参考。位置还要求有效三维位置、位置界和协方差；姿态还要求有效导航姿态。位置/协方差缺失不会删除已独立合格的姿态，导航姿态缺失不会删除合格的位置。`eligible`表示位置资格；`orientation_eligible`和`heading_eligible`分别记录姿态和航向资格，三组排除原因分列。

参考不能参与被评导航、与nav_source_id同源，或以数值标定冒充REAL。混session/source/host/boot/map/origin身份拒绝聚合；重复或未登记sample_id、变更网格时间拒绝分析。无整条导航记录的计划点作为PLANNED_GRID_NOT_OBSERVATION占位，缺源指针，不造新测量；全计划和评价窗口仍在分母。位置有效邻接间隔、姿态和航向各自的有效邻接时长分别统计，不跨丢失或超长间隔。

参考和导航原生ns必须整数/十进制字符串。复用clocks.apply_map，只在冻结同clock/boot、实际标定观察区间内映射；先整数epoch相减再转相对秒。浮点epoch、映射外推、坐标/原生时刻不符、低报映射误差界或过大关联间隔均撤回资格。不按曲线相似性推测同步，不做时间插值。

## 协方差、比较界与航向可观测性

C_L是参考传感器位置的3×3协方差m²，须精确对称、对角非负，特征值不得低于−1e-12×max(1,max diagonal)，保留原矩阵，不做投影或拟合。该容差仅处理浮点判别；不赋予概率置信度。输出C_N=R_NL C_L R_NL^T仍只是传感器位置协方差，不是加入杆臂、姿态、标定后的完整body协方差，更不是估计器置信区间。

令dt=|t_ref_mapped−t_nav|+clock_bound；a=min(pi,ref_orientation_bound+calibration_orientation_bound+angular_rate_bound×dt)。姿态比较界为a。位置比较界为ref_position_bound+calibration_position_bound+lever_bound+2|lever|sin(a/2)+speed_bound×dt。标定位置界须覆盖整个评价几何范围内刚体坐标变换误差；姿态界涵盖R_NL与R_SB标定总角误差；lever_bound涵盖安装杆臂L2误差。传感器界、声明最大线/角速度、空间范围与时间映射均需有实际来源。不把厂商1σ直接当保证界，不声称覆盖概率或现场合格。

姿态误差为SO(3)相对旋转的主夹角[0,pi]，用atan2保留近零/近pi数值稳定性。ENU yaw是body前向轴在水平面的atan2；投影小于冻结minimum_yaw_projection时无可评价航向。若参考前向水平长度q，向量偏移上界e=2sin(a/2)，仅e<q时可给出yaw界asin(e/q)，并须不超过冻结maximum_heading_bound_rad。否则航向为null；位置和SO(3)姿态可以继续有效。yaw界在图中画±，是参考比较界，不是允许控制误差。未使用被评估器的不确定度证明参考正确。

## 指标与制品

| ID | 定义 |
| --- | --- |
| M01/M02 | 位置合格点/全部计划点；相邻合格位置时长/完整窗口 |
| M03/M04/M05 | 保留水平RMSE、条件wrapped yaw RMSE、最大水平误差；航向有独立资格分母 |
| M06/M07 | 最大声明位置/yaw比较界；三维位置界也是水平误差的保守参考界 |
| M08/M09/M10 | 三维位置RMSE、垂向RMSE、最大三维位置误差，m |
| M11/M12 | SO(3)姿态RMSE与最大声明姿态比较界，rad |
| M13/M14 | 航向/姿态合格点数除全部计划点数 |
| M15/M16 | 航向/姿态有效邻接时长除完整窗口时长 |

误差按相应有效点等权，非时间加权；分母、排除原因和全计划同时公布。没有相应量的有效参考时误差与界null+reason，覆盖率0；物理零值不当缺测。derived的reference_summary.json、planned_samples.json、normalized与association保存可追溯结果。

F01是ENU水平原点轨迹与上向时间线；F02是三维误差、完整姿态误差、条件航向误差及三组计划有效性。采用中文统一样式、PDF与600dpi PNG、源码/样式副本和逐曲线字段sidecar，保持缺口，不把未定义航向画0。实际导出物、人工出版和论文页复核分开；不自动写入论文/PPT。

F01导航曲线独立检查nav_valid、有限三维坐标、明确来源、ENU原点/BODY_FLU、导航原生clock/boot和原生整数时刻到评价坐标的对应。无效计划点以NaN断开，不跨过中间坏点连线；不借用参考有效性隐藏仍有效的导航位置，也不因缺导航姿态而删位置。接收COMMON钟/boot不能补导航身份。绘图从保留输入重新检查，历史normalized不需要补写新资格标记；缺原生绑定的旧空间原型仍拒绝按当前合同绘图。sidecar保存逐计划点的导航绘图排除原因及其输入字段。F02不可评价注释放在数据轴外，保留仍成立的独立参考界，避免文字压线。

单独引用F02时图题需注明具体场景，并解释有效性面板：圆点为有效计划点，叉号为无效点，短横线为相邻有效区间。机器导出及Agent看图不能替代最终人工出版和论文物理页复核。

14个spatial_*夹具覆盖倾斜/非零三维外参、空参考、掉线、未核杆臂、同源、评价段拟合、未知钟、整条缺失、仅位置或仅姿态、竖直、坏旋转、坏协方差和映射外。default手算参考body=(i,.5i,−2−.2i)m，估计偏置(.3,.4,−.2)m，水平RMSE=.5m、垂向RMSE=.2m、三维RMSE=sqrt(.29)m，SO(3)/条件yaw误差=.02rad；这些是数值合同，不是装置精度。

真实补采先保留装置/固件/原件、独立性、传感器位置与姿态质量/界的含义、协方差、原生钟/boot与标定配对，明确ENU原点/轴、BODY_FLU、S/L身份和不接触评价段的外参/杆臂标定。不强制新增设备；未知源或未核参数保持HANDOFF，不自动启动采集或现场动作。


## 验收与复用入口

```bash
python -X utf8 tools/auv_evidence/run_spatial_reference_acceptance.py --phase workflows
python -X utf8 tools/auv_evidence/run_spatial_reference_acceptance.py --phase regression --reuse WORKFLOWS_DIR
```

workflows实际创建全部14种SYNTHETIC场景，每例执行独立CLI分析和完整run，验证重复派生一致、两图和双报告；同时只追加已有平面run分析并核原指标/原件不变。regression复用已封口原件，不重新生成raw，保存完整工具包pytest/XML、命令/PID/退出、源码与保护清单。所有阶段都以实际终态为准，中断/失败不改写PASS；目标平台、真实参考与现场结论均另列。

registry的scope_variants登记空间FIELDS/公式/renderer，metric_ids追加M08–M16，旧平面field_contract/公式、原F01/F02与其他卡不覆盖。freeze_contracts保留该变种；共享文件系统拒绝原子替换时应先保存原件/新提案并核并行变化，不强制替换或改其他会话配置。association.csv分别保留reference_association（位置）、reference_orientation_association、reference_heading_association及三组排除原因。


## 原生时钟身份补充（2026-11-11）

`native_clock_binding_version=1`要求profile显式给出navigation_native_clock_id/navigation_native_boot_id；每行同名字段必须匹配。reference_clock_map的clock_id/boot_id是参考原生源，reference_clock_id/reference_boot_id必须指向已声明的导航原生钟/boot；四个身份都不能为空或UNKNOWN/UNVERIFIED/None等占位。共享clocks.apply_map拒绝相等的未知源身份，旧平面与媒体调用同样适用，不只在空间调用点挡住。

core.COMMON的host_id/boot_id/clock_id与receive_*属于接收记录角色；不是导航原生身份，也不自动等于评价域。navigation_clock_id/reference_mapped_clock_id指冻结的规范评价域，navigation_origin_ns在已绑定导航原生域中定义相对显示坐标。原生身份、映射目标、规范坐标、接收域分别保留，不用接收boot补导航boot，不从未标明角色的clock_id猜测跨钟关系。

修复前的工作流已主动中断并保留原日志/源胶囊及两份原型run；它们没有本补充要求的导航原生绑定，不升级为当前合同验收。已保存的原件不重写，新的合成合同数据须明确给出字段。中断不是pytest失败或完整14场景PASS，具体终态见永久OUTPUT。
