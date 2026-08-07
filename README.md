# MAC Switcher for Windows

A lightweight Windows utility for viewing network adapters and generating a locally administered random MAC address. The application provides a simple interactive terminal interface, a quick animated banner, and support for changing one adapter or all detected adapters.

> Use only on devices and networks you own or are authorized to administer.

## Requirements

- Windows 10/11
- Python 3.9 or newer
- PowerShell with the `NetAdapter` module
- Administrator privileges (requested automatically)

## Run

From PowerShell:

```powershell
python .\mac_switcher.py
```

If started without administrator rights, Windows displays a UAC prompt and relaunches the program elevated.

## Usage

1. Choose an interface number to change one adapter.
2. Enter `A` or `ALL` to select every listed adapter.
3. Confirm the operation with `Y`.
4. Restart the adapter or reconnect to the network if Windows requires it.

Some hardware drivers do not allow software MAC overrides. The program tries both supported Windows methods and reports the result for each adapter.

## Author

Urbanyl — [github.com/urbanyl/MAC-SWITCHER](https://github.com/urbanyl/MAC-SWITCHER)
