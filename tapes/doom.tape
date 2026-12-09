# ex6 with demo/doom/_ex6/doom.py loaded: /doom opens a raycaster in a panel. ~10s of running around at 2x.
Output media/doom.webm
Source tapes/_settings.tape
Set PlaybackSpeed 2

Hide
Type "cd /d %TEMP%\ex6-demo\doom && cls"
Enter
Type "ex6"
Enter
Sleep 5s
Type "/doom"
Enter
Sleep 1s
Show

# up the hall, shoot the imp ahead
Up@80ms 10
Sleep 400ms
Screenshot media/doom.png
Space
Sleep 800ms
# turn left, shoot the imp by the pillar
Left@80ms 11
Sleep 300ms
Space
Sleep 800ms
# swing right, shoot the imp behind the column
Right@80ms 25
Sleep 300ms
Space
Sleep 800ms
# explore: north, west along the top, south, east
Left@80ms 14
Up@80ms 26
Sleep 300ms
Left@80ms 14
Up@80ms 28
Sleep 300ms
Left@80ms 14
Up@80ms 16
Sleep 300ms
Left@80ms 14
Up@80ms 6
Sleep 600ms

Hide
Escape
Type "/crash"
Enter
Sleep 2s
