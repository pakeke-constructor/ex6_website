# ex6: "reply with test 123.", /dmp, then print the dump (the entire context window).
Output media/explicit-ex6.webm
Source tapes/_settings.tape
# match explicit-cc.tape: panel is shown ~500px wide
Set FontSize 30
Set Width 1200
Set Height 750

Hide
Type "cd /d %TEMP%\ex6-demo\explicit && cls"
Enter
Type "ex6"
Enter
Sleep 5s
Show

Sleep 1s
Type "i"
Type "reply with test 123."
Sleep 500ms
Enter
Sleep 8s
Screenshot media/explicit-ex6.png
Type "/dmp"
Sleep 500ms
Enter
Sleep 3s

# ex6 has no quit command; exit hidden, then show the dump file
Hide
Type "/crash"
Enter
Sleep 2s
Type `for /d %d in ("%APPDATA%\ex6\logs\explicit-*") do @copy /y "%d\context_dump.txt" . >nul`
Enter
Type "cls"
Enter
Sleep 1s
Show

Type "type context_dump.txt"
Sleep 500ms
Enter
Sleep 1s
Screenshot media/explicit-ex6-dump.png
Sleep 5s
