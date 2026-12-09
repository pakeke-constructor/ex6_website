import colorsys, time
import ex6

# What if we just like, made everything look rainbow?
# that'd be cool

def rainbow(line):
    def draw(buf, x, y, w):
        wr = buf.writer(x, y, w)
        for i, ch in enumerate(line):
            hue = (i / 60 + y / 20 - time.time() / 2) % 1
            r, g, b = colorsys.hsv_to_rgb(hue, 0.55, 1)
            wr.put(ch, txt_color=(int(r * 255), int(g * 255), int(b * 255)))
        return wr.lines
    return draw


@ex6.output_renderer
def rainbow_replies(lines, msg, ctx):
    if msg.role == "assistant":
        lines[:] = [rainbow(l) if isinstance(l, str) else l for l in lines]
