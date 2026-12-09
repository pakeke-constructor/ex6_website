# claude-code (stock config, Bash auto-allowed): repo health check via shell.
Output media/tui-cc.webm
Source tapes/_settings.tape

Hide
# Git Bash launches vhs with mingw64\bin first on PATH; put Git\cmd first (same as tui-ex6.tape)
Type "set PATH=C:\_PROGRAMMING\Git\cmd;%PATH%&& set CLAUDE_CONFIG_DIR=%TEMP%\ex6-demo\claude-clean&& set ENABLE_CLAUDEAI_MCP_SERVERS=false&& set DISABLE_AUTOUPDATER=1&& cd /d %TEMP%\ex6-demo\tui && cls"
Enter
Type "claude --allowedTools Bash"
Enter
Sleep 8s
Show

Sleep 1s
Type "health check this repo using the shell: list the files, count lines and TODOs, run the tests, and tell me what's failing."
Sleep 500ms
Enter
Sleep 15s
Screenshot media/tui-cc-running.png
Wait+Screen@150s /Worked for/
Sleep 3s
Ctrl+O
Sleep 3s
Screenshot media/tui-cc.png
Sleep 3s
