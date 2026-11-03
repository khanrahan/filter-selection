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

    Right-click selected items on the Desktop -> Select... -> Filter Selection
    Right-click selected items in the Media Hub -> Select... -> Filter Selection
    Right-click selected items in the Media Panel -> Select... -> Filter Selection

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


class FilterSelection:
    """Take the selection and filter it, to create a smaller more specific selection."""

    FILTER_FIELDS = ('Name',)
    FILTER_MODES = ('Contains', 'Does Not Contain')

    def __init__(self, selection):
        """Create instance."""
        self.message(TITLE_VERSION)
        self.message(f'Script called from {__file__}')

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
        self._windows['main'].filter_modes = list(self.FILTER_MODES)
        self._windows['main'].filter_mode = self.FILTER_MODES[0]
        self._windows['main'].find = ''
        self._windows['main'].names = self.get_names()

        # Window Signals
        self._windows['main'].signal_find.connect(self._find_updated)
        self._windows['main'].signal_filter_field.connect(self._filter_button)
        self._windows['main'].signal_filter_mode.connect(self._filter_mode_button)
        self._windows['main'].signal_ok.connect(self._okay_button)
        self._windows['main'].signal_cancel.connect(self._cancel_button)

        self._windows['main'].show()

    @staticmethod
    def message(string):
        """Print message to shell window and append global MESSAGE_PREFIX."""
        print(' '.join([MESSAGE_PREFIX, string]))

    @staticmethod
    def _get_flame_parent():
        """Get the Flame main window QtWidget for use as parent window.

        Searches through all top-level Qt widgets to find the Flame main window
        by its object name 'CF Main Window'.

        Returns:
            The Flame main window QtWidget if found, otherwise None.
        """
        for widget in QtWidgets.QApplication.topLevelWidgets():
            if widget.objectName() == 'CF Main Window':
                return widget
        FilterSelection.message('Could not find Flame main window!')
        return None

    def get_names(self):
        """Get the object names of everything that is selected."""
        return [item.name.get_value() for item in self.selection]

    def process_selection(self):
        """Update the selection in Flame."""
        for item in self.selection:
            if item.name.get_value() not in self.selection_list:
                item.selected = False

    @staticmethod
    def filter_contains(search_term, to_be_searched):
        """Perform a basic contains filter.

        Args:
            search_term:  A string to look for.
            to_be_searched:  A string to search in.

        Returns:
            Bool
        """
        return search_term in to_be_searched

    @staticmethod
    def filter_contains_not(search_term, to_be_searched):
        """Perform a basic does not contain filter.

        Args:
            search_term:  A string to look for.
            to_be_searched:  A string to search in.

        Returns:
            Bool
        """
        return search_term not in to_be_searched

    def filter_list(self, filter_method):
        """Hide the rows of the results list that do not pass the filter.

        Args:
            filter_method:  A function that returns a bool.
        """
        main = self._windows['main']
        main.hidden_rows = [
            not filter_method(main.find, name) for name in main.names]

    def update_selection_list(self):
        """Pass the visible names in the window back to a class attribute."""
        self.selection_list = self._windows['main'].visible_names

    def _okay_button(self):
        """Close window and process the artist's selected subdirectory."""
        self._windows['main'].close()
        self.process_selection()
        self.message('Done!')

    def _cancel_button(self):
        """Do when cancel button is pressed."""
        self._windows['main'].close()
        self.message('Cancelled!')

    def _filter_button(self):
        """Do when filter button is touched."""
        self._find_updated()

    def _filter_mode_button(self):
        """Do when filter mode button is touched."""
        self._find_updated()

    def _find_updated(self, _text=None):
        """Execute when the Find field is updated."""
        if self._windows['main'].filter_mode == 'Contains':
            self.filter_list(self.filter_contains)
        if self._windows['main'].filter_mode == 'Does Not Contain':
            self.filter_list(self.filter_contains_not)
        self.update_selection_list()


def scope_sequence(selection):
    """Ensure selection only contains the objects this script is inteneded for."""
    valid_objects = (
            flame.PyClip,
            flame.PySegment,
    )

    return all(isinstance(item, valid_objects) for item in selection)


def get_media_panel_custom_ui_actions():
    """Add right click menu."""
    return [{'name': 'Select...',
             'actions': [{'name': 'Filter Selection',
                          'isVisible': scope_sequence,
                          'execute': FilterSelection,
                          'minimumVersion': '2025.0.0.0'}]
            }]
