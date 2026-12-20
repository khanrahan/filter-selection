"""Main Window Module.

This module provides the WindowMain widget class for the main application
interface.
"""

from PySide6 import QtCore, QtGui, QtWidgets

from filter_selection_pyflame_button import PyFlameButton
from filter_selection_pyflame_line_edit import PyFlameLineEdit
from filter_selection_pyflame_list_widget import PyFlameListWidget
from filter_selection_pyflame_push_button_menu import PyFlamePushButtonMenu
from filter_selection_pyflame_window_mixin import WindowMixin


class WindowMain(WindowMixin, QtWidgets.QWidget):
    """Main application window for Filter Selection.

    This class provides the primary interface for the application, including:
    - Filter field and filter mode menus
    - Find field
    - List of the names in the selection
    - OK/Cancel action buttons

    The window uses Qt signals to communicate user interactions to the
    controller class (FilterSelection), following a view-controller pattern.

    Attributes:
        list_scroll: PyFlameListWidget instance with the names.
        signal_find: Emitted when the find text changes.
        signal_filter_field: Emitted when the filter field selection changes.
        signal_filter_mode: Emitted when the filter mode selection changes.
        signal_ok: Emitted when OK is clicked, Enter or Return is pressed, or
            a name is double-clicked.
        signal_cancel: Emitted when Cancel is clicked or Escape is pressed.
    """

    signal_find = QtCore.Signal()
    signal_filter_field = QtCore.Signal()
    signal_filter_mode = QtCore.Signal()
    signal_ok = QtCore.Signal()
    signal_cancel = QtCore.Signal()

    _WINDOW_X = 600
    _WINDOW_Y = 600

    def __init__(
            self,
            title_version: str,
            parent_widget: QtWidgets.QWidget | None = None
    ) -> None:
        """Initialize the main window instance.

        Args:
            title_version: Window title string to display.
            parent_widget: Optional parent Qt widget.

        Note:
            PySide can behave unexpectedly when a parent widget is not
            provided. For example, the WindowMain could get lost behind the
            Flame app window.
        """
        super().__init__(parent=parent_widget)
        self.title_version = title_version
        self._line_edits = {}
        self._buttons = {}
        self.list_scroll: PyFlameListWidget
        self._shortcuts = {}
        self._layouts = {}
        self._init_window()

    def _init_line_edits(self) -> None:
        """Initialize all line edit widgets used in the window."""
        self._line_edits['find'] = PyFlameLineEdit('')
        self._line_edits['find'].textChanged.connect(
            lambda _text: self.signal_find.emit())

    def _init_list(self) -> None:
        """Initialize the name list widget."""
        self.list_scroll = PyFlameListWidget(self)
        self.list_scroll.itemDoubleClicked.connect(
            lambda _item: self.signal_ok.emit())

    def _init_buttons(self) -> None:
        """Initialize all button widgets used in the window."""
        self._buttons['filter_field'] = PyFlamePushButtonMenu(menu_width=170)
        self._buttons['filter_field'].selected_option.connect(
            self._on_filter_field_selected)
        self._buttons['filter_mode'] = PyFlamePushButtonMenu(menu_width=130)
        self._buttons['filter_mode'].selected_option.connect(
            self._on_filter_mode_selected)
        self._buttons['ok'] = PyFlameButton('Ok', button_color='blue')
        self._buttons['ok'].clicked.connect(self._on_ok_clicked)
        self._buttons['cancel'] = PyFlameButton('Cancel')
        self._buttons['cancel'].clicked.connect(self._on_cancel_clicked)

    def _on_filter_field_selected(self, _option: str) -> None:
        """Emit signal_filter_field; ignore the option the menu emits."""
        self.signal_filter_field.emit()

    def _on_filter_mode_selected(self, _option: str) -> None:
        """Emit signal_filter_mode; ignore the option the menu emits."""
        self.signal_filter_mode.emit()

    def _on_ok_clicked(self) -> None:
        """Emit signal_ok; ignore the checked state clicked emits."""
        self.signal_ok.emit()

    def _on_cancel_clicked(self) -> None:
        """Emit signal_cancel; ignore the checked state clicked emits."""
        self.signal_cancel.emit()

    def _init_shortcuts(self) -> None:
        """Initialize the keyboard shortcuts."""
        self._shortcuts['enter'] = QtGui.QShortcut(
            QtGui.QKeySequence('Enter'),
            self._buttons['ok'],
            self.signal_ok.emit,
        )
        self._shortcuts['return'] = QtGui.QShortcut(
            QtGui.QKeySequence('Return'),
            self._buttons['ok'],
            self.signal_ok.emit,
        )
        self._shortcuts['escape'] = QtGui.QShortcut(
            QtGui.QKeySequence('Escape'),
            self._buttons['cancel'],
            self.signal_cancel.emit,
        )

    def _init_layouts(self) -> None:
        """Initialize and configure all layout managers for the window."""
        self._layouts['grid'] = QtWidgets.QGridLayout()
        self._layouts['grid'].setHorizontalSpacing(10)
        self._layouts['grid'].setVerticalSpacing(10)
        self._layouts['grid'].addWidget(self._buttons['filter_field'], 0, 0)
        self._layouts['grid'].addWidget(self._buttons['filter_mode'], 0, 1)
        self._layouts['grid'].addWidget(self._line_edits['find'], 0, 2)

        self._layouts['hbox'] = QtWidgets.QHBoxLayout()
        self._layouts['hbox'].addWidget(self.list_scroll)

        self._layouts['hbox2'] = QtWidgets.QHBoxLayout()
        self._layouts['hbox2'].addStretch(1)
        self._layouts['hbox2'].addWidget(self._buttons['cancel'])
        self._layouts['hbox2'].addWidget(self._buttons['ok'])

        self._layouts['vbox'] = QtWidgets.QVBoxLayout()
        self._layouts['vbox'].setContentsMargins(20, 20, 20, 20)
        self._layouts['vbox'].addLayout(self._layouts['grid'])
        self._layouts['vbox'].addSpacing(20)
        self._layouts['vbox'].addLayout(self._layouts['hbox'])
        self._layouts['vbox'].addSpacing(20)
        self._layouts['vbox'].addLayout(self._layouts['hbox2'])

    def _init_window(self) -> None:
        """Build and configure the complete window interface.

        Sets window properties (size, style, title, flags), initializes all
        widgets, arranges them in layouts, sets the main layout, and centers
        the window on screen.
        """
        self.setMinimumSize(self._WINDOW_X, self._WINDOW_Y)
        self.setStyleSheet('background-color: #272727')
        self.setWindowTitle(self.title_version)

        # Mac needs this to close the window
        self.setAttribute(QtCore.Qt.WA_DeleteOnClose)

        # Keeps on top of Flame but not other windows
        self.setWindowFlags(QtCore.Qt.Tool)

        # Widgets
        self._init_line_edits()
        self._init_list()
        self._init_buttons()
        self._init_shortcuts()

        # Layouts
        self._init_layouts()
        self.setLayout(self._layouts['vbox'])
        self._center_window()

        # Initial focus
        self._line_edits['find'].setFocus()

    @property
    def find(self) -> str:
        """The text in the find field. Can be set."""
        return self._line_edits['find'].text()

    @find.setter
    def find(self, string: str) -> None:
        self._line_edits['find'].setText(string)

    @property
    def filter_field(self) -> str:
        """The currently selected filter field. Can be set."""
        return self._buttons['filter_field'].text()

    @filter_field.setter
    def filter_field(self, string: str) -> None:
        self._buttons['filter_field'].setText(string)

    @property
    def filter_fields(self) -> list[str]:
        """The filter fields offered in the dropdown menu. Can be set."""
        return self._buttons['filter_field'].menu_options

    @filter_fields.setter
    def filter_fields(self, fields: list[str]) -> None:
        self._buttons['filter_field'].populate_menu(fields)

    @property
    def filter_mode(self) -> str:
        """The currently selected filter mode. Can be set."""
        return self._buttons['filter_mode'].text()

    @filter_mode.setter
    def filter_mode(self, string: str) -> None:
        self._buttons['filter_mode'].setText(string)

    @property
    def filter_modes(self) -> list[str]:
        """The filter modes offered in the dropdown menu. Can be set."""
        return self._buttons['filter_mode'].menu_options

    @filter_modes.setter
    def filter_modes(self, modes: list[str]) -> None:
        self._buttons['filter_mode'].populate_menu(modes)

    def _items(self) -> list[QtWidgets.QListWidgetItem]:
        """Return every row of the name list, hidden or not."""
        return [
            self.list_scroll.item(index)
            for index in range(self.list_scroll.count())
        ]

    @property
    def names(self) -> list[str]:
        """The names in the list, hidden or not. Can be set.

        The setter replaces the list contents and sorts them.  The getter
        returns the names in the sorted order shown on screen, which is the
        order rows_hidden expects.
        """
        return [item.text() for item in self._items()]

    @names.setter
    def names(self, names: list[str]) -> None:
        self.list_scroll.clear()
        self.list_scroll.addItems(names)
        self.list_scroll.sortItems()

    @property
    def rows_hidden(self) -> list[bool]:
        """The rows of the list that are hidden. Can be set.

        One bool per row, aligned with names.  True hides the row.
        """
        return [item.isHidden() for item in self._items()]

    @rows_hidden.setter
    def rows_hidden(self, hidden: list[bool]) -> None:
        for item, value in zip(self._items(), hidden, strict=True):
            item.setHidden(value)

    @property
    def names_visible(self) -> list[str]:
        """The names of the rows that are not hidden."""
        return [item.text() for item in self._items() if not item.isHidden()]
