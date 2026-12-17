#!/usr/bin/env python3
"""Tiny UML sequence-diagram renderer for the FITLY-PT project.

Usage:  python3 seqdiag.py input.seq output.png

Source format (one statement per line, '#' starts a comment):
    title <text>
    actor <Name> [as <Id>]                 stick-figure lifeline
    participant "<Name>" as <Id>           box lifeline
    A -> B : text                          synchronous message (solid line, filled arrow)
    A --> B : text                         reply (dashed line, open arrow)
    alt [guard] / else [guard] / end       combined fragment with operands
    opt [guard] ... end
    loop [guard] ... end
"""
import re
import sys
from PIL import Image, ImageDraw, ImageFont

S = 2                                    # supersampling factor
FONT = '/usr/share/fonts/truetype/liberation/LiberationSans-Regular.ttf'
BOLD = '/usr/share/fonts/truetype/liberation/LiberationSans-Bold.ttf'


def parse(path):
    title, parts, steps = '', [], []
    for raw in open(path, encoding='utf-8'):
        line = raw.split('#', 1)[0].strip() if not raw.strip().startswith('title') else raw.strip()
        if not line:
            continue
        if line.startswith('title '):
            title = line[6:].strip()
            continue
        m = re.match(r'(actor|participant)\s+"?([^"]+?)"?(?:\s+as\s+(\w+))?$', line)
        if m:
            kind, name, ident = m.groups()
            parts.append({'kind': kind, 'name': name, 'id': ident or name})
            continue
        m = re.match(r'(alt|opt|loop)\s*(\[.*\])?$', line)
        if m:
            steps.append(('open', m.group(1), m.group(2) or ''))
            continue
        m = re.match(r'else\s*(\[.*\])?$', line)
        if m:
            steps.append(('else', m.group(1) or ''))
            continue
        if line == 'end':
            steps.append(('end',))
            continue
        m = re.match(r'(\w+)\s*(-->|->)\s*(\w+)\s*:\s*(.*)$', line)
        if m:
            a, arrow, b, text = m.groups()
            steps.append(('msg', a, b, text, arrow == '-->'))
            continue
        raise SystemExit(f'cannot parse: {line}')
    return title, parts, steps


def render(src, out):
    title, parts, steps = parse(src)
    f = ImageFont.truetype(FONT, 15 * S)
    fb = ImageFont.truetype(BOLD, 15 * S)
    ft = ImageFont.truetype(BOLD, 20 * S)
    col_w, row_h, top = 300 * S, 46 * S, 70 * S
    margin = 60 * S
    xs = {p['id']: margin + i * col_w + 80 * S for i, p in enumerate(parts)}
    width = margin * 2 + (len(parts) - 1) * col_w + 160 * S

    # layout pass: give every step a y position
    y = top + 120 * S
    rows, stack, frags = [], [], []
    for st in steps:
        if st[0] == 'open':
            fr = {'kind': st[1], 'guard': st[2], 'y0': y, 'elses': [], 'depth': len(stack)}
            stack.append(fr)
            y += 36 * S
        elif st[0] == 'else':
            stack[-1]['elses'].append((y, st[1]))
            y += 36 * S
        elif st[0] == 'end':
            fr = stack.pop()
            fr['y1'] = y
            frags.append(fr)
            y += 22 * S
        else:
            rows.append((y, st))
            y += row_h
    height = y + 60 * S

    img = Image.new('RGB', (width, height), 'white')
    d = ImageDraw.Draw(img)
    d.text((width / 2, 24 * S), title, font=ft, fill='black', anchor='mm')

    # fragments (drawn first, behind messages)
    used = [x for x in xs.values()]
    left, right = min(used) - 70 * S, max(used) + 70 * S
    for fr in sorted(frags, key=lambda r: r['depth']):
        inset = fr['depth'] * 12 * S
        x0, x1 = left + inset, right - inset
        d.rectangle((x0, fr['y0'], x1, fr['y1']), outline='black', width=2 * S)
        tw = d.textlength(fr['kind'], font=fb)
        d.polygon([(x0, fr['y0']), (x0 + tw + 22 * S, fr['y0']), (x0 + tw + 22 * S, fr['y0'] + 16 * S),
                   (x0 + tw + 14 * S, fr['y0'] + 26 * S), (x0, fr['y0'] + 26 * S)], fill='#EEF3FA', outline='black')
        d.text((x0 + 8 * S, fr['y0'] + 4 * S), fr['kind'], font=fb, fill='black')
        d.text((x0 + tw + 34 * S, fr['y0'] + 5 * S), fr['guard'], font=fb, fill='#1F3864')
        for ey, g in fr['elses']:
            for xx in range(int(x0), int(x1), 14 * S):
                d.line((xx, ey, min(xx + 8 * S, x1), ey), fill='black', width=S)
            d.text((x0 + 12 * S, ey + 5 * S), g, font=fb, fill='#1F3864')

    # lifelines and heads
    for p in parts:
        x = xs[p['id']]
        for yy in range(top + 60 * S, height - 30 * S, 12 * S):
            d.line((x, yy, x, yy + 6 * S), fill='#555555', width=S)
        if p['kind'] == 'actor':
            cy = top
            d.ellipse((x - 9 * S, cy - 30 * S, x + 9 * S, cy - 12 * S), outline='black', width=2 * S)
            d.line((x, cy - 12 * S, x, cy + 14 * S), fill='black', width=2 * S)
            d.line((x - 16 * S, cy - 3 * S, x + 16 * S, cy - 3 * S), fill='black', width=2 * S)
            d.line((x, cy + 14 * S, x - 13 * S, cy + 34 * S), fill='black', width=2 * S)
            d.line((x, cy + 14 * S, x + 13 * S, cy + 34 * S), fill='black', width=2 * S)
            d.text((x, cy + 48 * S), p['name'], font=fb, fill='black', anchor='mm')
        else:
            w = max(d.textlength(p['name'], font=fb) + 30 * S, 150 * S)
            d.rectangle((x - w / 2, top - 30 * S, x + w / 2, top + 30 * S), fill='#EEF3FA', outline='black', width=2 * S)
            d.text((x, top), p['name'], font=fb, fill='black', anchor='mm')

    # messages
    for y, (_, a, b, text, reply) in rows:
        xa, xb = xs[a], xs[b]
        y = y + 26 * S
        if reply:
            step = 10 * S
            lo, hi = sorted((xa, xb))
            for xx in range(int(lo), int(hi), step):
                d.line((xx, y, min(xx + 6 * S, hi), y), fill='black', width=S + 1)
        else:
            d.line((xa, y, xb, y), fill='black', width=2 * S)
        sgn = 1 if xb > xa else -1
        tip = (xb, y)
        p1 = (xb - sgn * 13 * S, y - 6 * S)
        p2 = (xb - sgn * 13 * S, y + 6 * S)
        if reply:
            d.line((p1, tip, p2), fill='black', width=2 * S)
        else:
            d.polygon([tip, p1, p2], fill='black')
        d.text(((xa + xb) / 2, y - 12 * S), text, font=f, fill='black', anchor='mm')

    img = img.resize((width // S, height // S), Image.LANCZOS)
    img.save(out)


if __name__ == '__main__':
    render(sys.argv[1], sys.argv[2])
