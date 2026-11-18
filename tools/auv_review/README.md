# S0–S6 阅读包生成工具

把已有 AUV-EVID-S0S6 交付整理为精简台账、功能说明、资产 Markdown/PDF、完整版本索引和实物交接单。它不运行仿真/pytest，不采集设备，不调用report/sync_ledgers，不修改原始PLAN/OUTPUT或运行代码。

## 输入与边界

- 固定软件交付快照：`artifacts/auv-evidence/checkpoints/offline-software-delivery__20261111T150831805352Z__37cf0676575a`，完整工具测试932项。
- 读取当前registry、已有run与已封口图表；原两账SHA和运行源码必须仍与该快照一致，否则拒绝生成。
- 正文选择31项完整代表、43个F与16个T，以及指定反例/G003补充图。PARTIAL保持PARTIAL；完整历史索引保留失败/未封口状态，不自动评为可用。
- 所选PNG/已有SVG/PDF、表/sidecar/指标按字节复制并重新核SHA。全版本索引的摘要来自原封口，不声称本次重核全部raw。
- 预览表对字段/状态作中文释义，长值截短、长小数按6位有效数字显示；CSV/JSON原件不改，读数/计算必须回到原件。
- 日期按Asia/Shanghai生成；本次验收仍标2026-11-11，整理日期独立显示。PDF创建时间固定于文档输入manifest，便于同输入重建。

本工具是这次冻结交付的编译器，不是实时实验面板。实物或其他新运行更新原始台账/源码后，先建立新验收与检查点，再审核更新本工具的基线、来源判断与描述；不要绕过SHA检查把旧文案套在新结果上。

## 本机可用工具

已有Python 3.10环境及Pillow、Pandoc、XeLaTeX、Poppler。TeX使用ctexart和已安装的Noto Serif/Sans CJK，正文缺字会使构建失败。脚本精确处理Pandoc2.9把zh-CN映射为空polyglossia语言的兼容问题，中文排版仍由ctexart/xeCJK完成；不改系统TeX。

```bash
# 在仓库根；下面输出路径和缓存目录都必须是新的：
python tools/auv_review/build_review.py \
  --output artifacts/auv-evidence/document_review/NEW_BUILD/delivery
python tools/auv_review/compile_pdf.py \
  artifacts/auv-evidence/document_review/NEW_BUILD/delivery \
  --build-dir artifacts/auv-evidence/document_review/NEW_BUILD/pdf-build
python tools/auv_review/validate_review.py \
  artifacts/auv-evidence/document_review/NEW_BUILD/delivery \
  --output artifacts/auv-evidence/document_review/NEW_BUILD/validation.json
```

图表目录复制至`docs/auv-evidence-review/`后，相对链接按该发布位置解释。生成阶段的`--output`必须位于`artifacts/auv-evidence/document_review/`，不覆盖旧构建。发布前实际打开最终PDF和高风险页，核对目录、表格、字体、图像/来源标识；已有发布目录先比对，不自动覆盖人工修改。

`BUILD_MANIFEST.json`是文档输入/复制清单，`PDF_BUILD.json`是构建/文本核验；人工/代理实际PDF看图另存`VISUAL_REVIEW.json`。这些文档记录不是新的实物验收。PDF与原图复制物按仓库LFS规则处理；原始日志、render缓存与失败构建保留于本地artifacts。

`templates/*.md.in`是按发布目录解释相对链接的编译输入；生成后的`.md`才是阅读文档。输入模板也纳入生成器SHA清单。
