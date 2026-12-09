# /doom: a raycaster in a panel. wasd/arrows move, space shoots, esc quits.
import math, time
import ex6

MAP = [
    "1111111111111111",
    "1..............1",
    "1..22.....3333.1",
    "1..2.......3...1",
    "1..2...........1",
    "1......44......1",
    "1......44...5..1",
    "1...........5..1",
    "1..3........5..1",
    "1..3...........1",
    "1..3333....22..1",
    "1..............1",
    "1111111111111111",
]
WALLS = {"1": (150, 40, 30), "2": (120, 120, 130), "3": (40, 130, 60), "4": (50, 80, 170), "5": (150, 110, 60)}
GUN = [
    "    kk    ",
    "   kggk   ",
    "   kgwk   ",
    "   kggk   ",
    "  kkggkk  ",
    " kgggggk  ",
    "skgdddgks ",
    "sskgggkss ",
]
PAL = {"k": (20, 20, 20), "g": (110, 110, 115), "w": (190, 190, 200), "d": (60, 60, 65), "s": (200, 140, 100)}


def shade(c, f):
    return (int(c[0] * f) & ~7, int(c[1] * f) & ~7, int(c[2] * f) & ~7)


class Doom:
    def __init__(self):
        self.x, self.y, self.a = 10.5, 11.5, -math.pi / 2
        self.imps = [[10.5, 4.5, 0], [5.5, 7.5, 0], [13.5, 9.5, 0]]  # x, y, time of death
        self.goal = [self.x, self.y, self.a]  # each keypress steps the goal; the view eases toward it
        self.fired = self.last = 0.0
        self.ammo = 50

    def keys(self, inpt, now):
        gx, gy, ga = self.goal
        for k in inpt._keys[:]:
            name = getattr(k, "name", None) or str(k)
            turn = {"a": -1, "KEY_LEFT": -1, "d": 1, "KEY_RIGHT": 1}.get(name, 0)
            walk = {"w": 1, "KEY_UP": 1, "s": -1, "KEY_DOWN": -1}.get(name, 0)
            if not (turn or walk or name == " "): continue
            inpt._keys.remove(k)
            ga += turn * 0.11
            nx, ny = gx + math.cos(ga) * walk * 0.2, gy + math.sin(ga) * walk * 0.2
            if MAP[int(gy)][int(nx + math.copysign(0.25, nx - gx))] == ".": gx = nx
            if MAP[int(ny + math.copysign(0.25, ny - gy))][int(gx)] == ".": gy = ny
            if name == " ": self.fire(now, gx, gy, ga)
        self.goal = [gx, gy, ga]

    def fire(self, now, x, y, a):
        if not self.ammo: return
        self.fired, self.ammo = now, self.ammo - 1
        for imp in self.imps:
            if imp[2]: continue
            dx, dy = imp[0] - x, imp[1] - y
            off = (math.atan2(dy, dx) - a + math.pi) % (2 * math.pi) - math.pi
            if abs(off) < math.atan(0.35 / math.hypot(dx, dy)) and self.cast(math.atan2(dy, dx))[0] > math.hypot(dx, dy) - 0.5:
                imp[2] = now
                return

    def update(self, dt):
        k = min(1, dt * 10)
        gx, gy, ga = self.goal
        moving = math.hypot(gx - self.x, gy - self.y) > 0.02
        self.x, self.y, self.a = self.x + (gx - self.x) * k, self.y + (gy - self.y) * k, self.a + (ga - self.a) * k
        return moving

    def cast(self, ang):
        """DDA ray: (distance, wall id, side, u along the wall)."""
        dx, dy = math.cos(ang) or 1e-9, math.sin(ang) or 1e-9
        mx, my = int(self.x), int(self.y)
        sx, sy = (1 if dx > 0 else -1), (1 if dy > 0 else -1)
        ddx, ddy = abs(1 / dx), abs(1 / dy)
        tx = ((mx + 1 - self.x) if dx > 0 else (self.x - mx)) * ddx
        ty = ((my + 1 - self.y) if dy > 0 else (self.y - my)) * ddy
        while True:
            if tx < ty: mx, tx, side, d = mx + sx, tx + ddx, 0, tx
            else: my, ty, side, d = my + sy, ty + ddy, 1, ty
            if MAP[my][mx] != ".":
                u = (self.y + d * dy) if side == 0 else (self.x + d * dx)
                return d, MAP[my][mx], side, u % 1

    def render(self, W, PH, now, moving):
        fov = 1.15
        focal = W / 2 / math.tan(fov / 2)
        hz = PH // 2
        sky = [shade((70, 60, 90), 0.2 + 0.8 * (1 - y / hz)) for y in range(hz)]
        ground = [shade((110, 80, 55), 0.15 + 0.85 * (y / (PH - hz))) for y in range(PH - hz)]
        px = [sky + ground for _ in range(W)]  # column-major
        zbuf = []
        for x in range(W):
            ray = math.atan((x - W / 2) / focal)
            d, wid, side, u = self.cast(self.a + ray)
            d *= math.cos(ray)
            zbuf.append(d)
            h = focal / d
            top = hz - h / 2
            base = shade(WALLS[wid], max(0.12, 1 - d / 11) * (0.7 if side else 1))
            mortar = shade(base, 0.45)
            col = px[x]
            for y in range(max(0, int(top)), min(PH, int(top + h) + 1)):
                v = (y - top) / h
                brick = (v * 4) % 1 < 0.12 or ((u * 2 + 0.5 * (int(v * 4) % 2)) % 1) < 0.06
                col[y] = mortar if brick else base
        for ix, iy, died in sorted(self.imps, key=lambda p: -math.hypot(p[0] - self.x, p[1] - self.y)):
            dying = (now - died) / 0.4 if died else 0
            if dying > 1: continue
            dx, dy = ix - self.x, iy - self.y
            depth = dx * math.cos(self.a) + dy * math.sin(self.a)
            if depth < 0.3: continue
            side_ = -dx * math.sin(self.a) + dy * math.cos(self.a)
            cx, size = W / 2 + side_ / depth * focal, focal / depth * 0.8
            bob = math.sin(now * 4 + ix) * size * 0.04 + dying * size * 0.7  # dying: sink into the floor
            for x in range(max(0, int(cx - size / 2)), min(W, int(cx + size / 2) + 1)):
                if zbuf[x] < depth: continue
                u = (x - cx) / size * 2
                for y in range(max(0, int(hz - size * 0.3 + bob)), min(PH, int(hz + size * 0.7))):
                    v = (y - hz - bob) / size  # -0.3 head .. 0.7 feet
                    c = imp_pixel(u, v)
                    if c: px[x][y] = (255, 240, 200) if dying and dying < 0.25 else shade(c, max(0.25, 1 - depth / 12))
        fire = now - self.fired < 0.12
        g = max(1, W // 40)
        gx = W // 2 - len(GUN[0]) * g // 2 + int(math.sin(now * 9) * 2 * moving)
        gy = PH - len(GUN) * g + int(abs(math.cos(now * 9)) * 2 * moving)
        for j, row in enumerate(GUN):
            for i, ch in enumerate(row):
                for a in range(g * g):
                    x, y = gx + i * g + a % g, gy + j * g + a // g
                    if ch != " " and 0 <= x < W and 0 <= y < PH:
                        px[x][y] = PAL[ch]
        if fire:
            for a in range(-3 * g, 3 * g + 1):
                for b in range(3 * g):
                    if abs(a) + b < 3 * g:
                        x, y = W // 2 + a, gy - 1 - b
                        if 0 <= x < W and 0 <= y < PH:
                            px[x][y] = (255, 230, 120) if abs(a) + b < 1.5 * g else (240, 120, 30)
        return px

    def draw(self, buf, inpt, r):
        now = time.time()
        dt, self.last = min(0.1, now - self.last), now
        self.keys(inpt, now)
        moving = self.update(dt)
        buf.fill(r, " ")
        buf.rect_line(r, txt_color=(150, 40, 30))
        buf.puts(r.x + 2, r.y, " doom.py ", txt_color=(240, 200, 80))
        inner = r.shrink(1, 1)
        W, H = inner.w, inner.h - 1
        px = self.render(W, H * 2, now, moving)
        for row in range(H):
            y = inner.y + row
            for x in range(W):
                buf.put(inner.x + x, y, "▀", txt_color=px[x][2 * row], bg_color=px[x][2 * row + 1])
        # minimap, top-left: one half-block per cell
        for row in range(0, len(MAP), 2):
            for mx in range(len(MAP[0])):
                c = [(0, 0, 0) if MAP[my][mx] == "." else WALLS[MAP[my][mx]] for my in (row, row + 1) if my < len(MAP)]
                for my in (row, row + 1):
                    if my < len(MAP) and (int(self.x), int(self.y)) == (mx, my): c[my - row] = (255, 255, 255)
                    if my < len(MAP) and any((int(i[0]), int(i[1])) == (mx, my) and not i[2] for i in self.imps): c[my - row] = (255, 60, 60)
                buf.put(inner.x + 1 + mx, inner.y + row // 2, "▀", txt_color=c[0], bg_color=c[-1])
        hud = f" AMMO {self.ammo} │ HEALTH 100% │ KILLS {sum(1 for i in self.imps if i[2])}/3 │ wasd move · space shoot · esc quit "
        y = inner.y + H
        buf.fill(ex6.Region(inner.x, y, W, 1), " ", bg_color=(60, 20, 15))
        buf.puts(inner.x + max(0, (W - len(hud)) // 2), y, hud[:W], txt_color=(240, 200, 80), bg_color=(60, 20, 15))


def imp_pixel(u, v):
    """Imp sprite in unit coords: u -1..1 across, v -0.3..0.7 down."""
    if (u * 1.0) ** 2 + ((v + 0.12) * 3.2) ** 2 < 0.12:  # head
        if abs(abs(u) - 0.12) < 0.06 and abs(v + 0.15) < 0.03: return (255, 230, 60)
        return (170, 50, 30)
    if abs(u) < 0.55 - v * 0.25 and 0 < v < 0.42: return (140, 40, 25)  # torso
    if abs(abs(u) - 0.2) < 0.1 and 0.42 <= v < 0.7: return (110, 30, 20)  # legs
    if abs(abs(u) - 0.62) < 0.1 and 0.02 < v < 0.35: return (160, 60, 35)  # arms
    return None


@ex6.command
def doom(tui):
    """Play DOOM. wasd/arrows move, space shoots, esc quits."""
    tui.ui_panel_stack.append(Doom().draw)
