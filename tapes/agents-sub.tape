# ex6: an agent spawns subagents (scripted LLM, see demo/agents/_ex6/demo.py); j/k inspects their context windows.
# Run via: py tapes/agents-sub.py
Output media/subagents.webm
Source tapes/_settings.tape
# shown at full page width: big cells so it stays crisp
Set FontSize 24
Set Width 1280
Set Height 800

Hide
# bash tool needs git.exe from Git\cmd (vhs launched from Git Bash puts mingw64\bin first)
Type "set PATH=C:\_PROGRAMMING\Git\cmd;%PATH%"
Enter
Type "cd /d %TEMP%\ex6-demo\agents && cls"
Enter
Type "ex6"
Enter
Sleep 5s
Type "i"
Type "review todo.py, store.py and test_todo.py for bugs: one subagent per file, in parallel"
Enter
Sleep 1500ms
Show

Sleep 2500ms
Type "j"
Sleep 3s
Type "j"
Sleep 3s
Type "kk"
Sleep 7s

Hide
Type "/crash"
Enter
Sleep 1s
