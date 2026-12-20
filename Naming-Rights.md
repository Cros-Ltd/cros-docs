If **Cros** is an adaptation of Ash for Linux, I would keep the mapping between the original components and the new names, and would not split up what is already part of Ash.

## **Mapping Ash → Cros**

| ChromeOS / Chromium   | Cros                | Function                      |
| --------------------- | ------------------- | ----------------------------- |
| Ash                   | **Cros Shell**      | Full desktop shell            |
| Ash Shell             | Cros Shell          | Graphical environment and integration |
| Overview Mode         | Cros Overview       | Window overview               |
| Desks                 | Cros Desks          | Multiple virtual desktops     |
| Shelf                 | Cros Shelf          | Taskbar                       |
| App Launcher          | Cros Launcher       | App launcher                  |
| System Tray           | Cros Status         | Status area and indicators    |
| Quick Settings        | Cros Quick Settings | Quick settings                |
| Notification Center   | Cros Notifications  | Notification center           |
| Window Management     | Cros Windows        | Window management             |
| Lock Screen           | Cros Lock           | Lock screen                   |
| Login Screen          | Cros Login          | Login screen                  |
| Wallpaper Controller  | Cros Wallpaper      | Wallpaper                     |
| Display Configuration | Cros Display        | Display configuration         |
| Accessibility         | Cros Accessibility  | Accessibility features        |
| Tablet Mode           | Cros Tablet         | Touch-friendly interface      |

## **Suggested architecture**

**Cros Shell**

Desktop shell, the full environment

**Cros WM**

Windows and compositing

**Cros Shelf**

Taskbar

**Cros Launcher**

Apps and search

**Cros Overview**

Overview

**Cros Status**

System indicators

**Cros Notifications**

Notifications

**Cros Settings**

Settings

**Cros Session**

Sessions and login

**Important distinction:** Ash is the integrated shell of ChromeOS, not a set of
separate apps. Cros Shell should remain the main component, with the other
modules as internal subsystems.

I would also keep the names `Cros Shelf`, `Cros Overview`, and `Cros Desks`.
They keep the conceptual familiarity of ChromeOS without reusing the brand.
