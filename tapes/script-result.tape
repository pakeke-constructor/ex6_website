# ex6 with demo/script/_ex6/rainbow.py loaded: a prefilled reply (demo/script/_ex6/demo.py) renders as an animated rainbow.
# Run via: py tapes/script-result.py (raw PNG frames -> crisp, seamlessly looping webm).
Output tapes/_frames/script-result/
Source tapes/_settings.tape
# 2x the ~1050px it's shown at
Set FontSize 32
Set Width 1920
Set Height 1200
Set Padding 32
Set Framerate 30

Hide
Type "cd /d %TEMP%\ex6-demo\script && cls"
Enter
Type "ex6"
Enter
Sleep 5s
Show

Sleep 8s

Hide
Type "/crash"
Enter
Sleep 1s
