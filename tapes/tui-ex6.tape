# ex6 (same prompt, tools auto-approved): repo health check via shell.
Output media/tui-ex6.webm
Source tapes/_settings.tape

Hide
# Git Bash launches vhs with mingw64\bin first on PATH; ex6 finds bash.exe via git.exe, so put Git\cmd first
Type "set PATH=C:\_PROGRAMMING\Git\cmd;%PATH%&& cd /d %TEMP%\ex6-demo\tui && cls"
Enter
Type "ex6"
Enter
Sleep 5s
Show

Sleep 1s
Type "i"
Type "health check this repo using the shell: list the files, count lines and TODOs, run the tests, and tell me what's failing."
Sleep 500ms
Enter
Sleep 15s
Screenshot media/tui-ex6-running.png
Sleep 30s
# scroll up: tool calls + start of the answer
Escape
Ctrl+U
Sleep 2s
Screenshot media/tui-ex6.png
Sleep 3s

Hide
Type "/crash"
Enter
