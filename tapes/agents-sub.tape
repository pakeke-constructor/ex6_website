# ex6: many agents at once (scripted LLMs, see demo/agents/_ex6/demo.py); j/k flicks between them, incl. subagents.
# Run via: py tapes/agents-sub.py (VHS writes raw PNG frames; the script encodes them sharper than VHS's own webm).
Output tapes/_frames/subagents/
Source tapes/_settings.tape
# 2x the ~1024px it's shown at, so it's crisp on hi-dpi and downsamples cleanly on 1x
Set FontSize 38
Set Width 2048
Set Height 1280
Set Padding 32
Set Framerate 30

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

Sleep 1500ms
Type "j"
Sleep 1400ms
Type "j"
Sleep 1400ms
Type "j"
Sleep 1400ms
Type "j"
Sleep 1400ms
Type "j"
Sleep 1400ms
Type "j"
Sleep 1400ms
Type "j"
Sleep 1400ms
Type "9k"
Sleep 3500ms

Hide
Type "/crash"
Enter
Sleep 1s
