---
reviewed_plan: docs/plans/2026-03-30-document-skills-uv.md
reviewer: glm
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
---

# Review: 2026-03-30-document-skills-uv

Reviewed plan: `docs/plans/2026-03-30-document-skills-uv.md`

## Round 1

Full dry-run of all tasks against the actual codebase. Found 1 high-severity issue, 4 medium-severity issues, and 4 low-severity issues.

### 事实性错误（Plan 描述与实际代码不符）

#### 1. Task 1 (docx) Step 4: `python scripts/` occurrence count

- **Plan says:** "10 total in SKILL.md"
- **Actual:** 10 occurrences confirmed — 6 unique commands + 3 comment.py examples + 1 repeated unpack
- **Verdict:** Count is correct. Ensure `soffice.py` commands (lines 26, 42) are included in replacement.

#### 2. Task 2 (pdf) Step 4: Incomplete pip install replacement scope

- **Plan says:** "Replace `pip install pytesseract pdf2image` with uv instructions"
- **Actual:** The only pip reference is a comment at SKILL.md line 235: `# Requires: pip install pytesseract pdf2image`
- **Issue:** `reportlab` is used extensively in SKILL.md code examples (lines 121-176, 304) but is NOT in pyproject.toml dependencies. No plan to address this.
- **Action needed:** Either add `reportlab` to pyproject.toml, or document that reportlab requires separate installation.

#### 3. Task 2 (pdf) Step 5: `forms.md` occurrence count is wrong

- **Plan says:** "11 occurrences in forms.md"
- **Actual:** **9 occurrences**, not 11:
  1. `check_fillable_fields` (line 4) — note: missing `.py` suffix
  2. `extract_form_field_info.py` (line 8)
  3. `convert_pdf_to_images.py` (line 54)
  4. `fill_fillable_fields.py` (line 75)
  5. `extract_form_structure.py` (line 84)
  6. `check_bounding_boxes.py` (line 166)
  7. `check_bounding_boxes.py` (line 250)
  8. `fill_pdf_form_with_annotations.py` (line 284)
  9. `convert_pdf_to_images.py` (line 289)

#### 4. Task 2 (pdf) Step 6 & file list: Missing `create_validation_image.py`

- **Plan lists 8 scripts** but the file list only names 7 — `create_validation_image.py` is missing from the file list.
- This script imports `from PIL import Image, ImageDraw` and has a usage message that needs updating.

### 依赖问题

#### 5. [MEDIUM] PDF skill: `reportlab` dependency missing from pyproject.toml

- SKILL.md has extensive `reportlab` code examples (creating PDFs is a core capability listed in the Quick Reference table).
- `reportlab` is not in the proposed pyproject.toml dependencies.
- Users following SKILL.md examples through `uv run` will get `ModuleNotFoundError`.
- **Recommendation:** Add `reportlab` to dependencies, or explicitly note in the Runtime section that it requires separate installation.

#### 6. [LOW] PDF skill: `pytesseract` cleanup incomplete

- `pytesseract` is mentioned in `SKILL.md` line 235 (`# Requires: pip install pytesseract pdf2image`) but is NOT used by any script (only `pdf2image` is used).
- `pytesseract` is not in pyproject.toml (correctly).
- Plan Step 4 says to replace the pip install reference, but doesn't clarify that pytesseract should be removed from the comment while pdf2image is covered by uv.

#### 7. [LOW] XLSX skill: `pandas` justification

- No actual script imports `pandas` — only SKILL.md code examples use it.
- Including it in pyproject.toml is reasonable for user-written code, but this should be explicitly noted in the Runtime section.

### 步骤不完整

#### 8. Task 1 (docx): `soffice.py` docstring — should it be updated?

- Plan Step 6 doesn't mention `scripts/office/soffice.py`.
- Its docstring uses `from office.soffice import ...` (module import), not `python scripts/...` format.
- **Likely doesn't need updating**, but the Plan should explicitly state this to avoid confusion.

#### 9. Task 1 (docx) Step 5: Dependencies section replacement content not provided

- Plan says "Replace... matching the pptx pattern" but gives no concrete content.
- Current Dependencies section lists non-Python tools: pandoc, docx (npm), LibreOffice, Poppler.
- Need to clarify: keep these? Add uv/pyproject.toml reference? What exactly does the pptx Dependencies section look like?

#### 10. Task 2 (pdf): SKILL.md has no `python scripts/` commands

- Plan Task 2 title says "Update SKILL.md" but SKILL.md contains zero `python scripts/` invocations.
- All script commands are in `forms.md`.
- Plan should clearly separate: SKILL.md → Runtime section + pip comment cleanup; forms.md → command replacements.

#### 11. Task 3 (xlsx): Office scripts have generic examples mentioning `.docx` and `.pptx`

- `pack.py` docstring examples: `python pack.py unpacked/ output.docx` and `python pack.py unpacked/ output.pptx`
- For the xlsx skill copy, these should be updated to `.xlsx` examples or at least the command format should use `uv run`.

### 可能执行失败的步骤

#### 12. [HIGH] Test files are untracked — won't exist in worktrees

- `docs/plans/test/` shows as `??` (untracked) in git status.
- `git worktree add` only copies tracked files.
- **All verification steps (Steps 7/8) will fail** because test files won't exist in the worktree.
- **Fix:** Commit test files first, or reference them via absolute path from the main working directory.

#### 13. [MEDIUM] Worktree commit command path is contradictory

- Plan says "All steps below run inside `.worktrees/docx/`"
- Step 8 then says `cd .worktrees/docx` — if you're already inside the worktree, this cd is wrong.
- **Fix:** Remove the `cd` from Step 8, or clarify that the git commands run from the worktree root.

#### 14. [MEDIUM] `uv sync` requires `uv` to be installed

- No pre-check step to verify `uv` availability.
- If `uv` is not installed, all Step 2 operations fail immediately.

### 格式与一致性问题

#### 15. Command `.py` suffix inconsistency in forms.md

- `forms.md` line 4: `python scripts/check_fillable_fields <file.pdf>` — missing `.py` suffix
- Most other commands have the `.py` suffix
- Replacement should normalize all to include `.py`

#### 16. `fill_fillable_fields.py` cross-script import

- Imports `from extract_form_field_info import get_field_info` (relative import from same directory).
- When invoked via `uv run --project "$PDF_SKILL_DIR" python "$PDF_SKILL_DIR/scripts/fill_fillable_fields.py"`, Python adds the script's directory to `sys.path`, so this should work.
- Worth verifying during testing.

### Risk Summary

| # | Severity | Issue | Task |
|---|----------|-------|------|
| 12 | **HIGH** | Test files untracked — won't exist in worktrees | All |
| 3 | MEDIUM | forms.md has 9 occurrences, not 11 | Task 2 |
| 4 | MEDIUM | `create_validation_image.py` missing from file list | Task 2 |
| 5 | MEDIUM | `reportlab` missing from pyproject.toml | Task 2 |
| 13 | MEDIUM | Worktree commit cd path contradictory | All |
| 6 | LOW | `pytesseract` pip reference cleanup incomplete | Task 2 |
| 9 | LOW | Dependencies section replacement content not provided | Task 1 |
| 15 | LOW | `.py` suffix inconsistency in forms.md | Task 2 |
| 7 | LOW | `pandas` in pyproject.toml — justify in docs | Task 3 |
| 8 | LOW | `soffice.py` docstring — explicitly skip or include | Task 1 |

### Recommended Fixes Before Execution

1. **Commit test files** (`docs/plans/test/`) to the branch before creating worktrees
2. **Correct the occurrence count** for forms.md (9, not 11)
3. **Add `create_validation_image.py`** to Task 2 file list
4. **Decide on `reportlab`** — add to dependencies or document exclusion
5. **Remove the redundant `cd .worktrees/xxx`** from commit steps
6. **Provide concrete Dependencies section** replacement for Task 1
7. **Add `which uv`** pre-check or note about uv requirement

---

## Round 2

**Context:** Plan was revised based on Round 1 feedback. This review verifies the fixes and checks for any new or remaining issues.

### Round 1 Issue Status

| # | Severity | Issue | Round 2 Status |
|---|----------|-------|----------------|
| 12 | HIGH | Test files untracked — won't exist in worktrees | **FIXED** — Plan now has prerequisite Step 1 to commit test files before creating worktrees |
| 3 | MEDIUM | forms.md has 9 occurrences, not 11 | **Round 1 was wrong** — Actual count is 11 (I missed lines 178 and 273 in Round 1). Plan's count of 11 was correct all along. |
| 4 | MEDIUM | `create_validation_image.py` missing from file list | **FIXED** — Now listed in Task 2 file list (line 225) |
| 5 | MEDIUM | `reportlab` missing from pyproject.toml | **FIXED** — Added to pyproject.toml dependencies (line 239) |
| 13 | MEDIUM | Worktree commit cd path contradictory | **FIXED** — Commit steps now say "You are already inside the worktree" (lines 197, 321, 431) |
| 6 | LOW | `pytesseract` pip reference cleanup | **FIXED** — Step 4 explicitly replaces the comment with Tesseract system-install reference (line 276) |
| 9 | LOW | Dependencies section replacement content not provided | **FIXED** — Concrete content given for all 3 tasks (lines 151-161, 263-274, 395-402) |
| 15 | LOW | `.py` suffix inconsistency in forms.md | **FIXED** — Step 5 explicitly says "Normalize all to include `.py`" (line 286) |
| 7 | LOW | `pandas` in pyproject.toml — justify in docs | **NOT ADDRESSED** — No explicit mention in xlsx Runtime section about pandas/openpyxl availability for user code. Minor since pyproject.toml includes them. |
| 8 | LOW | `soffice.py` docstring — explicitly skip or include | **FIXED** — Task 1 Step 6 now includes soffice.py (line 169), Tasks 1/3 file lists include it |

### New Issues Found in Round 2

#### N1. [MEDIUM] `uv sync` step uses `$(pwd)` — requires running from repo root

Task 1 Step 2 (line 107): `export DOCX_SKILL_DIR="$(pwd)/skills/docx"`

This means you MUST be at the repo root when running this. But the plan says "All steps below run inside `.worktrees/docx/`". If you `cd .worktrees/docx/` first, `$(pwd)` resolves to the worktree root, which is fine — the worktree mirrors the repo structure. **No bug here**, but the interaction between "run inside worktree" and `$(pwd)` is implicit and could confuse an executor. The same pattern applies to Tasks 2 and 3.

#### N2. [LOW] Task 3 Step 7: xlsx validate test removed — good, but no unpack→pack round-trip validation

The xlsx verification (lines 416-419) tests unpack + pack with `--validate false`. The pack command still uses `--original` which should preserve formatting. This is a reasonable test, but the docx task tests unpack → validate → pack (3 steps), while xlsx only tests unpack → pack (2 steps). This is justified since there's no XSD validator for xlsx, and the plan notes this. **Acceptable as-is.**

#### N3. [LOW] Task 2 Step 4: PDF Dependencies section placement is ambiguous

The plan says "Add one at the end (or before any final 'Next Steps' section)" (line 261). Looking at the actual `SKILL.md`, line 309-313 has a "Next Steps" section at the very end. The placement instruction is slightly vague — "at the end" vs "before Next Steps" are different positions. The pptx pattern puts Dependencies before the final sections. Should specify: insert before `## Next Steps`.

#### N4. [LOW] Task 1 Step 5: Proposed Dependencies section references `pip install` removal but docx SKILL.md has none

The plan Step 5 (line 149) says "Remove any `pip install` references." But the current docx SKILL.md Dependencies section has no pip install references — it only lists pandoc, docx (npm), LibreOffice, Poppler. The instruction is harmless but slightly misleading for this specific task.

### Round 2 Verdict

The plan revision addressed all HIGH and MEDIUM issues from Round 1. The remaining issues are LOW severity and unlikely to cause execution failures. The plan is in good shape for execution.

**Remaining items to consider (all LOW, non-blocking):**

1. **N1** — Implicit assumption that `$(pwd)` runs from the worktree root. Fine in practice but could add a clarifying note.
2. **N3** — Dependencies section placement in PDF SKILL.md could be more specific ("insert before `## Next Steps`").
3. **Round 1 #7** — XLSX Runtime section could explicitly mention that pandas/openpyxl are available for user-written code via `uv run`.
4. **N4** — Docx Step 5 mentions pip install removal that doesn't apply; harmless but slightly imprecise.

## Round 2 Response

针对 GLM Round 2 提出的 N1-N4 以及 Round 1 遗留 #7，以下为修复情况：

### 修复的问题

| # | 问题 | 状态 | 说明 |
|---|------|------|------|
| N3 | PDF Dependencies section placement 模糊 | **已修复** | 改为 "Add one before the `## Next Steps` section" |
| N4 | docx Step 5 提到不存在的 pip install | **已修复** | 删除了 "Remove any `pip install` references" 这句话，DoD #7 也改为 "references uv and pyproject.toml; external system tools preserved" |

### 有意不修的问题

| # | 问题 | 状态 | 原因 |
|---|------|------|------|
| N1 | `$(pwd)` 假设 worktree 根目录 | **不修** | worktree 完整镜像 repo 结构，`$(pwd)` 在 worktree 内解析正确。添加额外说明只会增加文档噪音 |
| R1#7 | xlsx Runtime section 应提及 pandas/openpyxl | **已覆盖** | Step 3 已有 "Also note that inline Python code using pandas/openpyxl can be run through `uv run ...`" |

### 额外修复（响应 Codex Round 2）

- PDF `pyproject.toml` 新增 `pandas` 依赖
- Plan 文件本身纳入 baseline commit（与 test files 一起提交）
- docx 验证新增 `accept_changes.py` / `comment.py` smoke test
- pdf 验证新增 `pdf2image` + `Pillow` + `reportlab` + `pandas` import test
- xlsx 验证新增 dependency check smoke test
- Scope Assessment 表格 PDF 行更新，纳入 `reportlab`, `pandas`
- 全文所有 Step 标题加 `- [ ]` checkbox，顶部新增 Progress 总览

---

## Round 3

**Context:** Plan revised again based on Round 2 Response. Baseline commit now includes the plan file itself, verification steps expanded. This round focuses on residual issues.

### Round 2 Response Issue Status

| # | Issue | Round 3 Status |
|---|-------|----------------|
| N3 | PDF Dependencies placement ambiguous | **FIXED** — Now says "before the `## Next Steps` section" (line 276) |
| N4 | docx Step 5 references non-existent pip install | **FIXED** — "Remove any `pip install` references" wording removed; DoD #7 updated |
| N1 | `$(pwd)` implicit worktree assumption | **Intentionally not fixed** — Valid rationale (worktree mirrors repo) |
| R1#7 | xlsx Runtime section mention pandas/openpyxl | **Already covered** — Step 3 (line 399) explicitly mentions it |

### New Issues Found in Round 3

#### N5. [LOW] xlsx recalc.py smoke test doesn't actually test recalc.py's dependencies

Line 443:
```bash
uv run --project "$XLSX_SKILL_DIR" python -c "import subprocess, sys; print('recalc.py dependency check OK')"
```

This imports `subprocess` and `sys` — both stdlib. It does NOT test the actual dependencies that `recalc.py` needs: `openpyxl` (line 15 of recalc.py) and `office.soffice` (line 13). The next line (446) tests `openpyxl` separately via a bare import, but never loads `recalc.py` itself.

A better smoke test would be to run `recalc.py` without arguments, which triggers its usage message but exercises all imports:
```bash
uv run --project "$XLSX_SKILL_DIR" python "$XLSX_SKILL_DIR/scripts/recalc.py"
```

This is non-blocking since line 446 covers the `openpyxl` import separately. But the current line 443 gives a false sense of coverage.

#### N6. [LOW] docx `comment.py` smoke test depends on unpacked directory state

Line 201:
```bash
uv run --project "$DOCX_SKILL_DIR" python "$DOCX_SKILL_DIR/scripts/comment.py" /tmp/docx_unpacked/ --help
```

This relies on `/tmp/docx_unpacked/` existing from the unpack step (line 191). While the ordering is correct (unpack runs first, cleanup runs after), `comment.py` with `--help` will exit via `argparse` before touching the directory — so the directory doesn't actually need to be valid. **Works fine as-is.**

### Round 3 Verdict

**No blocking or medium-severity issues remain.** The plan is in good shape for execution.

The only actionable item is **N5** — the xlsx recalc.py smoke test is essentially a no-op that could be improved to actually exercise the script's imports. Everything else has been addressed correctly.

## Round 4 Response

针对 GLM Round 3 提出的 N5 和 N6，以下为修复情况：

### 修复的问题

#### N5. xlsx recalc.py smoke test 未真正测试脚本 → 已修复

- 命令已从 `python -c "import subprocess, sys; print('recalc.py dependency check OK')"` 改为 `python "$XLSX_SKILL_DIR/scripts/recalc.py" --help`
- 这会实际触发 `recalc.py` 的导入路径（`from office.soffice import get_soffice_env`、`from openpyxl import load_workbook`），真正验证迁移后的依赖链

#### N6. docx comment.py smoke test 依赖目录状态 → 已被 Kimi R3 发现为实际 bug 并修复

- Kimi Round 3 发现 `comment.py /tmp/docx_unpacked/ --help` 会将 `--help` 解析为 `comment_id` 参数（int），导致 `argparse` 错误
- 命令已修正为 `comment.py --help`（去掉位置参数），现在能正确显示帮助信息

---

## Round 5

**Context:** Full dry-run verification of the plan against actual codebase state after 4 rounds of review and revision. All occurrences, file paths, import statements, and command patterns were verified against the real files.

### Verification Summary

| Item | Plan says | Actual | Status |
|------|-----------|--------|--------|
| docx/SKILL.md `python scripts/` count | 10 | 10 (lines 26, 36, 42, 51, 77, 404, 430, 431, 432, 438) | **CORRECT** |
| pdf/SKILL.md `python scripts/` count | 0 | 0 | **CORRECT** |
| pdf/forms.md `python scripts/` count | 11 | 11 (lines 4, 8, 54, 75, 84, 166, 178, 250, 273, 284, 289) | **CORRECT** |
| xlsx/SKILL.md `python scripts/` count | 3 | 3 (lines 139, 212, 217) | **CORRECT** |
| pdf/SKILL.md pip reference | Line 235 | Line 235: `# Requires: pip install pytesseract pdf2image` | **CORRECT** |
| xlsx Dependencies placement | Before `## Code Style Guidelines` | Line 283 | **CORRECT** |
| pdf Dependencies placement | Before `## Next Steps` | Line 309 | **CORRECT** |
| docx Dependencies section | Lines 585-590, 4 items | Confirmed: pandoc, docx npm, LibreOffice, Poppler | **CORRECT** |
| docx scripts to update | 6 files listed | 6 confirmed (unpack, pack, validate, soffice, accept_changes, comment) | **CORRECT** |
| pdf scripts to update | 8 files listed | 8 confirmed (check_fillable_fields, extract_form_field_info, convert_pdf_to_images, fill_fillable_fields, extract_form_structure, check_bounding_boxes, fill_pdf_form_with_annotations, create_validation_image) | **CORRECT** |
| xlsx scripts to update | 5 files listed | 5 confirmed (recalc, office/unpack, office/pack, office/validate, office/soffice) | **CORRECT** |
| forms.md missing `.py` suffix | `check_fillable_fields` on line 4 | Confirmed: `python scripts/check_fillable_fields <file.pdf>` | **CORRECT** |
| pptx pyproject.toml pattern | `[tool.uv] package = false` | Confirmed | **MATCHES** |

### Remaining Issues (All TRIVIAL)

#### T1. [TRIVIAL] Scope Assessment says "7 scripts" for docx, but file list shows 6

- Scope Assessment table: "7 scripts (incl. soffice.py)"
- Task 1 file list: 6 scripts
- **Impact:** None — the file list is the authoritative source for execution
- **No fix needed**

#### T2. [TRIVIAL] `recalc.py --help` doesn't actually display help

- `recalc.py` uses `len(sys.argv) < 2` for usage display, not `argparse`
- Passing `--help` treats it as a filename argument, not a help flag
- All module-level imports (`from office.soffice import get_soffice_env`, `from openpyxl import load_workbook`) are still exercised at import time
- Running without arguments (`python recalc.py`) would show the usage message AND exercise imports — slightly cleaner but functionally equivalent
- **Impact:** None for verification purposes — imports are verified either way
- **No fix needed**

#### T3. [TRIVIAL] Prerequisite commit doesn't include review files

- Git status shows review files (`docs/plans/reviews/`) are staged but the prerequisite commit command only adds `docs/plans/test/` and the plan file
- Review files are not needed by any task, so this is correct
- But an executor might wonder whether to also commit the review files
- **Impact:** None — review files are documentation, not task dependencies
- **No fix needed**

### Round 5 Verdict

**The plan is ready for execution.** All counts, file paths, section placements, and command patterns have been verified against the actual codebase. No medium or high severity issues remain after 5 rounds of review. The three trivial items above have zero impact on execution success.

## Round 6 Response

针对 GLM Round 5 提出的 3 个 Trivial Issues，以下为处理情况：

| # | 问题 | 状态 | 说明 |
|---|------|------|------|
| T1 | Scope Assessment "7 scripts" vs file list 6 | **不修** | 文件清单是权威来源，Scope Assessment 表仅供参考。不影响执行 |
| T2 | `recalc.py --help` 不显示 help | **已修复** | 命令改为无参数运行 `python recalc.py`，触发 `len(sys.argv) < 2` 分支显示 usage 并验证所有模块导入 |
| T3 | Prerequisite commit 不含 review files | **不修** | Review files 不是任务依赖，不需要纳入 baseline commit |

---

## Round 7

**Context:** Full independent dry-run against the actual codebase after 6 rounds of review. Every count, file path, section placement, argument handling pattern, and import chain was verified by reading the actual source files.

### Verification Summary

| Item | Plan claims | Actual | Match |
|------|------------|--------|-------|
| docx/SKILL.md `python scripts/` count | 10 | 10 (lines 26, 36, 42, 51, 77, 404, 430, 431, 432, 438) | **CORRECT** |
| pdf/SKILL.md `python scripts/` count | 0 | 0 | **CORRECT** |
| pdf/forms.md `python scripts/` count | 11 | 11 (lines 4, 8, 54, 75, 84, 166, 178, 250, 273, 284, 289) | **CORRECT** |
| xlsx/SKILL.md `python scripts/` count | 3 | 3 (lines 139, 212, 217) | **CORRECT** |
| docx Dependencies section location | Lines 585-590 | Lines 585-590, 4 items (pandoc, docx npm, LibreOffice, Poppler) | **CORRECT** |
| pdf `## Next Steps` location | Line 309 | Line 309 | **CORRECT** |
| xlsx `## Code Style Guidelines` location | Line 283 | Line 283 | **CORRECT** |
| pdf has no `## Dependencies` | — | Confirmed: no such section | **CORRECT** |
| xlsx has no `## Dependencies` | — | Confirmed: no such section | **CORRECT** |
| pdf/SKILL.md pip reference | Line 235 | Line 235: `# Requires: pip install pytesseract pdf2image` | **CORRECT** |
| forms.md missing `.py` suffix | "some commands" | Only 1 of 11 (line 4: `check_fillable_fields`) | **CORRECT** (plan slightly overstates) |
| xlsx validate.py mentions `.xlsx` | Lines 9, 29, 35 | Lines 9, 29, 35 — all three mention `.xlsx` | **CORRECT** |
| recalc.py uses `sys.argv`, not argparse | — | Confirmed: `len(sys.argv) < 2` at line 165 | **CORRECT** |
| pack.py `--validate false` works | — | Confirmed: `type=lambda x: x.lower() == "true"` at line 143 | **CORRECT** |
| pptx Runtime section pattern | — | `## Runtime` after `# title`, before `## Quick Reference` | **VERIFIED** |
| pptx Dependencies section pattern | — | Backtick formatting for all items | **VERIFIED** |

### Remaining Issues (All TRIVIAL)

#### T4. [TRIVIAL] forms.md `.py` normalization scope overstated

- Plan Step 5 says "some commands are missing the `.py` suffix"
- **Actual:** Only 1 of 11 occurrences (line 4: `check_fillable_fields`) is missing `.py`. All other 10 already have it.
- **Impact:** None — the instruction "normalize all" is still correct, just slightly overstates the scope
- **No fix needed**

#### T5. [TRIVIAL] `pytesseract` note in PDF Dependencies is slightly imprecise

- Plan proposes: `**Tesseract** (\`pytesseract\`) - OCR on scanned PDFs (requires separate system install)`
- Tesseract is a system tool requiring system install. `pytesseract` is a Python package requiring `pip install pytesseract`.
- The parenthetical `(pytesseract)` implies the Python package is covered by "requires separate system install", which conflates two different installation steps.
- **Impact:** Negligible — users following OCR examples will quickly discover they need both Tesseract (system) and pytesseract (pip outside uv)
- **No fix needed**

#### T6. [TRIVIAL] Proposed Dependencies sections mix formatting styles

- pptx reference uses backtick formatting for all items: `` `npm install -g pptxgenjs` - creating from scratch ``
- Plan proposes backtick for uv items, bold for external tools: `**pandoc**: Text extraction`
- This mixes backtick/bold styles within one list
- **Impact:** Purely aesthetic, does not affect execution
- **No fix needed**

### Round 7 Verdict

**The plan is ready for execution.** All counts, file paths, section placements, and command patterns verified against the actual codebase. No blocking, high, or medium-severity issues remain after 7 rounds of review. The three trivial items above have zero impact on execution success.
