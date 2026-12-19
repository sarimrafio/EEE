"""
svglib — tiny SVG toolkit for circuit schematics, phasor diagrams and plots.
Everything is emitted as inline SVG whose colours come from CSS classes
(see assets/css/style.css) so diagrams follow the light/dark theme.
"""
import math, html, re

def esc(s):
    return html.escape(str(s), quote=False)

def f2(x):
    s = f"{x:.2f}"
    return s.rstrip('0').rstrip('.') if '.' in s else s

# ---------------------------------------------------------------- text
_tok = re.compile(r'([_^])(\{[^}]*\}|.)')

def rich_inner(s):
    """Convert V_s, V_{ab}, I^2 into tspans (dy-based so it works in every browser)."""
    out = []
    pos = 0
    shift = 0
    for m in _tok.finditer(s):
        if m.start() > pos:
            seg = esc(s[pos:m.start()])
            if shift:
                out.append(f'<tspan dy="{-shift}">{seg}</tspan>'); shift = 0
            else:
                out.append(seg)
        kind, body = m.group(1), m.group(2)
        if body.startswith('{'):
            body = body[1:-1]
        d = 4 if kind == '_' else -5
        if shift:  # a sub directly after a sub/sup: undo first
            out.append(f'<tspan dy="{-shift}"></tspan>'); shift = 0
        out.append(f'<tspan dy="{d}" font-size="74%">{esc(body)}</tspan>')
        shift = d
        pos = m.end()
    tail = esc(s[pos:])
    if tail:
        out.append(f'<tspan dy="{-shift}">{tail}</tspan>' if shift else tail)
    return ''.join(out)

def text(x, y, s, cls='', anchor='middle', extra=''):
    c = f' class="{cls}"' if cls else ''
    return f'<text x="{f2(x)}" y="{f2(y)}"{c} text-anchor="{anchor}"{extra}>{rich_inner(s)}</text>'

# ---------------------------------------------------------------- figure
class Fig:
    def __init__(self, w, h):
        self.w, self.h = w, h
        self.parts = []

    def add(self, s):
        self.parts.append(s); return self

    def svg(self, label=''):
        return (f'<svg viewBox="0 0 {self.w} {self.h}" role="img" aria-label="{esc(label)}" '
                f'xmlns="http://www.w3.org/2000/svg">' + ''.join(self.parts) + '</svg>')

    # --- primitives
    def line(self, x1, y1, x2, y2, cls='w'):
        return self.add(f'<line x1="{f2(x1)}" y1="{f2(y1)}" x2="{f2(x2)}" y2="{f2(y2)}" class="{cls}"/>')

    def wire(self, *pts, cls='w'):
        d = 'M' + ' L'.join(f'{f2(x)} {f2(y)}' for x, y in pts)
        return self.add(f'<path d="{d}" class="{cls}"/>')

    def rect(self, x, y, w, h, cls='bx', rx=8):
        return self.add(f'<rect x="{f2(x)}" y="{f2(y)}" width="{f2(w)}" height="{f2(h)}" rx="{rx}" class="{cls}"/>')

    def circle(self, cx, cy, r, cls='w'):
        return self.add(f'<circle cx="{f2(cx)}" cy="{f2(cy)}" r="{f2(r)}" class="{cls}"/>')

    def poly(self, pts, cls='w'):
        p = ' '.join(f'{f2(x)},{f2(y)}' for x, y in pts)
        return self.add(f'<polygon points="{p}" class="{cls}"/>')

    def path(self, d, cls='w'):
        return self.add(f'<path d="{d}" class="{cls}"/>')

    def text(self, x, y, s, cls='', anchor='middle', extra=''):
        return self.add(text(x, y, s, cls, anchor, extra))

    def dot(self, x, y, r=3.8, cls='fw'):
        return self.add(f'<circle cx="{f2(x)}" cy="{f2(y)}" r="{r}" class="{cls}"/>')

    def arrow(self, x1, y1, x2, y2, cls='sy', fcls='fy', head=9, width_cls=None):
        a = math.atan2(y2 - y1, x2 - x1)
        L = math.hypot(x2 - x1, y2 - y1)
        if L < 2: return self
        bx, by = x2 - head * math.cos(a), y2 - head * math.sin(a)
        px, py = -math.sin(a) * head * .42, math.cos(a) * head * .42
        self.add(f'<line x1="{f2(x1)}" y1="{f2(y1)}" x2="{f2(bx)}" y2="{f2(by)}" class="{cls}"/>')
        self.add(f'<polygon points="{f2(x2)},{f2(y2)} {f2(bx+px)},{f2(by+py)} {f2(bx-px)},{f2(by-py)}" class="{fcls}"/>')
        return self

    def arrow2(self, x1, y1, x2, y2, cls='sm', fcls='fm', head=7):
        self.arrow(x1, y1, x2, y2, cls, fcls, head)
        self.arrow(x2, y2, x1, y1, cls, fcls, head)
        return self

    def arc_arrow(self, cx, cy, r, a1, a2, cls='si', fcls='fi', head=9):
        """circular arc from angle a1 to a2 (degrees, math convention: ccw positive, y up) with head at a2."""
        def P(a):
            t = math.radians(a)
            return cx + r * math.cos(t), cy - r * math.sin(t)
        x1, y1 = P(a1); x2, y2 = P(a2)
        large = 1 if abs(a2 - a1) > 180 else 0
        sweep = 0 if a2 > a1 else 1   # screen y is flipped: ccw (math) = sweep 0
        # pull the end back a bit so the head sits on the arc
        da = math.degrees(head / r) * (1 if a2 > a1 else -1) * 0.8
        xe, ye = P(a2 - da)
        self.add(f'<path d="M{f2(x1)} {f2(y1)} A{f2(r)} {f2(r)} 0 {large} {sweep} {f2(xe)} {f2(ye)}" class="{cls}"/>')
        # arrow head tangent
        tx, ty = (-math.sin(math.radians(a2)), -math.cos(math.radians(a2)))
        if a2 < a1: tx, ty = -tx, -ty
        # tangent for ccw motion at angle a2 in screen coords
        t = math.radians(a2)
        dx, dy = (-math.sin(t), -math.cos(t))   # derivative of (cos, -sin)
        if a2 < a1: dx, dy = -dx, -dy
        x2h, y2h = x2, y2
        bx, by = x2h - dx * head, y2h - dy * head
        px, py = -dy * head * .42, dx * head * .42
        self.add(f'<polygon points="{f2(x2h)},{f2(y2h)} {f2(bx+px)},{f2(by+py)} {f2(bx-px)},{f2(by-py)}" class="{fcls}"/>')
        return self

    def gnd(self, x, y, cls='w'):
        self.line(x, y, x, y + 10, cls)
        self.line(x - 14, y + 10, x + 14, y + 10, cls)
        self.line(x - 9, y + 16, x + 9, y + 16, cls)
        self.line(x - 4, y + 22, x + 4, y + 22, cls)
        return self

    def node(self, x, y, label='', pos='top', cls='l'):
        self.dot(x, y)
        if label:
            dx, dy, an = {'top': (0, -10, 'middle'), 'bottom': (0, 20, 'middle'),
                          'left': (-10, 5, 'end'), 'right': (10, 5, 'start')}[pos]
            self.text(x + dx, y + dy, label, cls + ' b', an)
        return self

    def terminal(self, x, y, label='', pos='top'):
        self.circle(x, y, 4, 'w fs')
        if label:
            dx, dy, an = {'top': (0, -10, 'middle'), 'bottom': (0, 20, 'middle'),
                          'left': (-10, 5, 'end'), 'right': (10, 5, 'start')}[pos]
            self.text(x + dx, y + dy, label, 'l b', an)
        return self

    def box(self, x, y, w, h, label='', cls='bx', lcls='l b'):
        self.rect(x, y, w, h, cls)
        if label:
            self.text(x + w / 2, y + h / 2 + 5, label, lcls)
        return self

    # --- components along an axis
    HB = {'R': 11, 'L': 10, 'C': 16, 'V': 18, 'AC': 18, 'I': 18, 'VD': 22, 'ID': 22, 'Z': 15, 'SW': 14, 'LOAD': 18, 'LAMP': 18}

    def comp(self, kind, x1, y1, x2, y2, label='', value='', pos=None, pol=1, lcls='', vcls='s m', gap=None):
        dx, dy = x2 - x1, y2 - y1
        L = math.hypot(dx, dy)
        ang = math.degrees(math.atan2(dy, dx))
        cx, cy = (x1 + x2) / 2, (y1 + y2) / 2
        horiz = abs(dy) < abs(dx)
        half = {'R': 28, 'L': 28, 'C': 5, 'V': 18, 'AC': 18, 'I': 18, 'VD': 22, 'ID': 22, 'Z': 28, 'SW': 22, 'LOAD': 18, 'LAMP': 18}[kind]
        if kind == 'C' and gap: half = gap / 2
        g = [f'<g transform="translate({f2(x1)} {f2(y1)}) rotate({f2(ang)})">']
        m = L / 2
        g.append(f'<path d="M0 0 L{f2(m-half)} 0 M{f2(m+half)} 0 L{f2(L)} 0" class="w"/>')
        if kind == 'R':
            xs = [-28, -23.33, -14, -4.67, 4.67, 14, 23.33, 28]
            ys = [0, -9, 9, -9, 9, -9, 9, 0]
            # nicer 6-peak zigzag
            pts = [(-28, 0), (-23, -9), (-14, 9), (-5, -9), (4, 9), (13, -9), (22, 9), (28, 0)]
            g.append('<path d="M' + ' L'.join(f'{f2(m+a)} {f2(b)}' for a, b in pts) + '" class="w"/>')
        elif kind == 'L':
            d = f'M{f2(m-28)} 0 ' + ''.join('a7 7 0 0 1 14 0 ' for _ in range(4))
            g.append(f'<path d="{d}" class="w"/>')
        elif kind == 'C':
            h = 15
            g.append(f'<path d="M{f2(m-half)} {-h} L{f2(m-half)} {h} M{f2(m+half)} {-h} L{f2(m+half)} {h}" class="wt"/>')
        elif kind in ('V', 'AC', 'I'):
            g.append(f'<circle cx="{f2(m)}" cy="0" r="18" class="bx"/>')
            if kind == 'V':
                p, q = (m + 8, m - 8) if pol > 0 else (m - 8, m + 8)
                g.append(f'<path d="M{f2(p-4)} 0 L{f2(p+4)} 0 M{f2(p)} -4 L{f2(p)} 4 M{f2(q-4)} 0 L{f2(q+4)} 0" class="w thin"/>')
            elif kind == 'AC':
                g.append(f'<path d="M{f2(m-10)} 0 q5 -11 10 0 t10 0" class="w thin"/>')
            else:
                a, b = (m - 9, m + 9) if pol > 0 else (m + 9, m - 9)
                g.append(f'<path d="M{f2(a)} 0 L{f2(b)} 0" class="w thin"/>')
                s = 1 if pol > 0 else -1
                g.append(f'<polygon points="{f2(b)},0 {f2(b-s*7)},-4.5 {f2(b-s*7)},4.5" class="fw"/>')
        elif kind in ('VD', 'ID'):
            g.append(f'<polygon points="{f2(m)},-22 {f2(m+22)},0 {f2(m)},22 {f2(m-22)},0" class="bx"/>')
            if kind == 'VD':
                p, q = (m + 9, m - 9) if pol > 0 else (m - 9, m + 9)
                g.append(f'<path d="M{f2(p-4)} 0 L{f2(p+4)} 0 M{f2(p)} -4 L{f2(p)} 4 M{f2(q-4)} 0 L{f2(q+4)} 0" class="w thin"/>')
            else:
                a, b = (m - 10, m + 10) if pol > 0 else (m + 10, m - 10)
                s = 1 if pol > 0 else -1
                g.append(f'<path d="M{f2(a)} 0 L{f2(b)} 0" class="w thin"/>')
                g.append(f'<polygon points="{f2(b)},0 {f2(b-s*7)},-4.5 {f2(b-s*7)},4.5" class="fw"/>')
        elif kind == 'Z':
            g.append(f'<rect x="{f2(m-28)}" y="-14" width="56" height="28" rx="3" class="bx"/>')
        elif kind == 'SW':
            g.append(f'<circle cx="{f2(m-22)}" cy="0" r="3" class="w fs"/><circle cx="{f2(m+22)}" cy="0" r="3" class="w fs"/>')
            g.append(f'<path d="M{f2(m-22)} 0 L{f2(m+14)} -16" class="w"/>')
        elif kind in ('LOAD', 'LAMP'):
            g.append(f'<circle cx="{f2(m)}" cy="0" r="18" class="bx"/><path d="M{f2(m-12)} -12 L{f2(m+12)} 12 M{f2(m-12)} 12 L{f2(m+12)} -12" class="w thin"/>')
        g.append('</g>')
        self.add(''.join(g))
        # labels in absolute orientation
        hb = self.HB[kind]
        if pos is None:
            pos = 'top' if horiz else 'right'
        two = bool(value)
        if pos == 'top':
            self.text(cx, cy - hb - 7 - (15 if two else 0), label, lcls or 'l b')
            if two: self.text(cx, cy - hb - 7, value, vcls)
        elif pos == 'bottom':
            self.text(cx, cy + hb + 17, label, lcls or 'l b')
            if two: self.text(cx, cy + hb + 33, value, vcls)
        elif pos in ('left', 'right') and kind in ('R', 'L', 'Z') and 15 < abs(ang) % 180 < 75 or 105 < abs(ang) % 180 < 165 and pos in ('left', 'right') and kind in ('R', 'L', 'Z'):
            # diagonal part: the body sticks out sideways, so push the label further from the centre
            ext = max(0, 28 * abs(math.cos(math.radians(ang))) + 9 * abs(math.sin(math.radians(ang))) - hb)
            hb = hb + ext
            if pos == 'left':
                self.text(cx - hb - 9, cy + (-2 if two else 5), label, lcls or 'l b', 'end')
                if two: self.text(cx - hb - 9, cy + 14, value, vcls, 'end')
            else:
                self.text(cx + hb + 9, cy + (-2 if two else 5), label, lcls or 'l b', 'start')
                if two: self.text(cx + hb + 9, cy + 14, value, vcls, 'start')
        elif pos == 'left':
            self.text(cx - hb - 9, cy + (-2 if two else 5), label, lcls or 'l b', 'end')
            if two: self.text(cx - hb - 9, cy + 14, value, vcls, 'end')
        else:
            self.text(cx + hb + 9, cy + (-2 if two else 5), label, lcls or 'l b', 'start')
            if two: self.text(cx + hb + 9, cy + 14, value, vcls, 'start')
        return self

    # shorthand
    def R(self, *a, **k): return self.comp('R', *a, **k)
    def Lc(self, *a, **k): return self.comp('L', *a, **k)
    def Cc(self, *a, **k): return self.comp('C', *a, **k)
    def Vs(self, *a, **k): return self.comp('V', *a, **k)
    def AC(self, *a, **k): return self.comp('AC', *a, **k)
    def Is(self, *a, **k): return self.comp('I', *a, **k)
    def Z(self, *a, **k): return self.comp('Z', *a, **k)

    # --- annotations
    def volt(self, xa, ya, xb, yb, label, off=30, cls='tv', side=1):
        """voltage arrow from a (−) to b (+), offset perpendicular by off."""
        dx, dy = xb - xa, yb - ya
        L = math.hypot(dx, dy) or 1
        nx, ny = -dy / L * side, dx / L * side
        ax, ay, bx, by = xa + nx * off, ya + ny * off, xb + nx * off, yb + ny * off
        lc = 'sv' if cls == 'tv' else 'si'
        fc = 'fv' if cls == 'tv' else 'fi'
        self.line(xa, ya, ax, ay, 'sm thin dash') if False else None
        self.arrow(ax, ay, bx, by, lc + ' thin', fc, 8)
        mx, my = (ax + bx) / 2 + nx * 12, (ay + by) / 2 + ny * 12 + 4
        self.text(mx, my, label, cls + ' b')
        return self

    def cur(self, x1, y1, x2, y2, label='', lpos=(0, -10), cls='ti', anchor='middle'):
        lc = 'si' if cls == 'ti' else ('sp' if cls == 'tp' else 'sv')
        fc = {'ti': 'fi', 'tp': 'fp', 'tv': 'fv', 'tg': 'fg', 'tr': 'fr', 'tpu': 'fpu', 'ty': 'fy'}.get(cls, 'fi')
        lc = {'ti': 'si', 'tp': 'sp', 'tv': 'sv', 'tg': 'sg', 'tr': 'sr', 'tpu': 'spu', 'ty': 'sy'}.get(cls, 'si')
        self.arrow(x1, y1, x2, y2, lc, fc, 9)
        if label:
            self.text((x1 + x2) / 2 + lpos[0], (y1 + y2) / 2 + lpos[1], label, cls + ' b', anchor)
        return self

    def loop(self, cx, cy, r, label='', cw=True, cls='ti', a1=None, a2=None):
        """mesh-current loop arrow. cw=True → clockwise."""
        lc = {'ti': 'si', 'tg': 'sg', 'tp': 'sp', 'tv': 'sv', 'tpu': 'spu', 'tr': 'sr', 'ty': 'sy'}[cls]
        fc = {'ti': 'fi', 'tg': 'fg', 'tp': 'fp', 'tv': 'fv', 'tpu': 'fpu', 'tr': 'fr', 'ty': 'fy'}[cls]
        if cw:
            self.arc_arrow(cx, cy, r, a1 if a1 is not None else 150, a2 if a2 is not None else -110, lc + ' thin', fc, 9)
        else:
            self.arc_arrow(cx, cy, r, a1 if a1 is not None else 30, a2 if a2 is not None else 290, lc + ' thin', fc, 9)
        if label:
            self.text(cx, cy + 5, label, cls + ' b l')
        return self

    def transformer(self, xl, xr, yt, yb, n_left='N_1', n_right='N_2', dots=True, core=True):
        """two vertical coils between yt..yb with an iron core in the middle. returns terminal coordinates."""
        mid = (xl + xr) / 2
        self.comp('L', xl, yb, xl, yt)  # draws on the vertical; coil bumps bulge left/up -> fine
        self.comp('L', xr, yt, xr, yb)
        if core:
            self.line(mid - 5, yt - 6, mid - 5, yb + 6, 'wt')
            self.line(mid + 5, yt - 6, mid + 5, yb + 6, 'wt')
        return self


# ---------------------------------------------------------------- axes for static plots
class Axes:
    def __init__(self, fig, x, y, w, h, xmin, xmax, ymin, ymax):
        self.f, self.x, self.y, self.w, self.h = fig, x, y, w, h
        self.xmin, self.xmax, self.ymin, self.ymax = xmin, xmax, ymin, ymax

    def X(self, v): return self.x + (v - self.xmin) / (self.xmax - self.xmin) * self.w
    def Y(self, v): return self.y + self.h - (v - self.ymin) / (self.ymax - self.ymin) * self.h

    def frame(self, grid_x=None, grid_y=None, xlabel='', ylabel='', box=False):
        f = self.f
        for gx in (grid_x or []):
            f.line(self.X(gx), self.y, self.X(gx), self.y + self.h, 'gr')
        for gy in (grid_y or []):
            f.line(self.x, self.Y(gy), self.x + self.w, self.Y(gy), 'gr')
        if box: f.rect(self.x, self.y, self.w, self.h, 'ax fn', 0)
        # zero axes
        y0 = self.Y(0) if self.ymin <= 0 <= self.ymax else self.y + self.h
        x0 = self.X(0) if self.xmin <= 0 <= self.xmax else self.x
        f.arrow(self.x - 4, y0, self.x + self.w + 10, y0, 'ax', 'fm', 8)
        f.arrow(x0, self.y + self.h + 4, x0, self.y - 10, 'ax', 'fm', 8)
        if xlabel: f.text(self.x + self.w + 12, y0 + 4, xlabel, 's m', 'start')
        if ylabel: f.text(x0, self.y - 14, ylabel, 's m')
        return self

    def xticks(self, ticks, y_off=16):
        y0 = self.Y(0) if self.ymin <= 0 <= self.ymax else self.y + self.h
        for v, lab in ticks:
            self.f.line(self.X(v), y0 - 3, self.X(v), y0 + 3, 'ax')
            self.f.text(self.X(v), y0 + y_off, lab, 's m')
        return self

    def yticks(self, ticks, x_off=-8):
        x0 = self.X(0) if self.xmin <= 0 <= self.xmax else self.x
        for v, lab in ticks:
            self.f.line(x0 - 3, self.Y(v), x0 + 3, self.Y(v), 'ax')
            self.f.text(x0 + x_off, self.Y(v) + 4, lab, 's m', 'end')
        return self

    def curve(self, fn, cls='sv', n=240, x0=None, x1=None):
        a = self.xmin if x0 is None else x0
        b = self.xmax if x1 is None else x1
        pts = []
        for k in range(n + 1):
            xv = a + (b - a) * k / n
            yv = fn(xv)
            yv = max(self.ymin - (self.ymax - self.ymin) * .2, min(self.ymax + (self.ymax - self.ymin) * .2, yv))
            pts.append((self.X(xv), self.Y(yv)))
        self.f.add('<path d="M' + ' L'.join(f'{f2(a)} {f2(b)}' for a, b in pts) + f'" class="{cls}"/>')
        return self

    def fill(self, fn, a, b, base=0, cls='fillv', n=160):
        pts = [(self.X(a), self.Y(base))]
        for k in range(n + 1):
            xv = a + (b - a) * k / n
            pts.append((self.X(xv), self.Y(fn(xv))))
        pts.append((self.X(b), self.Y(base)))
        self.f.add('<path d="M' + ' L'.join(f'{f2(a)} {f2(b)}' for a, b in pts) + f' Z" class="{cls}"/>')
        return self

    def vline(self, xv, cls='sm dash', y0=None, y1=None):
        self.f.line(self.X(xv), self.Y(self.ymin if y0 is None else y0), self.X(xv), self.Y(self.ymax if y1 is None else y1), cls); return self

    def hline(self, yv, cls='sm dash', x0=None, x1=None):
        self.f.line(self.X(self.xmin if x0 is None else x0), self.Y(yv), self.X(self.xmax if x1 is None else x1), self.Y(yv), cls); return self

    def label(self, xv, yv, s, cls='s', anchor='middle', dx=0, dy=0):
        self.f.text(self.X(xv) + dx, self.Y(yv) + dy, s, cls, anchor); return self

    def dot(self, xv, yv, cls='fy', r=4.5):
        self.f.dot(self.X(xv), self.Y(yv), r, cls); return self

    def dim(self, x1, y1, x2, y2, label='', dx=0, dy=0, cls='s'):
        self.f.arrow2(self.X(x1), self.Y(y1), self.X(x2), self.Y(y2))
        if label: self.f.text((self.X(x1) + self.X(x2)) / 2 + dx, (self.Y(y1) + self.Y(y2)) / 2 + dy, label, cls)
        return self


# ---------------------------------------------------------------- phasor diagram
class Phasors:
    """Phasor diagram with math coordinates (x right, y up) mapped to pixels."""
    def __init__(self, fig, ox, oy, scale):
        self.f, self.ox, self.oy, self.k = fig, ox, oy, scale

    def P(self, x, y): return self.ox + x * self.k, self.oy - y * self.k

    def axes(self, xr=(-1.2, 1.2), yr=(-1.2, 1.2), lab=True):
        f = self.f
        f.arrow(*self.P(xr[0], 0), *self.P(xr[1], 0), 'ax', 'fm', 8)
        f.arrow(*self.P(0, yr[0]), *self.P(0, yr[1]), 'ax', 'fm', 8)
        if lab:
            x, y = self.P(xr[1], 0); f.text(x + 4, y + 16, 'Re', 's m', 'end')
            x, y = self.P(0, yr[1]); f.text(x + 12, y + 8, 'Im', 's m', 'start')
        return self

    def circle(self, r, cls='grd'):
        self.f.circle(self.ox, self.oy, r * self.k, cls); return self

    def vec(self, x, y, label='', cls='sv', fcls='fv', tcls='tv', start=(0, 0), ldx=8, ldy=-6, anchor='start', head=10, dashed=False):
        sx, sy = self.P(*start)
        ex, ey = self.P(start[0] + x, start[1] + y)
        self.f.arrow(sx, sy, ex, ey, cls + (' dash' if dashed else ''), fcls, head)
        if label:
            self.f.text(ex + ldx, ey + ldy, label, tcls + ' b', anchor)
        return self

    def polar(self, r, deg, label='', **k):
        t = math.radians(deg)
        return self.vec(r * math.cos(t), r * math.sin(t), label, **k)

    def dash(self, x1, y1, x2, y2, cls='sm dash'):
        a = self.P(x1, y1); b = self.P(x2, y2)
        self.f.line(a[0], a[1], b[0], b[1], cls); return self

    def angle(self, r, a1, a2, label='', cls='sm', tcls='s m', start=(0, 0), ldx=0, ldy=0):
        """arc from angle a1 to a2 degrees, radius r (in data units)."""
        sx, sy = self.P(*start)
        R = r * self.k
        def pt(a):
            t = math.radians(a); return sx + R * math.cos(t), sy - R * math.sin(t)
        p1, p2 = pt(a1), pt(a2)
        sweep = 0 if a2 > a1 else 1
        large = 1 if abs(a2 - a1) > 180 else 0
        self.f.path(f'M{f2(p1[0])} {f2(p1[1])} A{f2(R)} {f2(R)} 0 {large} {sweep} {f2(p2[0])} {f2(p2[1])}', cls)
        if label:
            m = (a1 + a2) / 2
            t = math.radians(m)
            self.f.text(sx + (R + 14) * math.cos(t) + ldx, sy - (R + 14) * math.sin(t) + 4 + ldy, label, tcls)
        return self
