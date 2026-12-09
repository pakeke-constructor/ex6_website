# ex6: "reply with test 123."
Output tapes/_frames/explicit-ex6/
Source tapes/_settings.tape
# match explicit-cc.tape: panel is shown ~500px wide
Set FontSize 30
Set Width 1200
Set Height 750
Set Padding 20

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
Sleep 1s

Hide
Type "/crash"
Enter
Sleep 2s
