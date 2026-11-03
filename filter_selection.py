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
from PySide6 import QtCore, QtGui, QtWidgets

from filter_selection_pyflame_button import PyFlameButton
from filter_selection_pyflame_label import PyFlameLabel
from filter_selection_pyflame_line_edit import PyFlameLineEdit
from filter_selection_pyflame_list_widget import PyFlameListWidget
from filter_selection_pyflame_push_button_menu import PyFlamePushButtonMenu

TITLE = 'Filter Selection'
VERSION_INFO = (2, 1, 2)
VERSION = '.'.join([str(num) for num in VERSION_INFO])
TITLE_VERSION = f'{TITLE} v{VERSION}'
MESSAGE_PREFIX = '[PYTHON]'


class FilterSelection:
    """Take the selection and filter it, to create a smaller more specific selection."""

    def __init__(self, selection):
        """Create instance."""
        self.message(TITLE_VERSION)
        self.message(f'Script called from {__file__}')

        self.selection = selection
        self.selection_list = self.get_names()

        self.main_window()

    @staticmethod
    def message(string):
        """Print message to shell window and append global MESSAGE_PREFIX."""
        print(' '.join([MESSAGE_PREFIX, string]))

    def get_names(self):
        """Get the object names of everything that is selected."""
        return [item.name.get_value() for item in self.selection]

    def process_selection(self):
        """Update the selection in Flame."""
        for item in self.selection:
            if item.name.get_value() not in self.selection_list:
                item.selected = False

    def main_window(self):
        """Enter search terms, view results, then confirm the selection."""

        def okay_button():
            """Close window and process the artist's selected subdirectory."""
            self.window.close()
            self.process_selection()
            self.message('Done!')

        def cancel_button():
            """Do when cancel button is pressed."""
            self.window.close()
            self.message('Cancelled!')

        def filter_button():
            """Do when filter button is touched."""
            find_updated()

        def filter_mode_button():
            """Do when filter mode button is touched."""
            find_updated()

        def filter_contains(search_term, to_be_searched):
            """Perform a basic contains filter.

            Args:
                search_term:  A string to look for.
                to_be_searched:  A string to search in.

            Returns:
                Bool
            """
            return search_term in to_be_searched

        def filter_contains_not(search_term, to_be_searched):
            """Perform a basic contains filter.

            Args:
                search_term:  A string to look for.
                to_be_searched:  A string to search in.

            Returns:
                Bool
            """
            return search_term not in to_be_searched

        def filter_list(filter_method):
            """Updates the results list when anything is typed in the Find bar.

            Args:
                filter_method:  A function that returns a bool.
            """
            for num in range(self.list_scroll.count()):
                if filter_method(self.find.text(), self.list_scroll.item(num).text()):
                    self.list_scroll.item(num).setHidden(False)
                else:
                    self.list_scroll.item(num).setHidden(True)

        def update_selection_list():
            """Pass selection in the PySide window back to a class attribute."""
            self.selection_list = [self.list_scroll.item(num).text() for num in
                    range(self.list_scroll.count()) if
                        not self.list_scroll.item(num).isHidden()]

        def find_updated():
            """Execute when the Find field is updated."""
            if self.filter_mode_btn.text() == 'Contains':
                filter_list(filter_contains)
            if self.filter_mode_btn.text() == 'Does Not Contain':
                filter_list(filter_contains_not)
            update_selection_list()

        self.window = QtWidgets.QWidget()

        self.window.setMinimumSize(600, 600)
        self.window.setStyleSheet('background-color: #272727')
        self.window.setWindowTitle(TITLE_VERSION)

        # Mac needs this to close the window
        self.window.setAttribute(QtCore.Qt.WA_DeleteOnClose)

        # Center Window
        resolution = QtGui.QGuiApplication.primaryScreen().availableGeometry()
        self.window.move(
                (resolution.width() / 2) - (self.window.frameSize().width() / 2),
                (resolution.height() / 2) - (self.window.frameSize().height() / 2))

        # Label
        self.find_label = PyFlameLabel('Find')

        # Line Edit
        self.find = PyFlameLineEdit('')
        self.find.textChanged.connect(find_updated)

        # List Widget
        self.list_scroll = PyFlameListWidget(self.window)
        self.list_scroll.addItems(self.get_names())
        self.list_scroll.sortItems()
        self.list_scroll.itemDoubleClicked.connect(okay_button)

        # Buttons
        self.filter_btn = PyFlamePushButtonMenu(
                'Name', ['Name'], menu_width=170, menu_action=filter_button)
        self.filter_mode_btn = PyFlamePushButtonMenu(
                'Contains', ['Contains', 'Does Not Contain'],
                menu_width=130,
                menu_action=filter_mode_button)
        self.ok_btn = PyFlameButton('Ok', okay_button, button_color='blue')
        self.ok_btn.setAutoDefault(True)  # doesnt make Enter key work

        self.cancel_btn = PyFlameButton('Cancel', cancel_button)

        # Shortcuts
        self.shortcut_enter = QtGui.QShortcut(
                QtGui.QKeySequence('Enter'), self.ok_btn, okay_button)
        self.shortcut_escape = QtGui.QShortcut(
                QtGui.QKeySequence('Escape'), self.cancel_btn, cancel_button)
        self.shortcut_return = QtGui.QShortcut(
                QtGui.QKeySequence('Return'), self.ok_btn, okay_button)

        # Layout
        self.grid = QtWidgets.QGridLayout()
        self.grid.setHorizontalSpacing(10)
        self.grid.setVerticalSpacing(10)

        self.grid.addWidget(self.filter_btn, 0, 0)
        self.grid.addWidget(self.filter_mode_btn, 0, 1)
        self.grid.addWidget(self.find, 0, 2)

        self.hbox = QtWidgets.QHBoxLayout()
        self.hbox.addWidget(self.list_scroll)

        self.hbox2 = QtWidgets.QHBoxLayout()
        self.hbox2.addStretch(1)
        self.hbox2.addWidget(self.cancel_btn)
        self.hbox2.addWidget(self.ok_btn)

        self.vbox = QtWidgets.QVBoxLayout()
        self.vbox.setContentsMargins(20, 20, 20, 20)
        self.vbox.addLayout(self.grid)
        self.vbox.addSpacing(20)
        self.vbox.addLayout(self.hbox)
        self.vbox.addSpacing(20)
        self.vbox.addLayout(self.hbox2)

        self.window.setLayout(self.vbox)

        # Inital Focus
        self.find.setFocus()

        self.window.show()
        return self.window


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
