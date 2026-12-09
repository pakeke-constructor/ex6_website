# ex6: an agent spawns subagents; they show up in the list, and j opens a subagent's own context window.
Output media/subagents.webm
Source tapes/_settings.tape

Hide
# bash tool needs git.exe from Git\cmd (vhs launched from Git Bash puts mingw64\bin first)
Type "set PATH=C:\_PROGRAMMING\Git\cmd;%PATH%"
Enter
Type "cd /d %TEMP%\ex6-demo\agents && cls"
Enter
Type "ex6"
Enter
Sleep 5s
Show

Sleep 1s
Type "i"
Type "review todo.py, store.py and test_todo.py for bugs: one subagent per file, in parallel"
Sleep 500ms
Enter
Wait+Screen@60s /opus\.\w{3}/
Sleep 3s
Screenshot media/subagents.png

# inspect the subagents' context windows
Type "j"
Sleep 4s
Screenshot media/subagents-ctx.png
Type "j"
Sleep 4s
Type "j"
Sleep 4s
Type "kkk"
Sleep 12s
Screenshot media/subagents-done.png
Sleep 2s

Hide
Type "/crash"
Enter
Sleep 1s
