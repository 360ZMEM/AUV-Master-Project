# 2026-10-24 题名同步与正文单文件交付

## 当前题名和入口

论文题名统一为《面向海上风电海缆自主巡检的AUV 多源异构感知与控制平台研究》。题名文字和 PDF 元数据不变；封面在当前 ThuThesis 26 bp 字号下按下列三行排版。英文题名已按新中文题名同步翻译，正式提交前仍需作者及学院核定英文措辞。

```text
面向海上风电海缆自主巡检的
AUV多源异构感知
与控制平台研究
```

两行候选「面向海上风电海缆自主巡检的／AUV多源异构感知与控制平台研究」已用中期 school 版实际试编：末字“究”被自动挤成独立一行。最终采用用户给出的三行备选方案，保持上游模板的字号与页边距。`auvsetup.tex` 服务主论文分章及单文件，`middle/setup.tex` 服务中期 main、school 及单文件，`thusetup.tex` 中的 AUV 示例题名也按同一断行更新。

| 文稿 | 分章入口 | 正文单文件入口 | 编译命令 | PDF |
| --- | --- | --- | --- | --- |
| 主论文 | `thuthesis/auv-thesis.tex` | `thuthesis/auv-thesis-single.tex` | `make auv-thesis-single` | `thuthesis/build/auv-thesis-single/auv-thesis-single.pdf` |
| 中期报告 school 口径 | `thuthesis/auv-middle-defense.tex` | `thuthesis/auv-middle-defense-single.tex` | `make auv-middle-defense-single` | `thuthesis/build/middle-school-single/auv-middle-defense-single.pdf` |

两份单文件均有完整的 `\documentclass`、导言区、正文、参考文献和 `\end{document}`，可在本仓库的 `thuthesis/` 构建环境中独立作为入口编译。主论文将摘要、符号表、六章及附录 A 合入单文件；封面设定、致谢和共同 Bib 仍复用外部文件。中期报告将前言、六章和补充更新合入单文件；封面设定、学院格式差分和共同 Bib 仍复用外部文件。正文中的图像仍按原相对路径引用。单文件是可直接编辑的副本，`make *-single` **不会**重新生成并覆盖编辑内容；分章稿仍是论文主线权威正文。

首次生成命令为 `python3 tools/generate_single_tex.py thesis --write`、`python3 tools/generate_single_tex.py middle --write`。未编辑单文件时，可用同脚本的 `--check` 验证与当前分章源一致；分章稿后续改动不会自动进入单文件。需要人工审阅差异后才用 `--force` 刷新，否则会覆盖单文件编辑。

## 全仓题名排查边界

本次同时扫描了仓库中的文本、PDF 提取内容和 PPTX/DOCX 的 Office XML。当前 TeX 封面、PDF 元数据、中期报告入口、Beamer 入口及可共享 PPT 的封面均已同步。V4.7 可共享 PPT 是原冻结演示文件的题名副本，未把历史研究结论改写成新实验。

旧题名仍可能出现在带日期的旧版 PPT、冻结 PDF、实验审计 JSON、OCR/文本抽取、备份包、历史截图和私有专利草稿中。这些内容记录过去状态或涉及其他会话、私有材料，保留原始值以维持证据可追溯性；它们不是当前题名入口。旧版 PPT 和 PDF 不应直接作为新答辩封面。后续新建文稿应使用本页的当前题名。

## 构建验收

- `make auv-thesis` 与 `make auv-thesis-single`：均成功，均 180 页；提取文本仅有一处自动换行差异，字词内容一致。
- `make auv-middle-defense` 与 `make auv-middle-defense-single`：均成功，均 38 页；`pdftotext -layout` 提取文本逐字一致。
- `make auv-middle-defense-main`：成功，38 页。单文件中期入口固定 school 口径，以便与默认 `make auv-middle-defense` 比较。
- `python3 tools/generate_single_tex.py thesis --check` 和 `middle --check`：初次生成后均通过。
- V4.7 题名同步 PPTX 通过 Office ZIP 完整性检查；LibreOffice 可打开并导出 23 页 PDF，已查看封面，无文字重叠。原 V4.7 冻结文件未改动。
- Beamer 新题名由 `latexmk -xelatex` 直接编译成 20 页 PDF，已查看封面。`make -C thubeamer-1.2 defense` 的书目同步前置检查因既有 `thuthesis/ref/auv-references.bib` 与 Beamer 副本哈希不一致而失败；本次未擅自改动共同书目，故标准 Beamer target 尚未通过。
- PDF 与可共享 PPTX 经 Git LFS 管理；日志和构建缓存不作为正式交付。

PDF 构建与自动抽取核对并不等于学院终稿人工审查；正式提交前仍须检查封面排版、英文题名及使用的答辩版本。
