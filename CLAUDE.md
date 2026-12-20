# Filter Selection

Autodesk Flame 2025+ plugin (Python 3.11, PySide6). It narrows a selection of
clips or sequences by filtering their names (Contains / Does Not Contain);
whatever is filtered out of the window is deselected in Flame when OK is
pressed. It follows the continue-folder layout (see `../continue-folder/` and
the `flame-script-refactor` skill).

## Running things

- Tests: `.venv/bin/python -m pytest -q` (`python` is not on PATH).
- Lint: `ruff check .` (ruff is installed globally, not in `.venv`).
- `flame` and the bundled PySide6 only import inside Flame, so
  `filter_selection.py` and the window/widget modules cannot be imported or
  run here. The only test is `tests/test_version.py`, which reads the version
  without importing anything. Say so when a change touches anything else.

## Layout

All modules sit flat in the repo root, prefixed `filter_selection_`, because
Flame loads every `filter_selection*.py` from one folder.

- `filter_selection.py`: entry point and controller (`FilterSelection`), the
  Flame menu hooks, and `TITLE` / `VERSION_INFO` constants. `FILTER_MODES`
  maps each filter mode label in the window to the test it runs on a name.
- Windows: `_window_main` (`WindowMain`). It emits Qt signals; the controller
  connects them and pushes data in through properties.
- Widgets: `_pyflame_button`, `_pyflame_colors`, `_pyflame_line_edit`,
  `_pyflame_list_widget`, `_pyflame_push_button_menu` plus
  `_pyflame_window_mixin` are copies of the pyflame-lib-knhn library
  (`../pyflame-lib-knhn/`), with only their imports renamed
  (`pyflame_*` → `filter_selection_pyflame_*`).
  Fix them there first, then copy across. The v3 library has no button
  callbacks or `menu_action`: `WindowMain` connects `clicked` and
  `selected_option` to small methods that emit its own signals. The Flame
  parent window comes from `WindowMain.get_flame_parent()`.
- Library copies come from the library's `master` branch. To check one,
  apply the same import renames to the library file and `diff` it against
  the copy; only an empty diff means it is current.
- There are no settings, token stores or presets.

## Conventions

- Module and class names use the same word order: `<script>_<group>_<thing>`
  → `<Group><Thing>` (`window_main` → `WindowMain`, `pyflame_button` →
  `PyFlameButton`). Attributes follow suit.
- Style is set in `pyproject.toml`: single quotes, Google docstrings, code
  lines ≤ 88, docstring lines ≤ 79.
- Rename files with `git mv`, never a plain move.

## Leave as is

- The `filter_selection.py` module docstring is a fixed Flame script header
  and fails D205/D212/D415, so it closes with `# noqa: D205, D212, D415`.
  Don't reformat it.
- The version appears in that header, in `VERSION_INFO` and in
  `pyproject.toml`; the header and `VERSION_INFO` are both required. Bump all
  three together, along with `Update Date`. `tests/test_version.py` checks
  they match.
- `FilterSelection._windows` stays a dict keyed `'parent'`, `'main'`.
