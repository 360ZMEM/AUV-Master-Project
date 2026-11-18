# 待填写：实物记录会话

本模板只登记事实。默认状态NOT_RUN，field_release_authorized=false；所有空格/方括号均待人工填写，不是设备动作授权。

| 项目 | 实际记录 |
|---|---|
| 实验/图/指标/gap ID | [例如AE-S3-02 / F01 / M01–M06 / G002；按本次真实范围填写] |
| 日期/地点/负责人/独立复核人 | 待填写 |
| run_id / session_id / canonical采集ID | 待填写；由工具生成/绑定，不复用别人的物理试次身份 |
| 工作状态 | NOT_RUN |
| 来源类型与见证 | UNVERIFIED；有真实原件及来源证明后才登记对应类型 |
| 设备/载板/固件/软件版本及哈希 | UNVERIFIED |
| profile文件/哈希、有效launch/参数 | UNVERIFIED |
| 只读文件/分流路径与接口占用 | UNVERIFIED；不得抢绑生产端口 |
| host_id / boot_id / clock_id | UNVERIFIED |
| 原生sequence、stamp角色、接收单调/UTC | UNVERIFIED；未记录则null+reason |
| clock映射、有效区间和误差来源 | UNVERIFIED |
| 原单位、测点/方向、坐标/原点、转换依据 | UNVERIFIED |
| 标定/量程/频响/温度测点及证据 | UNVERIFIED |
| 预声明工况、窗口、采样计划及总分母 | UNVERIFIED |
| 独立参考/独立动作反馈与误差 | UNVERIFIED；缺失则对应指标不可评价 |
| 原始文件路径/SHA、原始offset | 待填；不可覆盖/删除原始失败证据 |
| 异常、失败、中止、缺测、重启、干预 | 待填；不能只保留成功段 |
| 现场批准范围/文件引用 | 未提供；本模板不批准任何动作 |
| 实体急停/隔离/介质/回收方案的现场核验引用 | 未提供；不能由软件状态代替 |
| 结果与允许结论 | NOT_EVALUABLE，等待原件/分析/独立复核 |

## 文件清单与同次引用

| 文件 | SHA-256 | 来源/设备 | session | clock/boot | 独立性/限制 |
|---|---|---|---|---|---|
| 待填 | 待填 | UNVERIFIED | 待填 | UNVERIFIED | UNVERIFIED |

## 实际命令与退出

只填写已执行的命令、时间、退出码、日志和新revision。保留失败/中断，不把计划命令当作完成。

## 缺口与独立复核

| gap | 当前状态 | 新原件/证据 | 人工复核结论 | 下一最小补采 |
|---|---|---|---|---|
| AE-S3-02-G003 | OPEN | 未提供 | 未复核 | 源采样/sequence与有效部署传播 |
| AE-S3-02-G002 | OPEN | 未提供 | 未复核 | 同次独立动作反馈与clock/误差 |
| AE-S3-04-G001 | HANDOFF | 未提供 | 未复核 | Jetson实际profile/测点/生命周期/开销 |

只保留本次实际相关行；删除无关行不能代表关闭缺口。填完后附完整原件、命令、图表、metrics、分母/缺测和复核引用，再交现场负责人判断。
