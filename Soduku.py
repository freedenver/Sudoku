from __future__ import annotations

"""Desktop Sudoku application (Tkinter).

This module contains:
1) Sudoku puzzle generation and solving utilities.
2) Logical step explanation helpers (including trial-and-error details).
3) A bilingual (Chinese/English) desktop UI with themes, scaling,
   undo/redo, notes, conflict highlighting, and custom puzzle workflow.
"""

import random
import tkinter as tk
from dataclasses import dataclass
from tkinter import messagebox, ttk

SIZE = 9
DIFFICULTIES = {
	"easy": {"removals": 36, "label": "简单"},
	"medium": {"removals": 46, "label": "中等"},
	"hard": {"removals": 54, "label": "困难"},
}

LIGHT_THEME = {
	"window": "#f3f7ff",
	"panel": "#ffffff",
	"panel_alt": "#eef4ff",
	"ink": "#1f2937",
	"ink_soft": "#374151",
	"board_border": "#1f2937",
	"step_bg": "#f8fafc",
	"step_fg": "#374151",
	"button_bg": "#ffffff",
	"button_fg": "#1f2937",
	"highlight": "#fde68a",
	"given_bg": "#e8f2ff",
	"given_fg": "#1a355e",
	"selected": "#bfdbfe",
	"related": "#eaf2ff",
	"error": "#dc2626",
	"conflict_bg": "#fee2e2",
	"normal_cell": "#ffffff",
}

DARK_THEME = {
	"window": "#0f172a",
	"panel": "#111827",
	"panel_alt": "#1f2937",
	"ink": "#e5e7eb",
	"ink_soft": "#cbd5e1",
	"board_border": "#94a3b8",
	"step_bg": "#0b1220",
	"step_fg": "#d1d5db",
	"button_bg": "#1f2937",
	"button_fg": "#e5e7eb",
	"highlight": "#f59e0b",
	"given_bg": "#1e3a5f",
	"given_fg": "#dbeafe",
	"selected": "#334155",
	"related": "#1f2a3b",
	"error": "#f87171",
	"conflict_bg": "#7f1d1d",
	"normal_cell": "#111827",
}

# UI and gameplay messages in two languages.
I18N = {
	"zh": {
		"title": "SudoGlass 桌面版",
		"new_game": "新开一局",
		"custom_input": "自定义录盘",
		"start_solve": "开始解题",
		"auto_solve": "应用求解",
		"undo": "撤销",
		"redo": "重做",
		"check_board": "检查盘面",
		"theme_dark": "深色主题",
		"theme_light": "浅色主题",
		"erase": "清除",
		"hint": "求助一步",
		"method": "讲解解法",
		"answer": "显示答案",
		"status_title": "状态",
		"steps_title": "解法步骤",
		"difficulty_easy": "简单",
		"difficulty_medium": "中等",
		"difficulty_hard": "困难",
		"status_ready": "请选择格子并输入数字。",
		"status_select_number": "已选中数字 {number}，棋盘中相同数字会高亮显示。",
		"status_fixed_no_edit": "题目给定数字不能修改。",
		"status_notes_updated": "已更新候选标记。",
		"status_input_custom": "已录入数字 {number}。",
		"status_correct": "填入 {number} 正确。",
		"status_wrong": "填入 {number} 与答案不一致，可改正或继续推理。",
		"status_completed": "恭喜，已完成整局数独。",
		"status_select_first": "请先选择一个格子。",
		"status_fixed_no_clear": "题目给定数字不能清除。",
		"status_cleared": "已清除该格。",
		"status_undo_empty": "没有可撤销的操作。",
		"status_undo_done": "已撤销上一步。",
		"status_redo_empty": "没有可重做的操作。",
		"status_redo_done": "已重做上一步。",
		"status_board_conflicts": "发现 {count} 个冲突格，请先修正重复数字。",
		"status_board_ok_done": "盘面检查通过：已完整填满且无冲突。",
		"status_board_ok_progress": "盘面检查通过：当前无冲突，还剩 {count} 个空格。",
		"status_theme_dark": "已切换到深色主题。",
		"status_theme_light": "已切换到浅色主题。",
		"status_scale": "界面缩放已设置为 {percent}% 。",
		"status_note_fixed": "题目给定数字不能设置候选。",
		"status_note_input": "候选输入：请输入一个数字；再次输入同数字可取消。",
		"status_new_game": "新游戏开始，难度：{difficulty}。",
		"status_custom_mode": "已进入自定义录盘模式：先填题面，再点开始解题。",
		"status_not_custom_mode": "当前不是自定义录盘模式。",
		"status_min_clues": "自定义题面至少建议填写 17 个已知数。",
		"status_conflict_input": "录入题面存在冲突，请检查重复数字。",
		"status_no_solution": "该题面无解，请调整后重试。",
		"status_multi_solution": "该题面存在多个解，请补充约束后再开始。",
		"status_unsolved_input": "题面无法完成求解，请检查录入。",
		"status_custom_locked": "自定义题面已锁定，可手动解题或使用求助。",
		"status_need_lock_for_hint": "请先点击开始解题，锁定自定义题面。",
		"status_no_step": "当前盘面无法继续推出有效步骤。",
		"status_hint_result": "求助结果：{reason}",
		"status_need_lock_for_method": "请先点击开始解题，再查看解法讲解。",
		"status_no_method": "没有可展示的步骤，可能已完成或盘面冲突。",
		"status_method_count": "已生成 {count} 步解法讲解。",
		"status_need_lock_for_answer": "请先点击开始解题，锁定自定义题面。",
		"status_answer_done": "答案已显示，同时给出 {count} 步解法说明。",
		"step_single": "裸单：第 {row} 行第 {col} 列仅候选 {value}",
		"step_hidden_row": "行隐藏单：数字 {value} 在第 {row} 行只能放第 {col} 列",
		"step_hidden_col": "列隐藏单：数字 {value} 在第 {col} 列只能放第 {row} 行",
		"step_hidden_box": "宫隐藏单：数字 {value} 在宫内只有一个位置",
		"trial_pick": "选取候选最少格：第 {row} 行第 {col} 列，候选 {{{cand}}}。",
		"trial_conflict": "假设 {value}：立即产生行/列/宫冲突，排除。",
		"trial_dead_end": "假设 {value}：推演后出现矛盾（某格无候选），排除。",
		"trial_keep": "假设 {value}：可继续推演到完整解，保留。",
		"trial_final": "仅剩候选 {value} 成立，因此该格确定为 {value}。",
		"trial_fallback": "当前无法一次唯一化，先沿可行分支 {value} 推进。",
		"trial_reason_final": "进阶试探：通过分支排除确定第 {row} 行第 {col} 列为 {value}",
		"trial_reason_fallback": "进阶试探：候选分支评估后推进第 {row} 行第 {col} 列",
	},
	"en": {
		"title": "SudoGlass Desktop",
		"new_game": "New Game",
		"custom_input": "Custom Grid",
		"start_solve": "Start Solving",
		"auto_solve": "Auto Solve",
		"undo": "Undo",
		"redo": "Redo",
		"check_board": "Check Board",
		"theme_dark": "Dark Theme",
		"theme_light": "Light Theme",
		"erase": "Clear",
		"hint": "Hint",
		"method": "Explain",
		"answer": "Show Answer",
		"status_title": "Status",
		"steps_title": "Solve Steps",
		"difficulty_easy": "Easy",
		"difficulty_medium": "Medium",
		"difficulty_hard": "Hard",
		"status_ready": "Select a cell and enter a number.",
		"status_select_number": "Number {number} selected. Matching digits are highlighted.",
		"status_fixed_no_edit": "Given numbers cannot be edited.",
		"status_notes_updated": "Candidate marks updated.",
		"status_input_custom": "Number {number} recorded.",
		"status_correct": "Placed {number} correctly.",
		"status_wrong": "Placed {number} does not match the solution.",
		"status_completed": "Great job! Puzzle completed.",
		"status_select_first": "Select a cell first.",
		"status_fixed_no_clear": "Given numbers cannot be cleared.",
		"status_cleared": "Cell cleared.",
		"status_undo_empty": "Nothing to undo.",
		"status_undo_done": "Undo complete.",
		"status_redo_empty": "Nothing to redo.",
		"status_redo_done": "Redo complete.",
		"status_board_conflicts": "Found {count} conflicting cells. Please fix duplicates.",
		"status_board_ok_done": "Board check passed: filled and conflict-free.",
		"status_board_ok_progress": "Board check passed: no conflicts, {count} empty cells left.",
		"status_theme_dark": "Switched to dark theme.",
		"status_theme_light": "Switched to light theme.",
		"status_scale": "UI scale set to {percent}%.",
		"status_note_fixed": "Given numbers cannot use candidates.",
		"status_note_input": "Candidate input mode: enter one digit; repeat to remove.",
		"status_new_game": "New game started. Difficulty: {difficulty}.",
		"status_custom_mode": "Custom mode enabled: fill clues, then click Start Solving.",
		"status_not_custom_mode": "Not in custom input mode.",
		"status_min_clues": "At least 17 clues are recommended for a valid puzzle.",
		"status_conflict_input": "Input has conflicts. Please check duplicates.",
		"status_no_solution": "This puzzle has no solution.",
		"status_multi_solution": "This puzzle has multiple solutions. Add more clues.",
		"status_unsolved_input": "Unable to solve this custom input.",
		"status_custom_locked": "Custom puzzle locked. You can now solve or ask for hints.",
		"status_need_lock_for_hint": "Click Start Solving first to lock the custom puzzle.",
		"status_no_step": "No valid logical step is available.",
		"status_hint_result": "Hint: {reason}",
		"status_need_lock_for_method": "Click Start Solving before viewing step explanations.",
		"status_no_method": "No explainable steps found.",
		"status_method_count": "Generated {count} explanation steps.",
		"status_need_lock_for_answer": "Click Start Solving first to lock the custom puzzle.",
		"status_answer_done": "Answer revealed with {count} explanation steps.",
		"step_single": "Naked single: row {row}, col {col}, only candidate is {value}",
		"step_hidden_row": "Hidden single in row: digit {value} only fits row {row}, col {col}",
		"step_hidden_col": "Hidden single in column: digit {value} only fits row {row}, col {col}",
		"step_hidden_box": "Hidden single in box: digit {value} has one valid position",
		"trial_pick": "Pick the cell with fewest candidates: row {row}, col {col}, candidates {{{cand}}}.",
		"trial_conflict": "Assume {value}: immediate row/col/box conflict, reject.",
		"trial_dead_end": "Assume {value}: leads to contradiction (a cell has no candidate), reject.",
		"trial_keep": "Assume {value}: can lead to a complete solution, keep.",
		"trial_final": "Only candidate {value} remains valid, so this cell must be {value}.",
		"trial_fallback": "Cannot resolve uniquely in one pass; continue with viable branch {value}.",
		"trial_reason_final": "Advanced trial: branch elimination confirms row {row}, col {col} = {value}",
		"trial_reason_fallback": "Advanced trial: continue with a viable branch at row {row}, col {col}",
	},
}


def tr(lang: str, key: str, **kwargs: object) -> str:
	"""Translate a message key into the selected language and format variables.

	Args:
		lang: Language code ("zh" or "en").
		key: Localization key in I18N.
		**kwargs: Named formatting arguments used by the message template.

	Returns:
		Formatted localized string. Falls back to key if missing.
	"""
	template = I18N.get(lang, I18N["zh"]).get(key, key)
	return template.format(**kwargs)


@dataclass
class Step:
	row: int
	col: int
	value: int
	reason: str
	detail: str = ""


@dataclass
class Snapshot:
	board: list[list[int]]
	notes: list[set[int]]
	selected: tuple[int, int] | None
	highlight_digit: int | None
	step_log: list[Step]


def empty_board() -> list[list[int]]:
	"""Create a new empty 9x9 Sudoku board initialized with zeros."""
	return [[0 for _ in range(SIZE)] for _ in range(SIZE)]


def clone_board(board: list[list[int]]) -> list[list[int]]:
	"""Deep-copy a Sudoku board (row by row)."""
	return [row[:] for row in board]


def box_start(index: int) -> int:
	"""Return the start index (0, 3, 6) of a 3x3 sub-box for a row/column index."""
	return (index // 3) * 3


def is_valid(board: list[list[int]], row: int, col: int, value: int) -> bool:
	"""Check whether placing `value` at (row, col) respects Sudoku constraints.

	The function checks:
	1) Row uniqueness.
	2) Column uniqueness.
	3) 3x3 box uniqueness.
	"""
	for i in range(SIZE):
		if board[row][i] == value or board[i][col] == value:
			return False

	sr = box_start(row)
	sc = box_start(col)
	for r in range(sr, sr + 3):
		for c in range(sc, sc + 3):
			if board[r][c] == value:
				return False

	return True


def has_conflicts(board: list[list[int]]) -> bool:
	"""Return True when current board contains duplicate numbers in any unit.

	Unlike `is_valid`, this function validates the *whole board state* and is
	used for quick conflict checks in custom puzzle input and UI feedback.
	"""
	for r in range(9):
		seen: set[int] = set()
		for c in range(9):
			n = board[r][c]
			if n == 0:
				continue
			if n in seen:
				return True
			seen.add(n)

	for c in range(9):
		seen = set()
		for r in range(9):
			n = board[r][c]
			if n == 0:
				continue
			if n in seen:
				return True
			seen.add(n)

	for br in range(3):
		for bc in range(3):
			seen = set()
			for r in range(br * 3, br * 3 + 3):
				for c in range(bc * 3, bc * 3 + 3):
					n = board[r][c]
					if n == 0:
						continue
					if n in seen:
						return True
					seen.add(n)
	return False


def shuffled_numbers() -> list[int]:
	"""Return digits 1..9 in random order for generation/backtracking branching."""
	arr = [1, 2, 3, 4, 5, 6, 7, 8, 9]
	random.shuffle(arr)
	return arr


def fill_board(board: list[list[int]]) -> bool:
	"""Fill an empty board into a full valid Sudoku solution via backtracking.

	Returns:
		True when a complete solution is found and written into `board`.
	"""
	for row in range(SIZE):
		for col in range(SIZE):
			if board[row][col] == 0:
				for num in shuffled_numbers():
					if is_valid(board, row, col, num):
						board[row][col] = num
						if fill_board(board):
							return True
						board[row][col] = 0
				return False
	return True


def solve_board(board: list[list[int]]) -> list[list[int]] | None:
	# Backtracking solver with minimum-candidate heuristic for faster branching.
	best = None
	for r in range(9):
		for c in range(9):
			if board[r][c] != 0:
				continue
			candidates = [n for n in range(1, 10) if is_valid(board, r, c, n)]
			if not candidates:
				return None
			if best is None or len(candidates) < len(best[2]):
				best = (r, c, candidates)

	if best is None:
		return clone_board(board)

	row, col, candidates = best
	for n in candidates:
		board[row][col] = n
		solved = solve_board(board)
		if solved is not None:
			return solved
		board[row][col] = 0
	return None


def count_solutions(board: list[list[int]], limit: int = 2) -> int:
	"""Count number of solutions up to a specified limit.

	This is used to verify puzzle uniqueness. For performance reasons, counting
	stops early once `limit` is reached.
	"""
	found = 0

	def _solve() -> None:
		nonlocal found
		if found >= limit:
			return

		for row in range(SIZE):
			for col in range(SIZE):
				if board[row][col] == 0:
					for num in range(1, 10):
						if is_valid(board, row, col, num):
							board[row][col] = num
							_solve()
							board[row][col] = 0
					return
		found += 1

	_solve()
	return found


def generate_puzzle(difficulty: str) -> tuple[list[list[int]], list[list[int]]]:
	"""Generate a puzzle/solution pair according to difficulty.

	Strategy:
	1) Generate a complete solved board.
	2) Remove numbers in random order.
	3) Keep a removal only if puzzle still has a unique solution.
	"""
	full = empty_board()
	fill_board(full)
	puzzle = clone_board(full)

	target_removals = DIFFICULTIES[difficulty]["removals"]
	cells = list(range(81))
	random.shuffle(cells)

	removed = 0
	for idx in cells:
		if removed >= target_removals:
			break
		row, col = divmod(idx, 9)
		backup = puzzle[row][col]
		puzzle[row][col] = 0
		if count_solutions(clone_board(puzzle), 2) != 1:
			puzzle[row][col] = backup
		else:
			removed += 1

	return puzzle, full


def board_to_candidates(board: list[list[int]]) -> list[list[list[int]]]:
	"""Compute candidates for each empty cell on current board state."""
	candidates = [[[] for _ in range(9)] for _ in range(9)]
	for r in range(9):
		for c in range(9):
			if board[r][c] != 0:
				continue
			candidates[r][c] = [n for n in range(1, 10) if is_valid(board, r, c, n)]
	return candidates


def find_trial_step_with_details(board: list[list[int]], lang: str) -> Step | None:
	"""Produce an advanced trial step with human-readable branch reasoning.

	When direct logical rules are insufficient, this function selects the cell
	with fewest candidates, evaluates assumptions branch-by-branch, and returns
	a step plus detailed explanation lines for the UI panel.
	"""
	candidates = board_to_candidates(board)
	best = None

	for r in range(9):
		for c in range(9):
			if board[r][c] != 0:
				continue
			cand = candidates[r][c]
			if len(cand) == 0:
				return None
			if best is None or len(cand) < len(best[2]):
				best = (r, c, cand[:])

	if best is None:
		return None

	row, col, cand = best
	lines = [tr(lang, "trial_pick", row=row + 1, col=col + 1, cand=",".join(map(str, cand)))]
	valid = []

	for n in cand:
		trial = clone_board(board)
		trial[row][col] = n
		if has_conflicts(trial):
			lines.append(tr(lang, "trial_conflict", value=n))
			continue
		solved = solve_board(clone_board(trial))
		if solved is None:
			lines.append(tr(lang, "trial_dead_end", value=n))
		else:
			lines.append(tr(lang, "trial_keep", value=n))
			valid.append(n)

	if len(valid) == 1:
		value = valid[0]
		lines.append(tr(lang, "trial_final", value=value))
		return Step(
			row=row,
			col=col,
			value=value,
			reason=tr(lang, "trial_reason_final", row=row + 1, col=col + 1, value=value),
			detail="\n".join(lines),
		)

	fallback = valid[0] if valid else cand[0]
	lines.append(tr(lang, "trial_fallback", value=fallback))
	return Step(
		row=row,
		col=col,
		value=fallback,
		reason=tr(lang, "trial_reason_fallback", row=row + 1, col=col + 1),
		detail="\n".join(lines),
	)


def next_logical_step(board: list[list[int]], lang: str) -> Step | None:
	"""Return next solvable logical step for current board.

	Order of techniques:
	1) Naked single
	2) Hidden single in row
	3) Hidden single in column
	4) Hidden single in box
	5) Advanced trial step with explanation
	"""
	candidates = board_to_candidates(board)

	for r in range(9):
		for c in range(9):
			if board[r][c] == 0 and len(candidates[r][c]) == 1:
				value = candidates[r][c][0]
				return Step(r, c, value, tr(lang, "step_single", row=r + 1, col=c + 1, value=value))

	for r in range(9):
		for n in range(1, 10):
			spots = [c for c in range(9) if board[r][c] == 0 and n in candidates[r][c]]
			if len(spots) == 1:
				c = spots[0]
				return Step(r, c, n, tr(lang, "step_hidden_row", row=r + 1, col=c + 1, value=n))

	for c in range(9):
		for n in range(1, 10):
			spots = [r for r in range(9) if board[r][c] == 0 and n in candidates[r][c]]
			if len(spots) == 1:
				r = spots[0]
				return Step(r, c, n, tr(lang, "step_hidden_col", row=r + 1, col=c + 1, value=n))

	for br in range(3):
		for bc in range(3):
			for n in range(1, 10):
				spots = []
				for r in range(br * 3, br * 3 + 3):
					for c in range(bc * 3, bc * 3 + 3):
						if board[r][c] == 0 and n in candidates[r][c]:
							spots.append((r, c))
				if len(spots) == 1:
					r, c = spots[0]
					return Step(r, c, n, tr(lang, "step_hidden_box", value=n))

	return find_trial_step_with_details(board, lang)


def is_solved(board: list[list[int]]) -> bool:
	"""Return True if board has no empty cells left."""
	return all(board[r][c] != 0 for r in range(9) for c in range(9))


def build_solve_steps(board: list[list[int]], lang: str) -> list[Step]:
	"""Build a full sequence of explainable steps from current board to solved.

	The routine repeatedly asks for the next logical step and applies it on a
	temporary copy. A guard limit avoids infinite loops in edge cases.
	"""
	temp = clone_board(board)
	steps: list[Step] = []
	guard = 0
	while not is_solved(temp) and guard < 200:
		step = next_logical_step(temp, lang)
		if step is None:
			break
		temp[step.row][step.col] = step.value
		steps.append(step)
		guard += 1
	return steps


class SudokuApp:
	"""Main Tkinter application class for interactive Sudoku gameplay."""
	def __init__(self) -> None:
		"""Initialize app state, build UI, bind events, and start first game."""
		self.root = tk.Tk()
		self.root.title("SudoGlass Desktop")
		self.root.geometry("1180x840")
		self.root.configure(bg=LIGHT_THEME["window"])

		self.difficulty_key = "medium"
		self.difficulty_var = tk.StringVar(value="")
		self.lang = "zh"
		self.lang_var = tk.StringVar(value="中文")
		self.scale_var = tk.StringVar(value="100%")
		self.status_var = tk.StringVar(value=tr(self.lang, "status_ready"))
		self.dark_mode = False
		self.ui_scale = 1.0
		self.custom_input_mode = False
		self.elapsed_seconds = 0
		self.timer_job: str | None = None
		self.history: list[Snapshot] = []
		self.redo_history: list[Snapshot] = []

		self.board = empty_board()
		self.puzzle = empty_board()
		self.solution = empty_board()
		self.fixed = [False] * 81
		self.notes = [set() for _ in range(81)]
		self.step_log: list[Step] = []

		self.selected: tuple[int, int] | None = None
		self.highlight_digit: int | None = None
		self.note_input_target: tuple[int, int] | None = None

		self.cell_buttons: list[list[tk.Button]] = []
		self.num_buttons: dict[int, tk.Button] = {}
		self.tool_buttons: list[tk.Button] = []

		self._build_ui()
		self._bind_keys()
		self.apply_theme()
		self.new_game()

	def _build_ui(self) -> None:
		"""Construct all UI widgets and keep references for runtime updates.

		Widgets are grouped into:
		- Top bar: language, difficulty, game controls, theme/scale.
		- Left: board and number/tool controls.
		- Right: status and explanation steps.
		"""
		self.top = tk.Frame(self.root, bg=LIGHT_THEME["window"])
		top = self.top
		top.pack(fill="x", padx=18, pady=(14, 8))

		self.title_label = tk.Label(
			top,
			text=tr(self.lang, "title"),
			bg=LIGHT_THEME["window"],
			fg=LIGHT_THEME["ink"],
			font=("Segoe UI", 20, "bold"),
		)
		self.title_label.pack(side="left")

		self.timer_var = tk.StringVar(value="00:00")
		self.timer_label = tk.Label(
			top,
			textvariable=self.timer_var,
			bg=LIGHT_THEME["window"],
			fg=LIGHT_THEME["ink"],
			font=("Consolas", 16, "bold"),
		)
		self.timer_label.pack(side="left", padx=(18, 0))

		self.controls = tk.Frame(top, bg=LIGHT_THEME["window"])
		controls = self.controls
		controls.pack(side="right")

		self.lang_combo = ttk.Combobox(
			controls,
			width=8,
			state="readonly",
			values=["中文", "English"],
			textvariable=self.lang_var,
		)
		self.lang_combo.pack(side="left", padx=4)
		self.lang_combo.bind("<<ComboboxSelected>>", self.on_language_changed)

		self.difficulty_combo = ttk.Combobox(
			controls,
			width=8,
			state="readonly",
			values=self.get_difficulty_values(),
			textvariable=self.difficulty_var,
		)
		self.difficulty_combo.pack(side="left", padx=4)
		self.difficulty_combo.bind("<<ComboboxSelected>>", self.on_difficulty_changed)

		self.btn_new_game = self._make_btn(controls, tr(self.lang, "new_game"), self.new_game, "#2a85ff", "#ffffff")
		self.btn_new_game.pack(side="left", padx=4)
		btn_custom = self._make_btn(controls, tr(self.lang, "custom_input"), self.start_custom_input_mode)
		btn_custom.pack(side="left", padx=4)
		self.btn_custom = btn_custom
		self.tool_buttons.append(btn_custom)
		btn_start = self._make_btn(controls, tr(self.lang, "start_solve"), self.lock_custom_puzzle_for_play)
		btn_start.pack(side="left", padx=4)
		self.btn_start = btn_start
		self.tool_buttons.append(btn_start)
		btn_auto = self._make_btn(controls, tr(self.lang, "auto_solve"), self.auto_solve_current_puzzle)
		btn_auto.pack(side="left", padx=4)
		self.btn_auto = btn_auto
		self.tool_buttons.append(btn_auto)
		btn_undo = self._make_btn(controls, tr(self.lang, "undo"), self.undo)
		btn_undo.pack(side="left", padx=4)
		self.btn_undo = btn_undo
		self.tool_buttons.append(btn_undo)
		btn_redo = self._make_btn(controls, tr(self.lang, "redo"), self.redo)
		btn_redo.pack(side="left", padx=4)
		self.btn_redo = btn_redo
		self.tool_buttons.append(btn_redo)
		btn_check = self._make_btn(controls, tr(self.lang, "check_board"), self.check_board)
		btn_check.pack(side="left", padx=4)
		self.btn_check = btn_check
		self.tool_buttons.append(btn_check)

		self.theme_btn = self._make_btn(controls, tr(self.lang, "theme_dark"), self.toggle_theme)
		self.theme_btn.pack(side="left", padx=(8, 4))
		self.tool_buttons.append(self.theme_btn)

		self.scale_combo = ttk.Combobox(
			controls,
			width=6,
			state="readonly",
			values=["90%", "100%", "110%", "125%"],
			textvariable=self.scale_var,
		)
		self.scale_combo.pack(side="left", padx=4)
		self.scale_combo.bind("<<ComboboxSelected>>", self.on_scale_changed)

		self.body = tk.Frame(self.root, bg=LIGHT_THEME["window"])
		body = self.body
		body.pack(fill="both", expand=True, padx=18, pady=(4, 12))

		self.left = tk.Frame(body, bg=LIGHT_THEME["window"])
		left = self.left
		left.pack(side="left", fill="both", expand=True)

		self.board_frame = tk.Frame(left, bg=LIGHT_THEME["board_border"], bd=2)
		board_frame = self.board_frame
		board_frame.pack(side="left", padx=(0, 14), pady=8)

		for r in range(9):
			row_widgets: list[tk.Button] = []
			for c in range(9):
				btn = tk.Button(
					board_frame,
					text="",
					width=4,
					height=2,
					font=("Segoe UI", 16, "bold"),
					relief="flat",
					command=lambda rr=r, cc=c: self.select_cell(rr, cc),
					bg="#ffffff",
					fg="#1f2937",
					activebackground="#dbeafe",
				)
				btn.bind("<Button-3>", lambda event, rr=r, cc=c: self.on_cell_right_click(rr, cc))
				padx = (2, 4) if c in (2, 5) else (2, 2)
				pady = (2, 4) if r in (2, 5) else (2, 2)
				btn.grid(row=r, column=c, padx=padx, pady=pady, sticky="nsew")
				row_widgets.append(btn)
			self.cell_buttons.append(row_widgets)

		for i in range(9):
			board_frame.grid_rowconfigure(i, weight=1)
			board_frame.grid_columnconfigure(i, weight=1)

		self.tools = tk.Frame(left, bg=LIGHT_THEME["panel_alt"], bd=1, relief="solid")
		tools = self.tools
		tools.pack(side="left", fill="y", padx=(0, 8), pady=8)

		btn_erase = self._make_btn(tools, tr(self.lang, "erase"), self.erase_selected)
		btn_erase.pack(fill="x", padx=8, pady=(8, 6))
		self.btn_erase = btn_erase
		self.tool_buttons.append(btn_erase)

		self.pad = tk.Frame(tools, bg=LIGHT_THEME["panel_alt"])
		pad = self.pad
		pad.pack(padx=8, pady=8)
		for n in range(1, 10):
			btn = self._make_btn(
				pad,
				str(n),
				lambda val=n: self.place_number(val),
				width=4,
				font=("Segoe UI", 12, "bold"),
			)
			btn.grid(row=(n - 1) // 3, column=(n - 1) % 3, padx=4, pady=4)
			self.num_buttons[n] = btn

		btn_hint = self._make_btn(tools, tr(self.lang, "hint"), self.help_one_step)
		btn_hint.pack(fill="x", padx=8, pady=6)
		self.btn_hint = btn_hint
		self.tool_buttons.append(btn_hint)
		btn_method = self._make_btn(tools, tr(self.lang, "method"), self.show_method_only)
		btn_method.pack(fill="x", padx=8, pady=6)
		self.btn_method = btn_method
		self.tool_buttons.append(btn_method)
		btn_answer = self._make_btn(tools, tr(self.lang, "answer"), self.reveal_answer_with_method)
		btn_answer.pack(fill="x", padx=8, pady=(6, 10))
		self.btn_answer = btn_answer
		self.tool_buttons.append(btn_answer)

		self.right = tk.Frame(body, bg=LIGHT_THEME["panel"], bd=1, relief="solid")
		right = self.right
		right.pack(side="right", fill="both", expand=False, padx=(8, 0), pady=8)

		self.status_title = tk.Label(
			right, text=tr(self.lang, "status_title"), bg=LIGHT_THEME["panel"], fg=LIGHT_THEME["ink"], font=("Segoe UI", 13, "bold")
		)
		self.status_title.pack(
			anchor="w", padx=10, pady=(10, 4)
		)
		self.status_label = tk.Label(
			right,
			textvariable=self.status_var,
			bg=LIGHT_THEME["panel"],
			fg=LIGHT_THEME["ink_soft"],
			justify="left",
			wraplength=340,
			font=("Segoe UI", 11),
		)
		self.status_label.pack(anchor="w", padx=10)

		self.steps_title = tk.Label(
			right, text=tr(self.lang, "steps_title"), bg=LIGHT_THEME["panel"], fg=LIGHT_THEME["ink"], font=("Segoe UI", 13, "bold")
		)
		self.steps_title.pack(
			anchor="w", padx=10, pady=(10, 4)
		)
		self.steps_text = tk.Text(
			right,
			width=44,
			height=36,
			wrap="word",
			font=("Consolas", 10),
			bg=LIGHT_THEME["step_bg"],
			fg=LIGHT_THEME["step_fg"],
			relief="flat",
		)
		self.steps_text.pack(fill="both", expand=True, padx=10, pady=(0, 10))
		self.steps_text.configure(state="disabled")

	def _bind_keys(self) -> None:
		"""Bind keyboard shortcuts for number input, clear, undo/redo."""
		self.root.bind("<Key>", self.on_key)

	@staticmethod
	def _make_btn(
		parent: tk.Widget,
		text: str,
		cmd,
		bg: str = "#ffffff",
		fg: str = "#1f2937",
		width: int = 10,
		font: tuple[str, int, str] = ("Segoe UI", 10, "bold"),
	) -> tk.Button:
		return tk.Button(
			parent,
			text=text,
			command=cmd,
			bg=bg,
			fg=fg,
			activebackground="#dbeafe",
			relief="flat",
			width=width,
			font=font,
			cursor="hand2",
		)

	def set_status(self, text: str) -> None:
		"""Update the one-line status message shown on the right panel."""
		self.status_var.set(text)

	def on_language_changed(self, _event: tk.Event | None = None) -> None:
		"""Switch UI language and refresh all labels/messages to new locale."""
		self.lang = "en" if self.lang_var.get() == "English" else "zh"
		self.apply_localized_text()
		self.set_status(tr(self.lang, "status_ready"))

	def apply_localized_text(self) -> None:
		# Refresh all visible labels/buttons when language changes.
		self.title_label.configure(text=tr(self.lang, "title"))
		self.btn_new_game.configure(text=tr(self.lang, "new_game"))
		self.btn_custom.configure(text=tr(self.lang, "custom_input"))
		self.btn_start.configure(text=tr(self.lang, "start_solve"))
		self.btn_auto.configure(text=tr(self.lang, "auto_solve"))
		self.btn_undo.configure(text=tr(self.lang, "undo"))
		self.btn_redo.configure(text=tr(self.lang, "redo"))
		self.btn_check.configure(text=tr(self.lang, "check_board"))
		self.btn_erase.configure(text=tr(self.lang, "erase"))
		self.btn_hint.configure(text=tr(self.lang, "hint"))
		self.btn_method.configure(text=tr(self.lang, "method"))
		self.btn_answer.configure(text=tr(self.lang, "answer"))
		self.status_title.configure(text=tr(self.lang, "status_title"))
		self.steps_title.configure(text=tr(self.lang, "steps_title"))
		self.theme_btn.configure(text=tr(self.lang, "theme_light" if self.dark_mode else "theme_dark"))
		self.refresh_difficulty_combo()

	def get_difficulty_values(self) -> list[str]:
		"""Return localized difficulty labels for combobox display."""
		return [tr(self.lang, f"difficulty_{key}") for key in ("easy", "medium", "hard")]

	def difficulty_key_from_display(self, text: str) -> str:
		"""Map displayed difficulty text back to internal key (easy/medium/hard)."""
		for key in ("easy", "medium", "hard"):
			if text == key or text == tr(self.lang, f"difficulty_{key}"):
				return key
		return self.difficulty_key

	def refresh_difficulty_combo(self) -> None:
		"""Refresh difficulty combo values and keep current selection localized."""
		self.difficulty_combo.configure(values=self.get_difficulty_values())
		self.difficulty_var.set(tr(self.lang, f"difficulty_{self.difficulty_key}"))

	def on_difficulty_changed(self, _event: tk.Event | None = None) -> None:
		"""Handle user changing difficulty from dropdown."""
		self.difficulty_key = self.difficulty_key_from_display(self.difficulty_var.get())
		self.difficulty_var.set(tr(self.lang, f"difficulty_{self.difficulty_key}"))

	def current_theme(self) -> dict[str, str]:
		"""Return currently active color palette (light or dark)."""
		return DARK_THEME if self.dark_mode else LIGHT_THEME

	def apply_theme(self) -> None:
		"""Apply current theme colors to all major widgets."""
		theme = self.current_theme()
		self.root.configure(bg=theme["window"])
		self.top.configure(bg=theme["window"])
		self.controls.configure(bg=theme["window"])
		self.body.configure(bg=theme["window"])
		self.left.configure(bg=theme["window"])
		self.board_frame.configure(bg=theme["board_border"])
		self.tools.configure(bg=theme["panel_alt"])
		self.pad.configure(bg=theme["panel_alt"])
		self.right.configure(bg=theme["panel"])

		self.title_label.configure(bg=theme["window"], fg=theme["ink"])
		self.timer_label.configure(bg=theme["window"], fg=theme["ink"])
		self.status_title.configure(bg=theme["panel"], fg=theme["ink"])
		self.status_label.configure(bg=theme["panel"], fg=theme["ink_soft"])
		self.steps_title.configure(bg=theme["panel"], fg=theme["ink"])
		self.steps_text.configure(bg=theme["step_bg"], fg=theme["step_fg"], insertbackground=theme["ink"])

		for btn in self.tool_buttons:
			btn.configure(bg=theme["button_bg"], fg=theme["button_fg"], activebackground=theme["related"])

		for btn in self.num_buttons.values():
			btn.configure(bg=theme["button_bg"], fg=theme["button_fg"], activebackground=theme["related"])

		self.theme_btn.configure(text=tr(self.lang, "theme_light" if self.dark_mode else "theme_dark"))
		self.render_board()

	def format_time(self) -> str:
		"""Format elapsed seconds into mm:ss string."""
		mins, secs = divmod(self.elapsed_seconds, 60)
		return f"{mins:02d}:{secs:02d}"

	def reset_timer(self) -> None:
		"""Stop and reset game timer to zero."""
		self.stop_timer()
		self.elapsed_seconds = 0
		self.timer_var.set(self.format_time())

	def tick_timer(self) -> None:
		"""Timer callback: increment time and schedule next tick."""
		self.elapsed_seconds += 1
		self.timer_var.set(self.format_time())
		self.timer_job = self.root.after(1000, self.tick_timer)

	def start_timer(self) -> None:
		"""Start timer loop if not already running."""
		if self.timer_job is None:
			self.timer_job = self.root.after(1000, self.tick_timer)

	def stop_timer(self) -> None:
		"""Stop timer loop safely when game ends or resets."""
		if self.timer_job is not None:
			self.root.after_cancel(self.timer_job)
			self.timer_job = None

	def clone_notes(self) -> list[set[int]]:
		"""Deep-copy candidate note sets for snapshot/history."""
		return [set(items) for items in self.notes]

	def push_history(self) -> None:
		# Snapshot current interactive state before a user-visible mutation.
		snapshot = Snapshot(
			board=clone_board(self.board),
			notes=self.clone_notes(),
			selected=self.selected,
			highlight_digit=self.highlight_digit,
			step_log=list(self.step_log),
		)
		self.history.append(snapshot)
		self.redo_history.clear()

	def restore_snapshot(self, snapshot: Snapshot) -> None:
		"""Restore board, notes, selection, and step log from a saved snapshot."""
		self.board = clone_board(snapshot.board)
		self.notes = [set(items) for items in snapshot.notes]
		self.selected = snapshot.selected
		self.highlight_digit = snapshot.highlight_digit
		self.step_log = list(snapshot.step_log)
		self.note_input_target = None
		self.render_steps(self.step_log)
		self.render_board()

	def undo(self) -> None:
		"""Undo one operation by restoring the previous snapshot."""
		if not self.history:
			self.set_status(tr(self.lang, "status_undo_empty"))
			return
		current = Snapshot(
			board=clone_board(self.board),
			notes=self.clone_notes(),
			selected=self.selected,
			highlight_digit=self.highlight_digit,
			step_log=list(self.step_log),
		)
		self.redo_history.append(current)
		snapshot = self.history.pop()
		self.restore_snapshot(snapshot)
		self.set_status(tr(self.lang, "status_undo_done"))

	def redo(self) -> None:
		"""Redo one undone operation by replaying a snapshot."""
		if not self.redo_history:
			self.set_status(tr(self.lang, "status_redo_empty"))
			return
		current = Snapshot(
			board=clone_board(self.board),
			notes=self.clone_notes(),
			selected=self.selected,
			highlight_digit=self.highlight_digit,
			step_log=list(self.step_log),
		)
		self.history.append(current)
		snapshot = self.redo_history.pop()
		self.restore_snapshot(snapshot)
		self.set_status(tr(self.lang, "status_redo_done"))

	def find_conflicting_cells(self) -> set[tuple[int, int]]:
		# Collect all cells that violate row/column/box uniqueness constraints.
		conflicts: set[tuple[int, int]] = set()

		for r in range(9):
			positions: dict[int, list[tuple[int, int]]] = {}
			for c in range(9):
				n = self.board[r][c]
				if n == 0:
					continue
				positions.setdefault(n, []).append((r, c))
			for pos in positions.values():
				if len(pos) > 1:
					conflicts.update(pos)

		for c in range(9):
			positions = {}
			for r in range(9):
				n = self.board[r][c]
				if n == 0:
					continue
				positions.setdefault(n, []).append((r, c))
			for pos in positions.values():
				if len(pos) > 1:
					conflicts.update(pos)

		for br in range(3):
			for bc in range(3):
				positions = {}
				for r in range(br * 3, br * 3 + 3):
					for c in range(bc * 3, bc * 3 + 3):
						n = self.board[r][c]
						if n == 0:
							continue
						positions.setdefault(n, []).append((r, c))
				for pos in positions.values():
					if len(pos) > 1:
						conflicts.update(pos)

		return conflicts

	def check_board(self) -> None:
		"""Validate current board and report conflicts/remaining cells."""
		conflicts = self.find_conflicting_cells()
		empty_cells = sum(1 for r in range(9) for c in range(9) if self.board[r][c] == 0)
		if conflicts:
			self.set_status(tr(self.lang, "status_board_conflicts", count=len(conflicts)))
		elif empty_cells == 0:
			self.set_status(tr(self.lang, "status_board_ok_done"))
		else:
			self.set_status(tr(self.lang, "status_board_ok_progress", count=empty_cells))
		self.render_board()

	def toggle_theme(self) -> None:
		"""Toggle between light and dark themes."""
		self.dark_mode = not self.dark_mode
		self.apply_theme()
		self.set_status(tr(self.lang, "status_theme_dark" if self.dark_mode else "status_theme_light"))

	def on_scale_changed(self, _event: tk.Event | None = None) -> None:
		"""Update UI scaling and dependent font sizes from combobox percentage."""
		text = self.scale_var.get().strip().replace("%", "")
		try:
			percent = int(text)
		except ValueError:
			percent = 100
		percent = max(80, min(150, percent))
		self.ui_scale = percent / 100
		self.root.tk.call("tk", "scaling", self.ui_scale)
		steps_font_size = max(9, int(10 * self.ui_scale))
		status_font_size = max(10, int(11 * self.ui_scale))
		self.steps_text.configure(font=("Consolas", steps_font_size))
		self.status_label.configure(font=("Segoe UI", status_font_size))
		self.timer_label.configure(font=("Consolas", max(12, int(16 * self.ui_scale)), "bold"))
		self.render_board()
		self.set_status(tr(self.lang, "status_scale", percent=percent))

	def render_steps(self, steps: list[Step]) -> None:
		"""Render explainable solving steps in the right-side text panel."""
		self.steps_text.configure(state="normal")
		self.steps_text.delete("1.0", tk.END)
		for i, step in enumerate(steps, start=1):
			self.steps_text.insert(tk.END, f"{i}. {step.reason} -> 填入 {step.value}\n")
			if step.detail:
				self.steps_text.insert(tk.END, f"{step.detail}\n")
			self.steps_text.insert(tk.END, "\n")
		self.steps_text.configure(state="disabled")

	def cell_index(self, row: int, col: int) -> int:
		"""Convert (row, col) coordinates to flattened index [0..80]."""
		return row * 9 + col

	def select_cell(self, row: int, col: int) -> None:
		"""Handle normal left-click selection and related highlighting refresh."""
		self.selected = (row, col)
		self.note_input_target = None
		self.highlight_digit = self.board[row][col] if self.board[row][col] != 0 else self.highlight_digit
		self.render_board()

	def on_cell_right_click(self, row: int, col: int) -> None:
		idx = self.cell_index(row, col)
		if self.fixed[idx]:
			self.set_status(tr(self.lang, "status_note_fixed"))
			return
		self.selected = (row, col)
		# Right-click enables one-shot candidate entry for the selected cell.
		self.note_input_target = (row, col)
		self.highlight_digit = None
		self.render_board()
		self.set_status(tr(self.lang, "status_note_input"))

	def render_board(self) -> None:
		"""Render all 81 cells based on values, notes, theme, and interaction state.

		This method centralizes visual logic for:
		- fixed/selected/related states
		- same-number highlight
		- conflict highlight
		- one-shot note target emphasis
		- wrong-input highlighting against solution
		"""
		theme = self.current_theme()
		conflicts = self.find_conflicting_cells()
		for r in range(9):
			for c in range(9):
				btn = self.cell_buttons[r][c]
				idx = self.cell_index(r, c)
				value = self.board[r][c]
				notes = self.notes[idx]

				text = str(value) if value != 0 else ""
				if value == 0 and notes:
					text = " ".join(str(x) for x in sorted(notes))

				bg = theme["normal_cell"]
				fg = theme["ink"]
				base = max(12, int(16 * self.ui_scale))
				note_size = max(8, int(9 * self.ui_scale))
				font = ("Segoe UI", base, "bold")

				if self.fixed[idx]:
					bg = theme["given_bg"]
					fg = theme["given_fg"]
				if self.selected == (r, c):
					bg = theme["selected"]
				elif self.selected is not None:
					sr, sc = self.selected
					same_box = box_start(sr) == box_start(r) and box_start(sc) == box_start(c)
					if sr == r or sc == c or same_box:
						bg = theme["related"]

				if self.highlight_digit is not None and value == self.highlight_digit:
					bg = theme["highlight"]

				if (r, c) in conflicts and value != 0:
					bg = theme["conflict_bg"]

				relief = "flat"
				bd = 1
				if self.note_input_target == (r, c):
					# One-shot note input target: emphasize with visible border and tint.
					relief = "solid"
					bd = 2
					bg = theme["selected"]

				if value == 0 and notes:
					font = ("Segoe UI", note_size, "normal")

				if (not self.custom_input_mode) and (not self.fixed[idx]) and value != 0:
					if self.solution and value != self.solution[r][c]:
						fg = theme["error"]

				btn.configure(text=text, bg=bg, fg=fg, font=font, relief=relief, bd=bd)

	def place_number(self, number: int) -> None:
		"""Handle number-pad/keyboard input for value placement or note toggle.

		Behavior depends on context:
		- no selected cell: only set highlight digit
		- note target active: add/remove one candidate mark
		- normal mode: place definitive value and validate status
		"""
		self.highlight_digit = number
		if self.selected is None:
			self.render_board()
			self.set_status(tr(self.lang, "status_select_number", number=number))
			return

		r, c = self.selected
		idx = self.cell_index(r, c)

		if self.fixed[idx]:
			self.set_status(tr(self.lang, "status_fixed_no_edit"))
			self.render_board()
			return

		self.push_history()

		if self.note_input_target == (r, c):
			if number in self.notes[idx]:
				self.notes[idx].remove(number)
			else:
				self.notes[idx].add(number)
			self.note_input_target = None
			self.render_board()
			self.set_status(tr(self.lang, "status_notes_updated"))
			return

		self.board[r][c] = number
		self.notes[idx].clear()
		self.note_input_target = None

		if self.custom_input_mode:
			self.set_status(tr(self.lang, "status_input_custom", number=number))
		elif self.solution and number == self.solution[r][c]:
			self.set_status(tr(self.lang, "status_correct", number=number))
		else:
			self.set_status(tr(self.lang, "status_wrong", number=number))

		if is_solved(self.board):
			self.stop_timer()
			self.set_status(tr(self.lang, "status_completed"))

		self.render_board()

	def erase_selected(self) -> None:
		"""Clear value and notes from selected editable cell."""
		if self.selected is None:
			self.set_status(tr(self.lang, "status_select_first"))
			return

		r, c = self.selected
		idx = self.cell_index(r, c)
		if self.fixed[idx]:
			self.set_status(tr(self.lang, "status_fixed_no_clear"))
			return

		self.push_history()

		self.board[r][c] = 0
		self.notes[idx].clear()
		self.note_input_target = None
		self.render_board()
		self.set_status(tr(self.lang, "status_cleared"))

	def new_game(self) -> None:
		"""Start a newly generated puzzle and reset runtime state."""
		difficulty = self.difficulty_key_from_display(self.difficulty_var.get())
		if difficulty not in DIFFICULTIES:
			difficulty = "medium"
		self.difficulty_key = difficulty
		self.refresh_difficulty_combo()

		puzzle, solution = generate_puzzle(difficulty)
		self.puzzle = puzzle
		self.solution = solution
		self.board = clone_board(puzzle)
		self.fixed = [puzzle[r][c] != 0 for r in range(9) for c in range(9)]
		self.notes = [set() for _ in range(81)]
		self.step_log = []
		self.selected = None
		self.highlight_digit = None
		self.note_input_target = None
		self.custom_input_mode = False
		self.history = []
		self.redo_history = []
		self.reset_timer()
		self.start_timer()
		self.render_steps([])
		self.render_board()
		diff_label = tr(self.lang, f"difficulty_{difficulty}")
		self.set_status(tr(self.lang, "status_new_game", difficulty=diff_label))

	def start_custom_input_mode(self) -> None:
		"""Enter custom puzzle input mode with an empty editable board."""
		self.board = empty_board()
		self.puzzle = empty_board()
		self.solution = empty_board()
		self.fixed = [False] * 81
		self.notes = [set() for _ in range(81)]
		self.step_log = []
		self.selected = None
		self.highlight_digit = None
		self.note_input_target = None
		self.custom_input_mode = True
		self.history = []
		self.redo_history = []
		self.reset_timer()
		self.start_timer()
		self.render_steps([])
		self.render_board()
		self.set_status(tr(self.lang, "status_custom_mode"))

	def lock_custom_puzzle_for_play(self) -> bool:
		"""Validate and lock custom input board before normal gameplay.

		Checks include:
		- minimum clue recommendation
		- no conflicts
		- solvable and unique solution
		"""
		if not self.custom_input_mode:
			self.set_status(tr(self.lang, "status_not_custom_mode"))
			return False

		clues = sum(1 for r in range(9) for c in range(9) if self.board[r][c] != 0)
		if clues < 17:
			self.set_status(tr(self.lang, "status_min_clues"))
			return False

		if has_conflicts(self.board):
			self.set_status(tr(self.lang, "status_conflict_input"))
			return False

		puzzle = clone_board(self.board)
		count = count_solutions(clone_board(puzzle), 2)
		if count == 0:
			self.set_status(tr(self.lang, "status_no_solution"))
			return False
		if count > 1:
			self.set_status(tr(self.lang, "status_multi_solution"))
			return False

		solved = solve_board(clone_board(puzzle))
		if solved is None:
			self.set_status(tr(self.lang, "status_unsolved_input"))
			return False

		self.puzzle = puzzle
		self.solution = solved
		self.board = clone_board(puzzle)
		self.fixed = [puzzle[r][c] != 0 for r in range(9) for c in range(9)]
		self.notes = [set() for _ in range(81)]
		self.step_log = []
		self.custom_input_mode = False
		self.note_input_target = None
		self.history = []
		self.redo_history = []
		self.reset_timer()
		self.start_timer()
		self.render_steps([])
		self.render_board()
		self.set_status(tr(self.lang, "status_custom_locked"))
		return True

	def help_one_step(self) -> None:
		"""Apply exactly one logical solving step and append explanation."""
		if self.custom_input_mode:
			self.set_status(tr(self.lang, "status_need_lock_for_hint"))
			return
		step = next_logical_step(self.board, self.lang)
		if step is None:
			self.set_status(tr(self.lang, "status_no_step"))
			return
		self.push_history()
		self.board[step.row][step.col] = step.value
		self.notes[self.cell_index(step.row, step.col)].clear()
		self.step_log.append(step)
		self.render_steps(self.step_log)
		self.render_board()
		self.set_status(tr(self.lang, "status_hint_result", reason=step.reason))

	def show_method_only(self) -> None:
		"""Generate and display complete explainable solving steps from current board."""
		if self.custom_input_mode:
			self.set_status(tr(self.lang, "status_need_lock_for_method"))
			return
		steps = build_solve_steps(self.board, self.lang)
		if not steps:
			self.set_status(tr(self.lang, "status_no_method"))
			return
		self.step_log = steps
		self.render_steps(steps)
		self.set_status(tr(self.lang, "status_method_count", count=len(steps)))

	def reveal_answer_with_method(self) -> None:
		"""Reveal final solution and display generated explanation steps."""
		if self.custom_input_mode:
			self.set_status(tr(self.lang, "status_need_lock_for_answer"))
			return
		steps = build_solve_steps(self.board, self.lang)
		self.push_history()
		self.step_log = steps
		self.render_steps(steps)
		self.board = clone_board(self.solution)
		self.notes = [set() for _ in range(81)]
		self.stop_timer()
		self.render_board()
		self.set_status(tr(self.lang, "status_answer_done", count=len(steps)))

	def auto_solve_current_puzzle(self) -> None:
		"""Auto-solve from current state, locking custom puzzle first if needed."""
		if self.custom_input_mode and not self.lock_custom_puzzle_for_play():
			return
		self.reveal_answer_with_method()

	def on_key(self, event: tk.Event) -> None:
		"""Global keyboard handler for shortcuts and numeric input."""
		key = event.keysym
		if (event.state & 0x4) and key.lower() == "z":
			self.undo()
			return
		if (event.state & 0x4) and key.lower() == "y":
			self.redo()
			return
		if key in {str(i) for i in range(1, 10)}:
			self.place_number(int(key))
		elif key in {"BackSpace", "Delete", "0"}:
			self.erase_selected()

	def run(self) -> None:
		"""Start Tk event loop."""
		self.root.mainloop()


def run() -> None:
	"""Application entrypoint wrapper."""
	app = SudokuApp()
	app.run()


if __name__ == "__main__":
	try:
		run()
	except Exception as exc:  # noqa: BLE001
		messagebox.showerror("启动失败", str(exc))
