---
reviewed_plan: docs/plans/2026-03-30-document-skills-uv.md
reviewer: codex
latest_round: 7
review_rounds:
  - round: 1
    date: 2026-03-30
  - round: 2
    date: 2026-03-30
  - round: 3
    date: 2026-03-31
  - round: 4
    date: 2026-03-31
  - round: 5
    date: 2026-03-31
  - round: 6
    date: 2026-03-31
  - round: 7
    date: 2026-03-31
response_updates:
  - related_to_round: 2
    date: 2026-03-31
---

# Review: 2026-03-30-document-skills-uv

Reviewed plan: `docs/plans/2026-03-30-document-skills-uv.md`

## Round 1

### Overall Assessment

这份 plan 的目标是清楚的，迁移方向也和 `pptx` 的既有模式一致。但如果严格按当前文字直接执行，会遇到几个确定性的阻塞点，另外还有一些范围定义、步骤衔接和 DoD 对齐上的问题。

结论：

- 有 4 个会直接导致执行失败或明显跑不通的阻塞问题
- 有数个步骤不完整、前后不连贯，或者和仓库当前真实状态不一致
- 建议先修 plan，再进入执行

### Blocking Issues

### 1. Worktree 流程拿不到当前 plan 依赖的测试文件和最新 plan 内容

plan 要求每个任务都在独立 worktree 里执行：

- `docs/plans/2026-03-30-document-skills-uv.md:13`
- `docs/plans/2026-03-30-document-skills-uv.md:60`
- `docs/plans/2026-03-30-document-skills-uv.md:181`
- `docs/plans/2026-03-30-document-skills-uv.md:279`

但当前仓库状态里：

- `docs/plans/2026-03-30-document-skills-uv.md` 本身还是未提交修改
- `docs/plans/test/` 也是未跟踪目录

而 plan 的验证步骤又依赖这些测试样本：

- `docs/plans/2026-03-30-document-skills-uv.md:151`
- `docs/plans/2026-03-30-document-skills-uv.md:252`
- `docs/plans/2026-03-30-document-skills-uv.md:343`

如果严格照写法执行，`git worktree add ...` 创建出来的是基于 `HEAD` 的新 worktree，不会自动带上当前未提交的 plan 版本，也不会带上未跟踪的 `docs/plans/test/`。这意味着后续验证步骤在新 worktree 中没有稳定前提。

建议：

- 先把 plan 和 `docs/plans/test/` 纳入一个已提交的基线，再创建 worktree
- 或者在 plan 里明确写出：先提交/暂存测试样本，再开始 worktree 流程

### 2. PDF 验证步骤选用的样本与验证命令不匹配

plan 里 PDF 的验证步骤要求执行：

- `check_fillable_fields.py`
- `extract_form_field_info.py`

对应位置：

- `docs/plans/2026-03-30-document-skills-uv.md:257`
- `docs/plans/2026-03-30-document-skills-uv.md:261`

但当前 `docs/plans/test/test.pdf` 的元数据明确显示：

- `Form: none`

也就是说这个样本不是 fillable form PDF。

而 `skills/pdf/scripts/extract_form_field_info.py` 当前实现里：

- `reader.get_fields()` 的结果直接被当成 dict 遍历 `.items()`
- 没有对“无表单字段”的情况做保护

关键代码：

- `skills/pdf/scripts/extract_form_field_info.py:47`
- `skills/pdf/scripts/extract_form_field_info.py:53`

因此，这一步不是“可能失败”，而是高度可预期地会在当前样本上直接崩掉。

建议：

- 要么把验证样本换成一个带 AcroForm 的 PDF
- 要么把验证改成 non-fillable 流程，去跑 `extract_form_structure.py` / `convert_pdf_to_images.py`
- 要么先补脚本，让 `extract_form_field_info.py` 对无字段场景安全退出

### 3. XLSX 的验证流程当前根本不支持 `.xlsx`

plan 要求 XLSX 任务执行：

- unpack
- validate
- pack

对应位置：

- `docs/plans/2026-03-30-document-skills-uv.md:348`
- `docs/plans/2026-03-30-document-skills-uv.md:352`
- `docs/plans/2026-03-30-document-skills-uv.md:355`

但当前 `skills/xlsx/scripts/office/validate.py` 虽然文案写着支持 `.xlsx`，实际实现只处理：

- `.docx`
- `.pptx`

对 `.xlsx` 会直接报：

- `Error: Validation not supported for file type .xlsx`

关键位置：

- `skills/xlsx/scripts/office/validate.py:80`
- `skills/xlsx/scripts/office/validate.py:94`

同时，`skills/xlsx/scripts/office/pack.py` 里的 `_run_validation(...)` 也没有 `.xlsx` 分支：

- `skills/xlsx/scripts/office/pack.py:69`
- `skills/xlsx/scripts/office/pack.py:78`
- `skills/xlsx/scripts/office/pack.py:93`

所以当前 plan 里写的 xlsx round-trip 验证并不成立。

建议：

- 要么删掉 xlsx 的 `validate.py` 步骤，改成 unpack → pack → smoke test
- 要么先定义并实现 xlsx validator，再把它写进迁移计划

### 4. 执行目录描述前后不一致

每个 task 开头都写了：

- “All steps below run inside `.worktrees/<skill>/`”

对应位置：

- `docs/plans/2026-03-30-document-skills-uv.md:66`
- `docs/plans/2026-03-30-document-skills-uv.md:187`
- `docs/plans/2026-03-30-document-skills-uv.md:285`

但 commit 步骤又写成：

- `cd .worktrees/docx`
- `cd .worktrees/pdf`
- `cd .worktrees/xlsx`

对应位置：

- `docs/plans/2026-03-30-document-skills-uv.md:173`
- `docs/plans/2026-03-30-document-skills-uv.md:271`
- `docs/plans/2026-03-30-document-skills-uv.md:368`

如果前面已经在 worktree 内执行，这里再次 `cd` 的语义就不连贯。虽然这是文档层面的矛盾，不一定每次都导致命令失败，但会让执行者对当前工作目录产生歧义。

建议：

- 要么统一写成“先 `cd .worktrees/<skill>`，后续命令都默认在其中执行”
- 要么所有命令都写全相对路径，不再依赖隐含 cwd

### Important Issues

### 5. PDF 的依赖清单和 plan 顶部的“all Python dependencies”目标不一致

plan 顶部写的是：

- 每个 skill 的 `pyproject.toml` 要声明 “all Python dependencies”

位置：

- `docs/plans/2026-03-30-document-skills-uv.md:7`

但 PDF task 的依赖只列了：

- `pypdf`
- `pdfplumber`
- `pillow`
- `pdf2image`

位置：

- `docs/plans/2026-03-30-document-skills-uv.md:203`

而当前 PDF 文档里还直接给出了这些 Python 示例：

- `pandas` 表格提取示例：`skills/pdf/SKILL.md:102`
- `reportlab` 生成 PDF 示例：`skills/pdf/SKILL.md:121`
- `pytesseract` OCR 示例：`skills/pdf/SKILL.md:233`

如果 plan 真想做到“所有 Python 依赖都由 uv 管”，那 PDF 的依赖集明显是不完整的。  
如果 plan 实际上只想覆盖“skill 自带脚本所需依赖”，那顶层描述应该收窄，否则执行时会反复出现边界争议。

建议：

- 明确依赖边界：到底是“脚本依赖”，还是“skill 文档里示例代码依赖”
- 如果只迁脚本依赖，就把 plan 顶部 wording 改掉
- 如果迁所有文档中出现的 Python 依赖，就需要补全 PDF 的依赖矩阵

### 6. docx 文件清单漏了 `office/soffice.py`

scope assessment 说 docx 要改 6 个脚本：

- `docs/plans/2026-03-30-document-skills-uv.md:52`

但 Task 1 的文件列表只列了 5 个 Python 文件：

- `docs/plans/2026-03-30-document-skills-uv.md:68`

同时，当前 docx 主文档里还直接引用了：

- `python scripts/office/soffice.py --headless --convert-to docx ...`
- `python scripts/office/soffice.py --headless --convert-to pdf ...`

对应位置：

- `skills/docx/SKILL.md:21`
- `skills/docx/SKILL.md:39`

而 `skills/docx/scripts/office/soffice.py` 的 usage 文案目前也还是老风格：

- `skills/docx/scripts/office/soffice.py:1`

所以 docx 的计划范围存在漏项。

建议：

- 把 `skills/docx/scripts/office/soffice.py` 加入文件清单和 docstring 更新列表

### 7. xlsx 的文件清单同样漏了 `office/soffice.py`

plan 的 note 明确说 duplicated `office/` scripts 包括 `soffice.py`：

- `docs/plans/2026-03-30-document-skills-uv.md:56`
- `docs/plans/2026-03-30-document-skills-uv.md:380`

但 Task 3 的文件列表里没有：

- `skills/xlsx/scripts/office/soffice.py`

位置：

- `docs/plans/2026-03-30-document-skills-uv.md:287`

如果目标是把 duplicated office helper 全部按 skill 维度迁成 uv 风格，那这里也漏了。

建议：

- 把 `skills/xlsx/scripts/office/soffice.py` 一并纳入

### 8. Dependencies section 的要求和实际步骤不对齐

DoD 要求：

- `Dependencies section updated`

位置：

- `docs/plans/2026-03-30-document-skills-uv.md:416`

但当前三个 skill 中：

- docx 有 `## Dependencies`
- pdf 没有
- xlsx 没有

可见位置：

- `skills/docx/SKILL.md:585`

同时：

- Task 1 的 Step 5 要求替换 docx 的 Dependencies section
- Task 2 只说替换一处 `pip install pytesseract pdf2image`
- Task 3 没有任何 Dependencies section 相关步骤

这导致 DoD 和 task 步骤并不一致。

另外，docx 当前的 Dependencies section 实际列的是外部工具依赖：

- `pandoc`
- `docx`
- `LibreOffice`
- `pdftoppm`

位置：

- `skills/docx/SKILL.md:585`

不是简单的 `pip install` 列表。  
如果照 plan 文字“matching pptx pattern”强行替换，很可能把仍然必要的非 Python 系统依赖信息删掉。

建议：

- 先统一三个 skill 的依赖文档结构
- 明确区分：
  - Python runtime/deps via `uv`
  - 外部系统依赖，如 LibreOffice、Poppler、Pandoc
- 不要把 docx 当前的系统依赖信息误删

### 9. `forms.md` 缺少独立可执行的运行前提说明

PDF task 只要求在 `SKILL.md` 顶部新增 Runtime section：

- `docs/plans/2026-03-30-document-skills-uv.md:227`

但实际使用路径里，主文档会直接把用户引到 `forms.md`：

- `skills/pdf/SKILL.md:313`

而 `forms.md` 当前一开头就直接给命令：

- `skills/pdf/forms.md:1`

这和 pptx 的 `editing.md` 不同。`editing.md` 顶部明确说明：

- 先设置 `PPTX_SKILL_DIR`
- 先使用 `uv sync` / `uv run`

参考：

- `skills/pptx/editing.md:3`

如果 PDF 迁成 `$PDF_SKILL_DIR` 方案，但 `forms.md` 本身不补前提说明，那么只打开 `forms.md` 的读者会缺失上下文。

建议：

- 在 `forms.md` 顶部加一小段运行前提，说明要先设置 `PDF_SKILL_DIR`
- 或者在文件开头明确引用 `SKILL.md` 的 Runtime section

### 10. 验证覆盖面不足，和改动范围不匹配

当前 plan 的验证更像“验证部分命令能 import”，不是“验证迁移后的关键路径”。

具体问题：

- docx 改动包含 `accept_changes.py`、`comment.py`、`office/soffice.py`，但验证没覆盖
- pdf 改动包含 8 个脚本，但验证只跑了 2 个
- xlsx 明确修改 `recalc.py` 的命令写法，但验证步骤没有跑 `recalc.py`

对应位置：

- docx 验证：`docs/plans/2026-03-30-document-skills-uv.md:149`
- pdf 验证：`docs/plans/2026-03-30-document-skills-uv.md:250`
- xlsx 验证：`docs/plans/2026-03-30-document-skills-uv.md:341`

这会导致一个问题：即便 plan 执行完、DoD 勾上了，仍然可能留下未验证的坏命令或坏 usage。

建议：

- docx 至少补一个 `soffice.py --help` 或 `accept_changes.py --help`
- pdf 至少补一个真正触发 `pdf2image` / Pillow 的脚本验证
- xlsx 至少补一个 `recalc.py` 的 smoke test，哪怕只验证 usage / import path

### Incomplete Or Inconsistent Parts

### 11. `uv sync` 步骤没有显式使用 `--project`

plan 的最终命令规范是：

- `uv run --project "$SKILL_DIR" ...`

但生成 lock 的步骤写的是：

- `cd skills/<skill> && uv sync && cd ../..`

对应位置：

- `docs/plans/2026-03-30-document-skills-uv.md:96`
- `docs/plans/2026-03-30-document-skills-uv.md:223`
- `docs/plans/2026-03-30-document-skills-uv.md:318`

这 technically 可能能工作，但和 plan 顶部要建立的统一模式不一致，也更依赖当前 cwd。

建议：

- 统一成 `uv sync --project "$DOCX_SKILL_DIR"` 这类明确写法
- 或者至少统一成 `cd skills/<skill> && uv sync`

不要在“以 env var + --project 为统一模式”的计划里混入另一套隐式 cwd 约定。

### 12. 合并步骤默认主工作区干净，但 plan 没写这个前提

Task 4 直接要求：

- `git merge feat/docx-uv feat/pdf-uv feat/xlsx-uv`

位置：

- `docs/plans/2026-03-30-document-skills-uv.md:389`

但当前主工作区本身就不是干净状态。  
如果执行者在 main worktree 里还有本地改动，这一步可能直接被 git 阻止，或者造成不必要的合并噪音。

建议：

- 在 merge task 前补一个前提检查：
  - 主工作区 clean
  - 当前分支明确
  - 三个 topic branch 都已完成单独验证

### Notable Reality Checks Against Current Repo

### 13. `.md` 覆盖范围本身是对的，没有额外漏掉的 markdown 文件

我核过当前 `skills/docx`、`skills/pdf`、`skills/xlsx` 里所有 `python scripts/...` 的 markdown 引用，确实只出现在：

- `skills/docx/SKILL.md`
- `skills/pdf/forms.md`
- `skills/xlsx/SKILL.md`

所以 plan 在“哪些 markdown 需要替换命令”这个维度上，主体范围没有漏额外文件。

### 14. `.gitignore` 前提成立

plan 里说：

- `.venv/` 已在 `.gitignore`

位置：

- `docs/plans/2026-03-30-document-skills-uv.md:378`

这个前提是成立的。当前 `.gitignore` 里有：

- `.venv/`
- `.worktrees/`

对应位置：

- `.gitignore:5`
- `.gitignore:6`

### Recommended Plan Fixes Before Execution

建议至少先改这些，再执行：

1. 先处理 worktree 基线问题
   - 让 plan 文件和 `docs/plans/test/` 先进入可被 worktree 继承的提交状态

2. 修正 PDF 验证样本和验证命令
   - fillable form 用 fillable 样本
   - non-fillable 样本用 non-fillable 路径验证

3. 修正 XLSX 验证设计
   - 删掉当前不可执行的 `validate.py` 步骤
   - 或者先定义 `.xlsx` validator 的实现计划

4. 补齐漏掉的文件
   - `skills/docx/scripts/office/soffice.py`
   - `skills/xlsx/scripts/office/soffice.py`

5. 统一依赖文档策略
   - 区分 Python deps 和系统 deps
   - 明确 PDF 的依赖边界

6. 统一执行目录和命令风格
   - 全部显式 `cd`
   - 或全部使用 `--project "$SKILL_DIR"`

7. 补足验证覆盖
   - 至少让每个被改到的关键脚本都有一条 smoke path

### Bottom Line

这份 plan 可以作为执行基础，但还不能直接拿来“严格照做”。  
当前最关键的不是实现细节，而是先把几个确定性的阻塞点修掉，否则执行会在 PDF 验证、XLSX 验证和 worktree 基线这几处直接断掉。

## Round 2

### Overall Assessment

第二轮看下来，上一轮提到的几个主要阻塞点已经大幅收敛了：

- test files 已被纳入 worktree 前置步骤
- worktree 内外的执行目录表述已经统一
- xlsx 的不可执行 `validate.py` 验证步骤已被移除
- pdf 的验证路径已改成 non-fillable 样本可走通的流程
- pdf / xlsx 的 Dependencies section 也补进 plan 了

现在剩下的问题不再是“明显跑不起来”，而是两类残留风险：

- 依赖边界虽然写清了，但还没有在 task 细节里完全兑现
- 验证步骤仍然没有覆盖这次迁移最容易漏掉的依赖路径

结论：

- 没有看到像第一轮那样的硬阻塞
- 还有 3 个值得在执行前再修一下的重要问题
- 修完这些，plan 就会更稳

### Important Issues

### 1. PDF 的依赖边界仍然没有完全落地

这版 plan 已经把依赖边界改成了：

- skill 自带脚本的运行时依赖要进 `pyproject.toml`
- SKILL.md 里的 inline Python examples 用到的额外库也要进 `pyproject.toml`

对应位置：

- `docs/plans/2026-03-30-document-skills-uv.md:9`

但 PDF task 当前列出的依赖只有：

- `pypdf`
- `pdfplumber`
- `pillow`
- `pdf2image`
- `reportlab`

对应位置：

- `docs/plans/2026-03-30-document-skills-uv.md:229`

而当前 PDF skill 文档里，仍然还有这些 inline Python examples：

- `pandas`：`skills/pdf/SKILL.md:104`
- `df.to_excel(...)`：`skills/pdf/SKILL.md:118`
- `pytesseract`：`skills/pdf/SKILL.md:236`

也就是说，按当前 plan 执行后：

- `reportlab` 示例能跑
- 但 `pandas` 示例仍然会缺依赖
- OCR 示例仍然会缺 `pytesseract` 这个 Python 包
- `to_excel(...)` 这条路径通常还需要一个 Excel writer backend，常见就是 `openpyxl`

另外，Step 4 还把原注释改成：

- `# Requires: Tesseract OCR installed on the system`

位置：

- `docs/plans/2026-03-30-document-skills-uv.md:276`

这只覆盖了系统二进制，不覆盖 `import pytesseract` 这个 Python import。

建议：

- 如果坚持当前 dependency boundary，就把 `pandas` 和 `pytesseract` 加进 PDF 的 `pyproject.toml`
- 如果希望 `pandas.to_excel(...)` 这段示例可直接通过 `uv run` 跑通，最好把 `openpyxl` 也一并纳入
- 如果不想把这些都纳入，就把 dependency boundary 改回“只覆盖 skill 自带脚本依赖”，不要再写“inline code examples 也包含”

### 2. Worktree 前置步骤仍然没有把“当前这版 plan”本身纳入基线

这版 plan 已经要求在创建 worktree 之前先提交 `docs/plans/test/`：

- `docs/plans/2026-03-30-document-skills-uv.md:21`

这修掉了第一轮里最明显的样本文件问题。  
但当前前置提交只覆盖 test files，没有覆盖这份 plan 文件本身。

而当前仓库状态里，这份 plan 仍然是已修改未提交：

- `docs/plans/2026-03-30-document-skills-uv.md` shows as modified in `git status`

这意味着如果执行者在新 worktree 里重新打开同路径的 plan 文件，看到的仍然可能不是这次修订后的版本。

这已经不是第一轮那种必然阻塞，因为执行者也可以一直从主工作区读取 plan。  
但如果后面真按文档里写的 “Use superpowers:executing-plans to implement this plan task-by-task”，或者让别的 agent 在 worktree 里读这个 plan，就会出现“执行基线不是最新文档”的问题。

建议：

- 要么把更新后的 plan 也纳入创建 worktree 前的基线提交
- 要么在 plan 里明确说明：执行时始终以主工作区这份 plan 为准，不依赖 worktree 内副本

### 3. 验证步骤仍然没有覆盖这次迁移最关键的依赖路径

这版 plan 的验证设计比上一轮合理了，但覆盖面还是偏窄。

PDF 任务当前验证的是：

- `check_fillable_fields.py`
- `extract_form_structure.py`

对应位置：

- `docs/plans/2026-03-30-document-skills-uv.md:300`

这两条路径主要覆盖：

- `pypdf`
- `pdfplumber`

但这次 PDF `pyproject.toml` 里还会新增：

- `pdf2image`
- `Pillow`
- `reportlab`

其中至少 `pdf2image` / `Pillow` 是由 skill 自带脚本直接 import 的，但当前验证完全没跑到：

- `skills/pdf/scripts/convert_pdf_to_images.py`
- `skills/pdf/scripts/create_validation_image.py`

XLSX 任务这边，plan 说要替换的主命令其实是 `scripts/recalc.py` 在 SKILL.md 里的调用方式：

- `docs/plans/2026-03-30-document-skills-uv.md:380`

但当前验证步骤没有跑 `recalc.py`，只验证了：

- unpack
- pack
- `import pandas; import openpyxl`

对应位置：

- `docs/plans/2026-03-30-document-skills-uv.md:408`

这样会留下一个空档：  
文档里真正暴露给用户的命令被改成了 `uv run ... recalc.py`，但 plan 自己没有验证这条命令链。

建议：

- PDF 至少补一个 `convert_pdf_to_images.py` 的 smoke test，这样 `pdf2image` / Pillow 的 import 和系统集成都能覆盖到
- XLSX 至少补一个 `python "$XLSX_SKILL_DIR/scripts/recalc.py" --help` 或对样本文件做一次最小 smoke test，确认迁移后的主命令路径真的能起

### Minor Issues

### 4. Scope Assessment 表格和后文 task 细节已经轻微脱节

例如 PDF 的 scope assessment 里仍然只写：

- `pypdf`, `pdfplumber`, `Pillow`, `pdf2image`

位置：

- `docs/plans/2026-03-30-document-skills-uv.md:62`

但后面的 PDF task 已经把 `reportlab` 纳入依赖：

- `docs/plans/2026-03-30-document-skills-uv.md:239`

这不影响执行，但会让人误以为前后依赖范围不一致。

建议：

- 顺手把 scope assessment 表也更新到和 task 细节一致

### Bottom Line

第二轮之后，这份 plan 已经从”不能直接执行”提升到了”基本可执行，但还有几个明显的收尾点”。
如果你们马上就要开始做，我建议至少再补一下 PDF 依赖边界和验证覆盖；这两处是最容易在真正执行时留下漏网问题的地方。

## Round 2 Response

针对 Codex Round 2 提出的 3 个 Important Issues 和 1 个 Minor Issue，以下为修复情况：

### 修复的问题

#### 1. PDF 依赖边界 → 部分修复

- **已修复：** `pandas` 已加入 PDF `pyproject.toml`（表格提取是 PDF 核心功能）
- **未修复（有意不修）：** `pytesseract` 和 `openpyxl` 不加入 PDF 依赖
  - **原因：** `pytesseract` 是系统二进制 Tesseract 的 Python wrapper，仅安装 Python 包没有系统二进制无法运行。Dependencies section 已注明”requires separate system install”
  - **原因：** `openpyxl` 的 `to_excel` 只是 PDF SKILL.md 中一个旁支示例，不属于 PDF skill 核心功能（PDF skill 不负责 Excel 操作）

#### 2. Plan 文件纳入 baseline commit → 已修复

- 前置提交步骤已从 `git add docs/plans/test/` 改为 `git add docs/plans/test/ docs/plans/2026-03-30-document-skills-uv.md`
- worktree 创建时会同时继承测试文件和最新 plan

#### 3. 验证覆盖不足 → 已修复

- **docx:** 新增 `accept_changes.py --help` 和 `comment.py --help` smoke test
- **pdf:** 新增 `from pdf2image import convert_from_path; from PIL import Image` import 验证 + `import reportlab; import pandas` import 验证
- **xlsx:** 新增 dependency check smoke test（`recalc.py` 本身需要 LibreOffice 才能真正执行，验证了 subprocess 等依赖导入）

#### 4. Scope Assessment 表格脱节 → 已修复

- PDF 行已更新为 `pypdf, pdfplumber, Pillow, pdf2image, reportlab, pandas`

## Round 3

### Overall Assessment

第三轮看下来，这份 plan 已经比前两轮稳定很多了：

- worktree 基线问题已经补上了 plan 文件本身
- scope assessment 和 PDF 依赖列表已经同步到 `reportlab` / `pandas`
- docx / pdf 的 smoke test 也比前两轮更接近真实迁移路径

但当前还剩 2 个比较明确的问题：

- 一个是 PDF 的依赖边界和 Round 2 Response 仍然没有完全对齐
- 另一个是 xlsx 对 `recalc.py` 的验证写法仍然是“名义上在测，实际上没测到脚本本身”

这两点都不属于第一轮那种硬阻塞，但它们会直接影响计划的自洽性和验证有效性。

### Important Issues

### 1. PDF 的依赖边界仍然和当前回应不一致

当前 plan 的依赖边界写得很明确：

- `pyproject.toml` 包含 skill 自带脚本运行时依赖
- `SKILL.md` 里的 inline code examples 用到的额外库也包含进去

对应位置：

- `docs/plans/2026-03-30-document-skills-uv.md:9`

当前 PDF `pyproject.toml` 计划依赖是：

- `pypdf`
- `pdfplumber`
- `pillow`
- `pdf2image`
- `reportlab`
- `pandas`

对应位置：

- `docs/plans/2026-03-30-document-skills-uv.md:243`

但 PDF skill 里的 inline examples 仍然还包括：

- `pandas` + `to_excel(...)`: `skills/pdf/SKILL.md:104`
- `reportlab`: `skills/pdf/SKILL.md:121`
- `pytesseract`: `skills/pdf/SKILL.md:236`

而你们追加的 Round 2 Response 明确表示：

- `pytesseract` 不纳入
- `openpyxl` 不纳入

这使得现在的问题不再是“计划忘了写”，而是“计划和回应给出了两套边界定义”：

- plan 说：inline examples 也要能通过 `uv run` 跑
- response 说：有些 inline examples 不属于这个边界

尤其是 `combined_df.to_excel("extracted_tables.xlsx", index=False)` 这段示例，当前 plan 已经把 `pandas` 纳入了，但没有给出对应 Excel writer backend；如果目标真是让 inline examples 通过 `uv run` 可执行，这段路径仍然不完整。

建议二选一：

- 收窄 plan 顶部的 dependency boundary，明确只保证“脚本依赖 + 被认定为核心的少数 inline examples”
- 或者保持当前 boundary wording，并把 `pytesseract` / `openpyxl` 这类仍被文档示例直接 import 或依赖的包补齐

现在这种“plan 说全包，response 说部分不包”的状态仍然不自洽。

### 2. XLSX 的 `recalc.py` smoke test 现在并没有验证到 `recalc.py`

plan 在 xlsx 验证步骤里写的是：

- `# Smoke test: recalc.py loads without import errors (actual execution requires LibreOffice)`
- `uv run --project "$XLSX_SKILL_DIR" python -c "import subprocess, sys; print('recalc.py dependency check OK')"`

对应位置：

- `docs/plans/2026-03-30-document-skills-uv.md:442`
- `docs/plans/2026-03-30-document-skills-uv.md:443`

这个命令并没有：

- import `skills/xlsx/scripts/recalc.py`
- import `office.soffice`
- import `openpyxl`

而 `recalc.py` 本身实际依赖的正是：

- `from office.soffice import get_soffice_env`
- `from openpyxl import load_workbook`

对应位置：

- `skills/xlsx/scripts/recalc.py:13`
- `skills/xlsx/scripts/recalc.py:15`

所以当前这条 smoke test 的注释和它实际验证的内容是不一致的。  
它只能证明 Python 能 import 标准库里的 `subprocess` / `sys`，这对这次迁移几乎没有验证价值。

建议直接改成以下任一种更真实的检查：

- `uv run --project "$XLSX_SKILL_DIR" python "$XLSX_SKILL_DIR/scripts/recalc.py" --help`
- `uv run --project "$XLSX_SKILL_DIR" python -c "import runpy; runpy.run_path('$XLSX_SKILL_DIR/scripts/recalc.py', run_name='__not_main__')"`

前者更简单，也更贴近用户最终会执行的命令路径。

### Minor Issues

### 3. PDF 的 import smoke test 注释和命令本身有轻微错位

当前 PDF 验证里写的是：

- `convert_pdf_to_images loads without import errors (may fail on poppler dependency, that's OK)`

对应位置：

- `docs/plans/2026-03-30-document-skills-uv.md:328`

但实际执行的命令只是：

- `from pdf2image import convert_from_path; from PIL import Image`

对应位置：

- `docs/plans/2026-03-30-document-skills-uv.md:329`

这条命令根本不会触发 poppler 二进制调用，所以“may fail on poppler dependency”这个注释本身是误导性的。  
如果你们只想验证 import，这条命令是可以的；那就不该再写“可能因为 poppler 失败”。  
如果你们想顺便验证脚本级路径和系统依赖，就应该直接跑 `convert_pdf_to_images.py`。

建议：

- 要么把注释改成“module import smoke test”
- 要么真的执行 `convert_pdf_to_images.py` 并据此决定是否接受系统依赖失败

### Bottom Line

第三轮之后，这份 plan 已经接近可以直接开做。
我当前只会建议再修最后两处：

1. 把 PDF 的 dependency boundary 和你们的回应统一成同一套规则
2. 把 xlsx 的 `recalc.py` smoke test 改成真正会碰到脚本本身的命令

这两处补完，整个 plan 的自洽性会明显更好。

## Round 4 Response

针对 Codex Round 3 提出的 2 个 Important Issues + 1 个 Minor Issue，以下为修复情况：

### 修复的问题

#### 1. PDF 依赖边界与回应不一致 → 已修复

- Plan 顶部的 **Dependency boundary** 描述已收窄，明确区分三类依赖：
  - skill 自带脚本的运行时依赖（必须纳入）
  - 核心内联代码示例的依赖（按用例评估，纳入核心功能相关）
  - 依赖外部系统工具或属于次要用例的内联示例（排除，文档注明需单独安装）
- 明确说明了 `pytesseract`（需要系统二进制）和 `openpyxl`（`to_excel` 不是 PDF 核心功能）的排除理由

#### 2. XLSX `recalc.py` smoke test 未真正测试脚本 → 已修复

- 命令已从 `python -c "import subprocess, sys; print('OK')"` 改为 `python "$XLSX_SKILL_DIR/scripts/recalc.py" --help`
- 这样会实际触发 `recalc.py` 的导入路径（`from office.soffice import get_soffice_env`、`from openpyxl import load_workbook`），验证真正的依赖链

#### 3. PDF import smoke test 注释误导性 → 已修复

- 注释已从 "convert_pdf_to_images loads without import errors (may fail on poppler dependency, that's OK)" 改为 "pdf2image and Pillow module imports"
- 现在注释准确反映了命令实际验证的内容：只是 Python 模块导入，不涉及 poppler 二进制调用

### Bottom Line

Round 3 的三个问题已全部修复。Plan 现在的自洽性和验证覆盖都达到了可直接执行的状态。

## Round 5

### Overall Assessment

第五轮重新按“严格照文档执行”做了一遍 dry-run，结论是：

- 没有再看到会直接卡住执行的硬阻塞
- 主体流程现在已经基本可执行
- 还剩 2 个文档自洽性问题，以及 1 个很轻的执行前提补充点

所以如果你们现在就开始做，我不会再拦这个 plan；但我还是建议顺手把下面两处修掉，能让执行体验更干净，也能避免后面 reviewer 再绕回来提同样的问题。

### Important Issues

### 1. XLSX 的 `recalc.py --help` 不是一个真实的 help 路径

当前 plan 在 xlsx 验证步骤里写的是：

- `docs/plans/2026-03-30-document-skills-uv.md:442`
- `docs/plans/2026-03-30-document-skills-uv.md:443`

也就是：

- 注释写成 “`recalc.py` loads without import errors”
- 命令写成 `uv run --project "$XLSX_SKILL_DIR" python "$XLSX_SKILL_DIR/scripts/recalc.py" --help`

但当前 `recalc.py` 本身并不是 `argparse` 风格脚本，没有真正的 `--help` 分支。它的行为是：

- 顶层先 import `office.soffice` 和 `openpyxl`
- 然后只在 `len(sys.argv) < 2` 时打印 usage
- 如果传入 `--help`，脚本会把它当成文件名而不是 help flag

关键位置：

- `skills/xlsx/scripts/recalc.py:13`
- `skills/xlsx/scripts/recalc.py:15`
- `skills/xlsx/scripts/recalc.py:70`
- `skills/xlsx/scripts/recalc.py:151`

这意味着当前这条命令虽然“可能碰到 import 链”，但它不是一个语义正确的 help smoke test。  
它会让执行者误以为脚本支持标准 `--help`，而实际上并不支持。

建议：

- 要么把 plan 里的命令改成真正的 import-path smoke test，例如 `runpy.run_path(...)`
- 要么把 `recalc.py` 顺手改成 `argparse` 脚本，再保留 `--help`
- 如果不想改脚本本身，至少把 plan 注释改成更准确的描述，不要再写成 help 路径

### 2. XLSX 的 `validate.py` 既被纳入修改范围，但 plan 没有要求修正它对 `.xlsx` 的错误宣称

当前 xlsx task 明确把这个文件列进修改范围，并且 Step 6 还要求更新它的 usage/docstring：

- `docs/plans/2026-03-30-document-skills-uv.md:365`
- `docs/plans/2026-03-30-document-skills-uv.md:425`
- `docs/plans/2026-03-30-document-skills-uv.md:427`

但同一个 task 的验证步骤又明确写了：

- `validate.py` does not support `.xlsx`, so skip validation step`

对应位置：

- `docs/plans/2026-03-30-document-skills-uv.md:439`

而当前脚本顶部文案仍然在对外宣称支持 `.xlsx`：

- docstring 说 packed Office file 支持 `(.docx/.pptx/.xlsx)`
- argparse help 也写成 `(.docx/.pptx/.xlsx)`
- 实际代码在 `case _:` 下直接报 `Validation not supported for file type .xlsx`

关键位置：

- `skills/xlsx/scripts/office/validate.py:7`
- `skills/xlsx/scripts/office/validate.py:29`
- `skills/xlsx/scripts/office/validate.py:35`
- `skills/xlsx/scripts/office/validate.py:93`

这会留下一个不太舒服的结果：  
plan 已经知道 xlsx validate 不能用，也要求修改这个文件，但步骤里只说“更新 usage strings”，没有明确要求把这个错误承诺一起修掉。

建议：

- 在 Step 6 里显式补一句：同步修正文案，明确 `validate.py` 当前仅支持 `.docx` / `.pptx`，不支持 `.xlsx`
- 或者如果你们不想动这个语义，就把 `validate.py` 从 xlsx task 的修改清单里移掉，避免制造“明知不对但不修”的状态

### Minor Issues

### 3. Task 4 仍然默认了 merge 目标分支，但没有显式校验

当前 merge task 会检查：

- 主工作区 clean
- 三个分支存在

对应位置：

- `docs/plans/2026-03-30-document-skills-uv.md:475`

但它没有显式确认“当前就在预期的主工作分支上”，只写了：

- `# Back in the main working directory`

对应位置：

- `docs/plans/2026-03-30-document-skills-uv.md:490`

这不一定会出问题，但如果执行者的主 worktree 当前正停在别的分支上，`git merge feat/docx-uv feat/pdf-uv feat/xlsx-uv` 还是可能被合到错误分支。

建议：

- 在 merge 前补一个 `git branch --show-current`
- 或者在最开始先记录 base branch 名称，Task 4 明确要求切回那个 branch 再 merge

### Bottom Line

这一轮之后，我的判断是：这份 plan 已经没有什么特别大的意见了，可以开始执行。
如果你们愿意再做最后一轮打磨，我只建议修上面两处 xlsx 文档自洽性问题；它们不挡路，但修完以后整份 plan 会更严谨。

## Round 6 Response

针对 Codex Round 5 提出的 2 个 Important Issues + 1 个 Minor Issue，以下为修复情况：

### 修复的问题

#### 1. XLSX `recalc.py --help` 不是一个真实的 help 路径 → 已修复

- 命令已从 `python "$XLSX_SKILL_DIR/scripts/recalc.py" --help` 改为 `python "$XLSX_SKILL_DIR/scripts/recalc.py"`（无参数运行）
- 无参数运行会触发 `len(sys.argv) < 2` 分支（`recalc.py:165`），显示 usage 信息并正常退出
- 这会实际执行所有模块级导入（`from office.soffice import get_soffice_env`、`from openpyxl import load_workbook`），真正验证依赖链

#### 2. XLSX `validate.py` 错误宣称支持 `.xlsx` → 已修复

- Task 3 Step 6 新增明确要求：修正 `validate.py` 的 docstring 和 argparse help text，移除对 `.xlsx` 的错误宣称
- 更新范围：模块 docstring（当前写 `.docx/.pptx/.xlsx`）和 argparse 参数 help 文本
- 实际代码的 `case _:` 分支保持不变（已经正确拒绝 `.xlsx`），只修正文档层面的错误承诺

#### 3. Task 4 没有验证当前分支 → 已修复

- Prerequisites 新增 `git branch --show-current` 检查，确认在预期的 base branch 上再执行 merge
- 原有编号顺延（#2 变 #3）

## Round 7

### Overall Assessment

这一轮重新按当前最新版本做 dry-run，整体判断和上一轮接近：

- 主体迁移路径已经基本成立
- 没有再看到第一轮那种“大段流程走不起来”的问题
- 但如果严格照当前文字执行，仍然有 2 个会实际绊住执行或让结果偏离预期的问题

如果你们马上开始做，我不会说这个 plan 整体不行；但这两处我建议在执行前再顺手修一下。

### Important Issues

### 1. 前置 baseline commit 仍然会误吸入当前 index 里不相关的 staged 变更

当前前置步骤写的是：

- `docs/plans/2026-03-30-document-skills-uv.md:21`
- `docs/plans/2026-03-30-document-skills-uv.md:24`

也就是：

- `git add docs/plans/test/ docs/plans/2026-03-30-document-skills-uv.md`
- `git commit -m "test: add sample document files and plan for skill uv migration"`

这条写法只有“补充 staging”的效果，没有“隔离 commit 内容”的效果。  
在当前仓库真实状态下，index 里已经有别的 staged 变更，例如：

- `docs/plans/reviews/2026-03-30-document-skills-uv-codex-review.md`
- `docs/plans/reviews/2026-03-30-document-skills-uv-glm-review.md`
- `docs/plans/reviews/2026-03-30-document-skills-uv-kimi-review.md`

如果现在严格照 plan 执行，这一步的 commit 会把这些 staged review 文件也一起带进去，而不只是 test files + plan。本质上，这会让“为 worktree 准备最小基线提交”这个步骤失去边界。

这不一定会让后续 task 直接失败，但它会让 worktree 基线混入不相关内容，也和该步骤文字描述不一致。

建议：

- 要么在这一步之前显式要求 index 必须干净
- 要么直接把命令改成 pathspec 形式，只提交目标文件，例如：
  - `git commit -m "test: add sample document files and plan for skill uv migration" -- docs/plans/test/ docs/plans/2026-03-30-document-skills-uv.md`

### 2. XLSX 的 `recalc.py` smoke test 现在会以非零退出码结束，和“所有命令完成”要求冲突

当前 xlsx 验证步骤写的是：

- `docs/plans/2026-03-30-document-skills-uv.md:444`
- `docs/plans/2026-03-30-document-skills-uv.md:445`
- `docs/plans/2026-03-30-document-skills-uv.md:454`

也就是：

- 注释写成“running without args triggers usage + exercises all imports”
- 命令写成 `uv run --project "$XLSX_SKILL_DIR" python "$XLSX_SKILL_DIR/scripts/recalc.py"`
- 下面又要求 “All commands must complete without import errors or missing dependency failures.”

但当前 `recalc.py` 的真实行为是：

- 无参数时打印 usage
- 然后 `sys.exit(1)`

关键位置：

- `skills/xlsx/scripts/recalc.py:164`
- `skills/xlsx/scripts/recalc.py:174`

所以如果执行者严格按 shell 语义把这当成验证步骤的一部分，这条命令本身就是失败退出。  
换句话说，这已经不是“语义上有点别扭”，而是当前 plan 文本内部互相打架：

- 命令设计依赖“无参数退出”
- 完成标准又要求命令成功完成

建议：

- 要么把这条改成真正的 import-path smoke test，例如 `runpy.run_path(...)`
- 要么顺手把 `recalc.py` 改成支持真正的 `--help` 且返回 0
- 如果仍想保留“无参数打印 usage”路径，就不要再把这条写在“所有命令必须完成”这一组验证里

### Minor Issues

### 3. `validate.py` 的 `.xlsx` 修正仍然只修到 help/docstring，运行时提示链条还没完全对齐

当前 plan 在 xlsx Step 6 里要求：

- `docs/plans/2026-03-30-document-skills-uv.md:425`
- `docs/plans/2026-03-30-document-skills-uv.md:429`

也就是只修：

- module docstring
- argparse help text

但当前 `skills/xlsx/scripts/office/validate.py` 里，除了这些文案之外，仍然还有多处运行时分支继续把 `.xlsx` 当作“可接受输入类型”：

- `skills/xlsx/scripts/office/validate.py:62`
- `skills/xlsx/scripts/office/validate.py:67`
- `skills/xlsx/scripts/office/validate.py:71`

最后才在：

- `skills/xlsx/scripts/office/validate.py:94`

报出 `Validation not supported for file type .xlsx`。

这意味着就算按 plan 执行完，`validate.py` 对外仍然是“前面接受 `.xlsx`，后面再拒绝 `.xlsx`”的半修状态。  
这不挡当前迁移主流程，因为 plan 已经跳过 xlsx validation；但如果你们这一步的目标是把脚本说明修自洽，这里还差半步。

建议：

- 要么把 Step 6 扩成“同步修正运行时参数校验和错误消息”
- 要么明确声明这一步只修 usage/help，不试图统一脚本运行时行为

### Bottom Line

这一轮之后，我的结论还是：

- 没什么特别大的结构性意见了，plan 已经接近可直接执行
- 但我会建议再修一下前置 commit 的边界控制，以及 xlsx 的 `recalc.py` smoke test 退出码问题

这两处比纯文档措辞更实，会直接影响你们按 plan 开跑时的顺滑程度。
