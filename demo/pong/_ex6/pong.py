import colorsys, random, time
import ex6


def hue(h, v=1.0):
    r, g, b = colorsys.hsv_to_rgb(h % 1, 0.6, v)
    return (int(r * 255), int(g * 255), int(b * 255))


@ex6.command
def pong(tui):
    'Play pong. ESC to quit.'
    s = dict(bx=0.5, by=0.5, vx=0.8, vy=0.45, ly=0.5, ry=0.5, score=[0, 0], trail=[], t=time.time())

    def draw(buf, inpt, r):
        now = time.time()
        dt, s["t"] = min(now - s["t"], 0.05), now
        buf.fill(r, ' ')
        buf.rect_line(r, txt_color=(90, 90, 110))
        f = r.shrink(2, 1)
        ph = 5 / f.h  # paddle height, as a fraction of the field
        if inpt.consume('KEY_UP'): s["ly"] -= 0.1
        if inpt.consume('KEY_DOWN'): s["ly"] += 0.1

        # bots chase the ball, a little too slowly to be perfect
        for side, toward in (("ly", s["vx"] < 0), ("ry", s["vx"] > 0)):
            goal = s["by"] if toward else 0.5
            s[side] += max(-1, min(1, (goal - s[side]) * 8)) * 0.7 * dt
            s[side] = max(ph / 2, min(1 - ph / 2, s[side]))

        s["bx"] += s["vx"] * dt
        s["by"] += s["vy"] * dt
        if not 0 < s["by"] < 1:
            s["vy"] = -s["vy"]
            s["by"] = max(0, min(1, s["by"]))
        for side, edge, sign in (("ly", 0.03, 1), ("ry", 0.97, -1)):
            if (s["bx"] - edge) * sign < 0 and s["vx"] * sign < 0:
                if abs(s["by"] - s[side]) < ph / 2 + 0.03:
                    s["vx"] = -s["vx"] * 1.05
                    s["vy"] = max(-1.2, min(1.2, s["vy"] + (s["by"] - s[side]) * 2))
                elif not 0 < s["bx"] < 1:
                    s["score"][sign > 0] += 1
                    s.update(bx=0.5, by=random.random(), vx=0.8 * sign, vy=random.uniform(-0.5, 0.5))
                    s["trail"].clear()

        X = lambda fx: f.x + 1 + round(fx * (f.w - 4))
        Y = lambda fy: f.y + round(fy * (f.h - 1))
        for y in range(f.y, f.y + f.h, 2):
            buf.put(f.x + f.w // 2, y, '┊', txt_color=(60, 60, 75))
        score = f"{s['score'][0]}     {s['score'][1]}"
        buf.puts(f.x + (f.w - len(score)) // 2, f.y, score, txt_color=(230, 230, 230))
        for side, x, col in (("ly", f.x, (80, 200, 255)), ("ry", f.x + f.w - 1, (255, 90, 200))):
            for dy in range(-2, 3):
                buf.put(x, Y(s[side]) + dy, '█', txt_color=col)

        s["trail"] = (s["trail"] + [(X(s["bx"]), Y(s["by"]))])[-14:]
        for i, (x, y) in enumerate(s["trail"][:-1]):
            buf.puts(x, y, '▒▒' if i > 7 else '░░', txt_color=hue(now / 3 - i / 30, (i + 1) / 14))
        x, y = s["trail"][-1]
        buf.puts(x, y, '██', txt_color=hue(now / 3))

    tui.ui_panel_stack.append(draw)
