# ex6: many agents at once (scripted LLMs, see demo/agents/_ex6/demo.py); j/k flicks between them, incl. subagents.
Output tapes/_frames/subagents/
Source tapes/_settings.tape
Set FontSize 38
Set Width 2048
Set Height 1280
Set Padding 32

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
Sleep 500ms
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
# subagents have finished and left the list by now: ASTRA, opus, gpt_SOL, GLM_53, gemini_3, kimi_K3
Type "4k"
Sleep 3500ms

Hide
Type "/crash"
Enter
Sleep 1s
