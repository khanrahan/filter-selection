# Filter Selection
Plugin for [Autodesk Flame software](http://www.autodesk.com/products/flame).

Search within a group of selected clips or sequences to narrow down the selection.

![screenshot](screenshot.png)

## Compatibility
|Release Version|Flame Version|
|---|---|
|v2.X.X|Flame 2025 and up|
|v1.X.X|Flame 2021 up to 2024.2|

## Installation
Download the latest release from [Github](https://github.com/khanrahan/filter-selection/releases).

Extract the zip and copy the `filter-selection-#.#.#/` folder to the appropriate location below:

### Flame 2025 and newer
To make available to all users on the workstation, copy the folder to `/opt/Autodesk/shared/python/`

For specific users, copy the folder to the appropriate path below...
|Platform|Path|
|---|---|
|Linux|`/home/<user_name>/flame/python/`|
|Mac|`/Users/<user_name>/Library/Preferences/Autodesk/flame/python/`|

**Upgrading from an earlier v2.X.X release?** Delete the old single `filter_selection.py` from your python folder first.  Otherwise Flame loads both copies and the menu item shows up twice.

### Flame 2021 up to 2024.2
These versions use the older v1.X.X releases, which are a single script.

To make available to all users on the workstation, copy the script to `/opt/Autodesk/shared/python/`

For specific users, copy the script to `/opt/Autodesk/user/<user name>/python/`

### Last Step
Finally, inside of Flame, go to Flame (fish) menu `->` Python `->` Rescan Python Hooks

## Menus
- Right-click selected clips or sequences on the Desktop `->` Select... `->` Filter Selection
- Right-click selected clips or sequences in the Media Panel `->` Select... `->` Filter Selection

## Acknowledgements
PySide widgets from [pyflame-lib-knhn](https://github.com/khanrahan/pyflame-lib-knhn)
