# claude-code (stock config): "reply with test 123."
# record.py crops out the startup notices.
Output tapes/_frames/explicit-cc/
Source tapes/_settings.tape
# panel is shown ~500px wide: fewer, bigger cells so it stays readable
Set FontSize 30
Set Width 1200
Set Height 750
Set Padding 20

Hide
Type "set CLAUDE_CONFIG_DIR=%TEMP%\ex6-demo\claude-clean&& set ENABLE_CLAUDEAI_MCP_SERVERS=false&& set DISABLE_AUTOUPDATER=1&& cd /d %TEMP%\ex6-demo\explicit && cls"
Enter
Type "claude --permission-mode default"
Enter
Sleep 8s
Show

Sleep 1s
Type "reply with test 123."
Sleep 500ms
Enter
Sleep 8s
Screenshot media/explicit-cc.png
Sleep 4s
