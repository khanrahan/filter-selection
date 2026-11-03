"""
Script Name: Filter Selection
Written by: Kieran Hanrahan

Script Version: 2.1.2
Flame Version: 2025

URL: http://www.github.com/khanrahan/filter-selection

Creation Date: 03.07.25
Update Date: 05.09.25

Description:

    Filter the current selection in the Media Panel.

Menus:

    Right-click selected clips or sequences on the Desktop or in the Media
    Panel -> Select... -> Filter Selection

To Install:

    For all users, copy this file to:
    /opt/Autodesk/shared/python/

    For a specific user on Linux, copy this file to:
    /home/<user_name>/flame/python/

    For a specific user on Mac, copy this file to:
    /Users/<user_name>/Library/Preferences/Autodesk/flame/python/
"""

import flame
from PySide6 import QtWidgets

from filter_selection_window_main import WindowMain

TITLE = 'Filter Selection'
VERSION_INFO = (2, 1, 2)
VERSION = '.'.join([str(num) for num in VERSION_INFO])
TITLE_VERSION = f'{TITLE} v{VERSION}'
MESSAGE_PREFIX = '[PYTHON]'

FILTER_MODES = {
    'Contains': lambda term, name: term in name,
    'Does Not Contain': lambda term, name: term not in name,
}


class FilterSelection:
    """Filter the selection down to a smaller, more specific selection."""

    FILTER_FIELDS = ('Name',)

    def __init__(self, selection: tuple) -> None:
        """Create instance."""
        self._message(TITLE_VERSION)
        self._message(f'Script called from {__file__}')

        self.selection = selection
        self.selection_list = self.get_names()

        # Windows
        self._windows = {
            'parent': self._get_flame_parent(),
            'main': None,
        }
        self._windows['main'] = WindowMain(TITLE_VERSION, self._windows['parent'])

        # Window Starting Values
        self._windows['main'].filter_fields = list(self.FILTER_FIELDS)
        self._windows['main'].filter_field = self.FILTER_FIELDS[0]
        self._windows['main'].filter_modes = list(FILTER_MODES)
        self._windows['main'].filter_mode = (
            self._windows['main'].filter_modes[0])
        self._windows['main'].find = ''
        self._windows['main'].names = self.get_names()

        # Window Signals
        self._windows['main'].signal_find.connect(self._on_find_change)
        self._windows['main'].signal_filter_field.connect(self._on_filter_field_change)
        self._windows['main'].signal_filter_mode.connect(self._on_filter_mode_change)
        self._windows['main'].signal_ok.connect(self._on_ok_clicked)
        self._windows['main'].signal_cancel.connect(self._on_cancel_clicked)

        self._windows['main'].show()

    @staticmethod
    def _message(text: str) -> None:
        """Print message to shell window and prepend global MESSAGE_PREFIX."""
        print(' '.join([MESSAGE_PREFIX, text]))

    @staticmethod
    def _get_flame_parent() -> QtWidgets.QWidget | None:
        """Get the Flame main window QtWidget for use as parent window.

        Searches through all top-level Qt widgets to find the Flame main window
        by its object name 'CF Main Window'.

        Returns:
            The Flame main window QtWidget if found, otherwise None.
        """
        for widget in QtWidgets.QApplication.topLevelWidgets():
            if widget.objectName() == 'CF Main Window':
                return widget
        FilterSelection._message('Could not find Flame main window!')
        return None

    def get_names(self) -> list[str]:
        """Get the object names of everything that is selected."""
        return [item.name.get_value() for item in self.selection]

    def process_selection(self) -> None:
        """Update the selection in Flame."""
        for item in self.selection:
            if item.name.get_value() not in self.selection_list:
                item.selected = False

    def filter_list(self) -> None:
        """Hide the rows of the results list that do not pass the filter."""
        main = self._windows['main']
        matches = FILTER_MODES[main.filter_mode]
        main.hidden_rows = [not matches(main.find, name) for name in main.names]

    def update_selection_list(self) -> None:
        """Pass the visible names in the window back to a class attribute."""
        self.selection_list = self._windows['main'].visible_names

    def _on_ok_clicked(self) -> None:
        """Handle OK button: close, then deselect the items filtered out."""
        self._windows['main'].close()
        self.process_selection()
        self._message('Done!')

    def _on_cancel_clicked(self) -> None:
        """Handle Cancel button: close without changing the selection."""
        self._windows['main'].close()
        self._message('Cancelled!')

    def _on_filter_field_change(self) -> None:
        """Handle a new filter field: refilter the list."""
        self._on_find_change()

    def _on_filter_mode_change(self) -> None:
        """Handle a new filter mode: refilter the list."""
        self._on_find_change()

    def _on_find_change(self, _text: str | None = None) -> None:
        """Handle a change to the Find field: refilter the list."""
        self.filter_list()
        self.update_selection_list()


def scope_sequence(selection: tuple) -> bool:
    """Return bool for whether selection contains only valid objects."""
    valid_objects = (
            flame.PyClip,
            flame.PySequence,
    )

    return all(isinstance(item, valid_objects) for item in selection)


def get_media_panel_custom_ui_actions() -> list[dict]:
    """Add right click menu."""
    return [{'name': 'Select...',
             'actions': [{'name': 'Filter Selection',
                          'isVisible': scope_sequence,
                          'execute': FilterSelection,
                          'minimumVersion': '2025.0.0.0'}]
            }]
