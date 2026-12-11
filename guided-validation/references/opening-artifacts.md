# Opening files, folders, and web pages

How to give the person a command that opens the thing they need to look at. Pick the row for their operating system **and** shell; the shell matters more than people expect on Windows.

## First, which shell?

The command you give runs in the person's shell, not necessarily the one you would choose.

- **In Claude Code,** a line that starts with `!` runs as a shell command in the session's shell, and its output is added to the conversation. That is normally the same shell your own command tool uses, so check what that is (your environment description usually says, or run a harmless command such as `echo $0` or `$PSVersionTable.PSVersion`).
- **Elsewhere,** the person runs commands in a terminal of their own. Ask which one if the operating system leaves it open (on Windows: PowerShell, Command Prompt, or Git Bash).

When the dialog supports `!`, write the instruction like this:

> To open the file in VS Code, type `! code "C:\Temp\testfile.txt"` in this dialog.

When it doesn't:

> Open a terminal and run: `code "C:\Temp\testfile.txt"`

Either way, also give the bare path or URL, so a failed command doesn't block the step.

## VS Code (same on every OS and shell)

Check that `code` is on the PATH before suggesting it (`Get-Command code` in PowerShell, `command -v code` elsewhere).

| To | Command |
|---|---|
| Open a file | `code "<full path>"` |
| Open a file at a line | `code --goto "<full path>:<line>"` |
| Open a folder | `code "<full folder path>"` |
| Open in the window already in use | add `--reuse-window` |

Useful once it's open: Markdown preview is Ctrl+Shift+V (Cmd+Shift+V on macOS).

## Default app, folder, or browser

| OS / shell | Open a file or folder with its default app | Open a URL | Show a file in the file manager |
|---|---|---|---|
| Windows, PowerShell | `Invoke-Item "<path>"` | `Start-Process "<url>"` | `explorer /select,"<path>"` |
| Windows, Command Prompt | `start "" "<path>"` | `start "" "<url>"` | `explorer /select,"<path>"` |
| Windows, Git Bash | `start "" "<path>"` | `start "" "<url>"` | `explorer.exe /select,"<path>"` |
| macOS | `open "<path>"` | `open "<url>"` | `open -R "<path>"` |
| Linux desktop | `xdg-open "<path>"` | `xdg-open "<url>"` | `xdg-open "<folder>"` |

Notes:

- **The empty `""` after `start` matters** in Command Prompt and Git Bash. Without it, a quoted path is taken as a window title and nothing opens. In PowerShell the same `start "" "<path>"` fails, because there `start` is `Start-Process`; use the PowerShell row.
- **macOS, a specific app:** `open -a "Google Chrome" "<url>"`, `open -a "Preview" "<path>"`.
- **WSL:** paths inside WSL aren't Windows paths. Convert with `wslpath -w "<path>"` and open with `explorer.exe`, or use `wslview "<path>"` if `wslu` is installed.
- **A specific browser on Windows (PowerShell):** `Start-Process chrome "<url>"`, `Start-Process msedge "<url>"`, `Start-Process firefox "<url>"`.

## Writing the path or URL

- Give the **full absolute path**. No `~`, no environment variables, no "from the repo root". Resolve it yourself and check that it exists.
- Use the path style of the person's shell: `C:\Users\dana\file.txt` for PowerShell and Command Prompt; Git Bash accepts that form in double quotes as well as `/c/Users/dana/file.txt`.
- **Quote every path and URL.** Spaces in paths and `&` in URLs break unquoted commands.
- Give the **complete URL with its scheme** (`http://localhost:5173/settings/billing`, not "the billing page"), and say what state it needs: which server must be running, which account must be signed in.
- For a place inside a file, give the line number, or a short string to search for when line numbers may shift.

## If the command doesn't work

Treat the first open command of a run as a test of your environment check. Make "the command didn't open anything" an easy answer for that step. If it happens:

1. Ask for the error text (or have them run it with `!` so you can see it).
2. Switch to the row for the shell they turn out to be in.
3. Fall back to the bare path: "Open `<full path>` from your editor's File → Open."

Then use the form that worked for the rest of the run.
