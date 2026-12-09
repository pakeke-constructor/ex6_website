# ex6: four agents (4 models) working at once, driven from one screen with j/k.
Output media/agents.webm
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
Type "fix the failing test"
Sleep 500ms
Enter
Sleep 1s
Type "j"
Type "i"
Type "make save() in store.py atomic"
Sleep 500ms
Enter
Sleep 1s
Type "j"
Type "i"
Type "write a short README.md"
Sleep 500ms
Enter
Sleep 1s
Type "j"
Type "i"
Type "add tests for store.py in test_store.py"
Sleep 500ms
Enter
Sleep 4s
Screenshot media/agents.png

# hop between the running agents
Type "k"
Sleep 3s
Screenshot media/agents-2.png
Type "k"
Sleep 3s
Type "k"
Sleep 3s
Type "j"
Sleep 3s
Type "j"
Sleep 3s
Type "j"
Sleep 3s
Type "kkk"
Sleep 6s
Screenshot media/agents-done.png
Sleep 2s

Hide
Type "/crash"
Enter
Sleep 1s
