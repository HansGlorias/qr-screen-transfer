"""Рисует docs/banner.svg (для README) и docs/social.svg (1280x640, из него docs/social.png — превью репозитория).
Запуск: python docs/make_banner.py docs."""
import random, sys
import numpy as np
import zxingcpp as z

OUT = sys.argv[1]
URL = 'https://github.com/HansGlorias/qr-screen-transfer'
qr = np.array(z.create_barcode(URL, z.BarcodeFormat.QRCode, ec_level='M').to_image(scale=1, add_quiet_zones=False)) < 128
N = qr.shape[0]

BG1, BG2 = '#0f172a', '#1e1b4b'
ACC1, ACC2 = '#38bdf8', '#a78bfa'
PAPER = '#f8fafc'


def qr_path(m, x0, y0, s):
    """Чёрные модули одним path (горизонтальные отрезки)."""
    d = []
    for r in range(m.shape[0]):
        c = 0
        while c < m.shape[1]:
            if m[r, c]:
                c1 = c
                while c1 < m.shape[1] and m[r, c1]:
                    c1 += 1
                d.append(f'M{x0 + c * s:.2f} {y0 + r * s:.2f}h{(c1 - c) * s:.2f}v{s:.2f}h{-(c1 - c) * s:.2f}z')
                c = c1
            else:
                c += 1
    return ''.join(d)


def file_icon(x, y, w, h, label, check=False):
    f = h * 0.24  # загнутый угол
    out = [f'<g filter="url(#sh)">',
           f'<path d="M{x} {y + 14}q0 -14 14 -14h{w - f - 14}l{f} {f}v{h - f - 14}q0 14 -14 14h{-(w - 28)}q-14 0 -14 -14z" fill="{PAPER}"/>',
           f'<path d="M{x + w - f} {y}v{f - 10}q0 10 10 10h{f - 10}z" fill="#cbd5e1"/>',
           '</g>']
    for i, k in enumerate((0.62, 0.74, 0.5, 0.68)):
        out.append(f'<rect x="{x + 22}" y="{y + h * 0.36 + i * 22}" width="{(w - 44) * k:.0f}" height="9" rx="4.5" fill="#cbd5e1"/>')
    out.append(f'<rect x="{x + 18}" y="{y + h - 46}" width="64" height="28" rx="7" fill="url(#acc)"/>'
               f'<text x="{x + 50}" y="{y + h - 26.5}" text-anchor="middle" font-size="15" font-weight="700" fill="#0f172a">{label}</text>')
    if check:
        cx, cy = x + w - 6, y + h - 6
        out.append(f'<circle cx="{cx}" cy="{cy}" r="24" fill="#22c55e" stroke="{BG1}" stroke-width="5"/>'
                   f'<path d="M{cx - 11} {cy}l7 7l14 -15" fill="none" stroke="#fff" stroke-width="5" stroke-linecap="round" stroke-linejoin="round"/>')
    return ''.join(out)


def stream(x0, x1, y, seed):
    """Поток маленьких «кодов»: растут к стрелке, в конце наконечник."""
    rnd = random.Random(seed)
    out, n = [], 5
    span = x1 - x0 - 34
    for i in range(n):
        s = 14 + i * 4
        cx = x0 + span * (i + 0.5) / n
        op = 0.35 + 0.65 * i / (n - 1)
        out.append(f'<g opacity="{op:.2f}"><rect x="{cx - s / 2:.1f}" y="{y - s / 2:.1f}" width="{s}" height="{s}" rx="3" fill="url(#acc)"/>')
        g = s / 5
        for r in range(1, 4):
            for c in range(1, 4):
                if rnd.random() < 0.5:
                    out.append(f'<rect x="{cx - s / 2 + c * g:.1f}" y="{y - s / 2 + r * g:.1f}" width="{g:.1f}" height="{g:.1f}" fill="{BG1}"/>')
        out.append('</g>')
    out.append(f'<path d="M{x1 - 30} {y - 17}l22 17l-22 17" fill="none" stroke="{ACC2}" stroke-width="7" stroke-linecap="round" stroke-linejoin="round"/>')
    return ''.join(out)


def monitor(cx, top, side):
    pad = 26
    w, h = side + 2 * pad + 60, side + 2 * pad
    x = cx - w / 2
    s = side / N
    return ''.join([
        f'<g filter="url(#sh)">',
        f'<rect x="{x}" y="{top}" width="{w}" height="{h}" rx="18" fill="#334155"/>',
        f'<rect x="{x + 12}" y="{top + 12}" width="{w - 24}" height="{h - 24}" rx="8" fill="{PAPER}"/>',
        f'<path d="M{cx - 34} {top + h}l-10 34h88l-10 -34z" fill="#475569"/>',
        f'<rect x="{cx - 70}" y="{top + h + 32}" width="140" height="10" rx="5" fill="#475569"/>',
        '</g>',
        f'<path d="{qr_path(qr, cx - side / 2, top + pad, s)}" fill="{BG1}"/>',
    ])


def scene(W, H, ox, oy, title=True):
    top = oy
    side = 200
    parts = [file_icon(ox, top + 26, 170, 214, 'файл'),
             stream(ox + 200, ox + 400, top + 133, 1),
             monitor(ox + 560, top, side),
             stream(ox + 720, ox + 920, top + 133, 2),
             file_icon(ox + 950, top + 26, 170, 214, 'файл', check=True)]
    if title:
        parts.append(f'<text x="{W / 2}" y="{top + 352}" text-anchor="middle" font-size="54" font-weight="800" fill="#f8fafc" letter-spacing="0.5">QR Screen Transfer</text>'
                     f'<text x="{W / 2}" y="{top + 398}" text-anchor="middle" font-size="24" fill="#cbd5e1">Файл через демонстрацию экрана: без сети, без общих папок, с проверкой и шифрованием</text>')
    return ''.join(parts)


def svg(W, H, oy):
    return f'''<svg xmlns="http://www.w3.org/2000/svg" width="{W}" height="{H}" viewBox="0 0 {W} {H}" font-family="Segoe UI, Helvetica, Arial, sans-serif">
<defs>
<linearGradient id="bg" x1="0" y1="0" x2="1" y2="1"><stop offset="0" stop-color="{BG1}"/><stop offset="1" stop-color="{BG2}"/></linearGradient>
<linearGradient id="acc" x1="0" y1="0" x2="1" y2="0"><stop offset="0" stop-color="{ACC1}"/><stop offset="1" stop-color="{ACC2}"/></linearGradient>
<radialGradient id="glow" cx="0.5" cy="0.4" r="0.5"><stop offset="0" stop-color="{ACC2}" stop-opacity="0.28"/><stop offset="1" stop-color="{ACC2}" stop-opacity="0"/></radialGradient>
<filter id="sh" x="-20%" y="-20%" width="140%" height="150%"><feDropShadow dx="0" dy="10" stdDeviation="12" flood-color="#000" flood-opacity="0.45"/></filter>
</defs>
<rect width="{W}" height="{H}" rx="{24 if H < 600 else 0}" fill="url(#bg)"/>
<ellipse cx="{W / 2}" cy="{oy + 140}" rx="420" ry="230" fill="url(#glow)"/>
{scene(W, H, (W - 1120) / 2, oy)}
</svg>
'''


open(f'{OUT}/banner.svg', 'w', encoding='utf-8').write(svg(1280, 480, 40))
open(f'{OUT}/social.svg', 'w', encoding='utf-8').write(svg(1280, 640, 120))
print('ok', N)
