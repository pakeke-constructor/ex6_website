# claude-code (stock config): "reply with test 123." then /context.
Output media/explicit-cc.webm
Source tapes/_settings.tape

Hide
Type "set CLAUDE_CONFIG_DIR=%TEMP%\ex6-demo\claude-clean&& set ENABLE_CLAUDEAI_MCP_SERVERS=false&& set DISABLE_AUTOUPDATER=1&& cd /d %TEMP%\ex6-demo\explicit && cls"
Enter
Type "claude"
Enter
Sleep 8s
Show

Sleep 1s
Type "reply with test 123."
Sleep 500ms
Enter
Sleep 10s
Type "/context"
Sleep 500ms
Enter
Sleep 5s
Screenshot media/explicit-cc.png
Sleep 4s
