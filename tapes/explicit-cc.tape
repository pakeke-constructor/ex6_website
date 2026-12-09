# claude-code: "reply with test 123." then show context usage.
# Clean config dir = no user extensions/MCP/CLAUDE.md. Log in once in this dir first.
Output media/explicit-cc.webm
Source tapes/_settings.tape
Env CLAUDE_CONFIG_DIR "/tmp/ex6-demo/claude-clean"

Hide
Type "mkdir -p /tmp/ex6-demo/project && cd /tmp/ex6-demo/project && clear" Enter
Show

Type "claude" Enter
Sleep 4s
Type "reply with test 123." Enter
Sleep 10s
Type "/context" Enter
Sleep 4s
Screenshot media/explicit-cc.png
Sleep 2s
