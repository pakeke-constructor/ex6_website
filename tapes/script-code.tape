# Typing demo/script/_ex6/rainbow.py into vim (the whole plugin).
Output media/script-code.webm
Source tapes/_settings.tape
Set TypingSpeed 20ms

Hide
Type "cd /d %TEMP%\ex6-demo\script && del _ex6\rainbow.py && cls"
Enter
Type `C:\_PROGRAMMING\Git\usr\bin\vim.exe -u NONE -N -c "syntax on | set ft=python paste nu ls=2 bg=dark" _ex6\rainbow.py`
Enter
Sleep 2s
Show

Sleep 500ms
Type "i"
Type "import colorsys, time"
Enter
Type "import ex6"
Enter
Enter
Enter
Type "def rainbow(line):"
Enter
Type "    def draw(buf, x, y, w):"
Enter
Type "        wr = buf.writer(x, y, w)"
Enter
Type "        for i, ch in enumerate(line):"
Enter
Type "            hue = (i / 60 + y / 20 - time.time() / 2) % 1"
Enter
Type "            r, g, b = colorsys.hsv_to_rgb(hue, 0.55, 1)"
Enter
Type "            wr.put(ch, txt_color=(int(r * 255), int(g * 255), int(b * 255)))"
Enter
Type "        return wr.lines"
Enter
Type "    return draw"
Enter
Enter
Enter
Type "@ex6.output_renderer"
Enter
Type "def rainbow_replies(lines, msg, ctx):"
Enter
Type `    if msg.role == "assistant":`
Enter
Type "        lines[:] = [rainbow(l) if isinstance(l, str) else l for l in lines]"
Escape
Sleep 500ms
Type ":w"
Enter
Sleep 1s
Screenshot media/script-code.png
Sleep 3s

Hide
Type ":q"
Enter
Sleep 1s
