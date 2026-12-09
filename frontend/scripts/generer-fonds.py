"""Genere les images de fond de l'accueil (public/images/backgrounds/*.webp).

Images originales, abstraites, aux couleurs du site : un motif par section, trois plans
(lointain tres floute, median floute, proche net), bords fondus dans un fond noir.
A l'affichage, l'image sert de masque de luminance a une couleur du theme (globals.css,
.fond) : le noir disparait. Opaques, elles se compressent bien mieux qu'avec un canal
alpha, qui casse les degrades flous en paliers.

    python3 scripts/generer-fonds.py      (depuis frontend/, demande ImageMagick avec librsvg)
"""
import math
import random
import subprocess
import tempfile
from pathlib import Path

W, H = 1600, 1000
VERT, MENTHE, AMBRE = "#589c80", "#7cc3a5", "#ebae29"
SORTIE = Path(__file__).resolve().parent.parent / "public" / "images" / "backgrounds"


def svg(lointain, median, proche, fondu=(0.5, 0.5, 0.75)):
    cx, cy, r = fondu
    return f"""<svg xmlns="http://www.w3.org/2000/svg" width="{W}" height="{H}" viewBox="0 0 {W} {H}">
<defs>
  <filter id="loin" x="-50%" y="-50%" width="200%" height="200%"><feGaussianBlur stdDeviation="46"/></filter>
  <filter id="mi" x="-50%" y="-50%" width="200%" height="200%"><feGaussianBlur stdDeviation="4"/></filter>
  <radialGradient id="g" cx="{cx * W}" cy="{cy * H}" r="{r * W}" gradientUnits="userSpaceOnUse">
    <stop offset="0" stop-color="#fff"/><stop offset=".55" stop-color="#fff" stop-opacity=".8"/>
    <stop offset="1" stop-color="#fff" stop-opacity="0"/>
  </radialGradient>
  <mask id="fondu"><rect width="{W}" height="{H}" fill="url(#g)"/></mask>
</defs>
<rect width="{W}" height="{H}" fill="#000"/>
<g mask="url(#fondu)">
  <g filter="url(#loin)" opacity=".5">{lointain}</g>
  <g filter="url(#mi)" opacity=".7">{median}</g>
  <g>{proche}</g>
</g>
</svg>"""


def rond(x, y, r, couleur, o=1.0):
    return f'<circle cx="{x:.0f}" cy="{y:.0f}" r="{r:.1f}" fill="{couleur}" opacity="{o:.2f}"/>'


def trait(x1, y1, x2, y2, couleur=VERT, l=1.2, o=1.0, extra=""):
    return f'<line x1="{x1:.0f}" y1="{y1:.0f}" x2="{x2:.0f}" y2="{y2:.0f}" stroke="{couleur}" stroke-width="{l}" opacity="{o:.2f}" stroke-linecap="round" {extra}/>'


def orbes(n, rmin=50, rmax=150, couleurs=(VERT, MENTHE)):
    return "".join(rond(random.uniform(0, W), random.uniform(0, H), random.uniform(rmin, rmax), random.choice(couleurs), random.uniform(.4, .8)) for _ in range(n))


def particules(n, zone=(0, 0, W, H), rmax=2.6, ambre=.12):
    x0, y0, x1, y1 = zone
    return "".join(
        rond(random.uniform(x0, x1), random.uniform(y0, y1), random.uniform(.8, rmax), AMBRE if random.random() < ambre else MENTHE, random.uniform(.35, .9))
        for _ in range(n)
    )


def reseau(points, portee, l=1.1):
    """Relie les points proches : plus ils sont loin, plus le trait s'efface."""
    traits = []
    for i, (x1, y1) in enumerate(points):
        for x2, y2 in points[i + 1:]:
            d = math.dist((x1, y1), (x2, y2))
            if d < portee:
                traits.append(trait(x1, y1, x2, y2, VERT, l, .9 * (1 - d / portee)))
    noeuds = "".join(rond(x, y, random.uniform(1.6, 3.6), AMBRE if random.random() < .08 else MENTHE, .95) for x, y in points)
    return "".join(traits) + noeuds


def vague(n, amplitude=.18, dispersion=.11):
    return [(x, H * .5 + math.sin(x / W * math.tau * 1.1) * H * amplitude + random.gauss(0, H * dispersion)) for x in (random.uniform(0, W) for _ in range(n))]


def carte(x, y, w, h, angle, couleur=VERT, lignes=4):
    contenu = "".join(
        f'<rect x="{x + 14}" y="{y + 18 + i * 18}" width="{(w - 28) * random.uniform(.45, 1):.0f}" height="5" rx="2.5" fill="{couleur}" opacity=".55"/>'
        for i in range(lignes)
    )
    return (f'<g transform="rotate({angle:.1f} {x + w / 2:.0f} {y + h / 2:.0f})">'
            f'<rect x="{x}" y="{y}" width="{w}" height="{h}" rx="14" fill="none" stroke="{couleur}" stroke-width="1.6"/>{contenu}</g>')


def enveloppe(x, y, w, angle, couleur=VERT, l=1.6):
    h = w * .66
    return (f'<g transform="rotate({angle:.1f} {x + w / 2:.0f} {y + h / 2:.0f})" fill="none" stroke="{couleur}" stroke-width="{l}" stroke-linejoin="round">'
            f'<rect x="{x}" y="{y}" width="{w:.0f}" height="{h:.0f}" rx="{w * .08:.0f}"/>'
            f'<path d="M{x + w * .06:.0f} {y + h * .12:.0f} L{x + w / 2:.0f} {y + h * .55:.0f} L{x + w * .94:.0f} {y + h * .12:.0f}"/></g>')


def hexagone(cx, cy, r, couleur=VERT, l=1, o=.6, fond="none"):
    pts = " ".join(f"{cx + r * math.cos(math.pi / 3 * k + math.pi / 6):.0f},{cy + r * math.sin(math.pi / 3 * k + math.pi / 6):.0f}" for k in range(6))
    return f'<polygon points="{pts}" fill="{fond}" fill-opacity=".3" stroke="{couleur}" stroke-width="{l}" opacity="{o:.2f}"/>'


def arc(cx, cy, r, debut, fin, couleur=AMBRE, l=4, o=1.0):
    a1, a2 = math.radians(debut), math.radians(fin)
    grand = 1 if fin - debut > 180 else 0
    return (f'<path d="M{cx + r * math.cos(a1):.0f} {cy + r * math.sin(a1):.0f} A{r} {r} 0 {grand} 1 {cx + r * math.cos(a2):.0f} {cy + r * math.sin(a2):.0f}" '
            f'fill="none" stroke="{couleur}" stroke-width="{l}" stroke-linecap="round" opacity="{o:.2f}"/>')


def etoile(x, y, r, couleur=AMBRE, o=.9):
    p = r * .22
    return f'<path d="M{x} {y - r}Q{x + p} {y - p} {x + r} {y}Q{x + p} {y + p} {x} {y + r}Q{x - p} {y + p} {x - r} {y}Q{x - p} {y - p} {x} {y - r}Z" fill="{couleur}" opacity="{o}"/>'


# ---------- Un motif par section ----------

def hero():
    return svg(orbes(9, 80, 190), reseau(vague(40, .2, .16), 230, 1.6), reseau(vague(95), 165) + particules(70, rmax=2), (.62, .45, .72))


def probleme():
    cartes = lambda n, c: "".join(carte(random.uniform(0, W - 200), random.uniform(0, H - 220), random.randint(120, 190), random.randint(150, 220), random.uniform(-18, 18), c) for _ in range(n))
    loupes = "".join(
        f'<g fill="none" stroke="{AMBRE}" stroke-width="3" stroke-linecap="round"><circle cx="{x}" cy="{y}" r="{r}"/><path d="M{x + r * .7:.0f} {y + r * .7:.0f}l{r * .55:.0f} {r * .55:.0f}"/></g>'
        for x, y, r in ((W * .22, H * .3, 52), (W * .7, H * .62, 70), (W * .45, H * .8, 40))
    )
    chemins = "".join(
        f'<polyline points="{" ".join(f"{random.uniform(0, W):.0f},{random.uniform(0, H):.0f}" for _ in range(4))}" fill="none" stroke="{MENTHE}" stroke-width="1.4" stroke-dasharray="2 12" stroke-linecap="round" opacity=".8"/>'
        for _ in range(6)
    )
    return svg(cartes(6, MENTHE), cartes(7, VERT), cartes(5, VERT) + loupes + chemins + particules(40), (.5, .5, .72))


def echeances():
    cx, cy = W * .72, H * .5
    anneaux = "".join(f'<circle cx="{cx}" cy="{cy}" r="{r}" fill="none" stroke="{VERT}" stroke-width="1.2" opacity="{1 - r / 620:.2f}"/>' for r in range(90, 600, 75))
    graduations = "".join(
        trait(cx + 228 * math.cos(a), cy + 228 * math.sin(a), cx + (210 if k % 5 else 196) * math.cos(a), cy + (210 if k % 5 else 196) * math.sin(a), MENTHE, 2 if k % 5 == 0 else 1.2)
        for k in range(60) for a in [math.tau * k / 60]
    )
    arcs = arc(cx, cy, 300, -90, 130, AMBRE, 5) + arc(cx, cy, 165, -90, 40, MENTHE, 4) + arc(cx, cy, 375, 160, 250, AMBRE, 3, .7)
    alertes = "".join(rond(x, y, 5, AMBRE) + f'<circle cx="{x:.0f}" cy="{y:.0f}" r="14" fill="none" stroke="{AMBRE}" stroke-width="1.4" opacity=".6"/>'
                      for x, y in ((W * .2, H * .25), (W * .32, H * .7), (W * .5, H * .18)))
    return svg(rond(cx, cy, 240, VERT, .45) + orbes(4, 60, 120), anneaux, graduations + arcs + alertes + particules(50), (.6, .5, .7))


def notifications():
    env = lambda n, wmin, wmax, c: "".join(enveloppe(random.uniform(0, W - wmax), random.uniform(0, H - wmax), random.uniform(wmin, wmax), random.uniform(-16, 16), c) for _ in range(n))
    return svg(env(6, 150, 260, MENTHE) + orbes(5, 60, 120), env(8, 80, 140, VERT), env(9, 50, 95, VERT) + particules(140, ambre=.18), (.58, .5, .72))


def recherche():
    pas = 30
    points = []
    for j in range(2, H // pas - 1):
        actif = random.random() < .18
        for i in range(2, W // pas - 1):
            o = random.uniform(.55, 1) if actif and random.random() < .7 else random.uniform(.12, .35)
            points.append(rond(i * pas, j * pas, 2.2 if o > .5 else 1.6, AMBRE if o > .9 else MENTHE, o))
    barres = "".join(f'<rect x="{80 + k * 46}" y="{H - 60 - (h := random.uniform(40, 260)):.0f}" width="22" height="{h:.0f}" rx="6" fill="{VERT}" opacity=".5"/>' for k in range(30))
    return svg(f'<rect x="0" y="{H * .4:.0f}" width="{W}" height="120" fill="{AMBRE}" opacity=".2"/>' + orbes(4), barres, "".join(points), (.55, .5, .75))


def recommandations():
    cx, cy = W * .6, H * .5
    couches = [[(cx, cy)]]
    for n, r in ((8, 150), (14, 290), (22, 440)):
        couches.append([(cx + (r + random.gauss(0, 22)) * math.cos(a), cy + (r + random.gauss(0, 22)) * .72 * math.sin(a)) for a in (math.tau * k / n + random.uniform(-.15, .15) for k in range(n))])
    liens = []
    for avant, apres in zip(couches, couches[1:]):
        for x, y in apres:
            for px, py in sorted(avant, key=lambda p: math.dist(p, (x, y)))[:2]:
                liens.append(trait(px, py, x, y, VERT, 1.4, .75))
    tous = [p for c in couches for p in c]
    noeuds = "".join(rond(x, y, 9 if (x, y) == (cx, cy) else random.uniform(3, 5.5), AMBRE if (x, y) == (cx, cy) or random.random() < .12 else MENTHE) for x, y in tous)
    halo = f'<circle cx="{cx}" cy="{cy}" r="34" fill="none" stroke="{AMBRE}" stroke-width="2" opacity=".7"/>'
    return svg(orbes(7, 70, 160), reseau([(random.uniform(0, W), random.uniform(0, H)) for _ in range(40)], 210), "".join(liens) + noeuds + halo + particules(50), (.6, .5, .72))


def decouverte():
    bulles = lambda n, rmin, rmax: "".join(rond(random.uniform(0, W), random.uniform(0, H), random.uniform(rmin, rmax), random.choice((VERT, MENTHE, MENTHE, AMBRE)), random.uniform(.35, .75)) for _ in range(n))
    cartes = "".join(carte(random.uniform(100, W - 300), random.uniform(80, H - 260), 150, 96, random.uniform(-12, 12), MENTHE, 3) for _ in range(5))
    etoiles = "".join(etoile(random.uniform(0, W), random.uniform(0, H), random.uniform(7, 16)) for _ in range(12))
    return svg(bulles(16, 60, 150), bulles(14, 18, 50), cartes + etoiles + particules(80, ambre=.25), (.5, .5, .75))


def securite():
    r = 46
    hexes = []
    for j in range(-1, int(H / (r * 1.5)) + 2):
        for i in range(-1, int(W / (r * math.sqrt(3))) + 2):
            x = i * r * math.sqrt(3) + (r * math.sqrt(3) / 2 if j % 2 else 0)
            y = j * r * 1.5
            vif = random.random() < .07
            hexes.append(hexagone(x, y, r - 3, AMBRE if vif else VERT, 1.6 if vif else 1, .95 if vif else random.uniform(.25, .6), MENTHE if vif else "none"))
    cx, cy = W * .5, H * .5
    concentriques = "".join(hexagone(cx, cy, rr, MENTHE, 2, .8 - rr / 700) for rr in (120, 200, 290, 390))
    return svg("".join(hexagone(random.uniform(0, W), random.uniform(0, H), random.uniform(60, 140), VERT, 1, .7, VERT) for _ in range(8)), "".join(hexes), concentriques + particules(40), (.5, .5, .72))


def bulle(x, y, w, h, couleur, o):
    """Bulle de dialogue : contour, queue et deux lignes de texte."""
    return (f'<g fill="none" stroke="{couleur}" stroke-width="2" opacity="{o:.2f}"><rect x="{x:.0f}" y="{y:.0f}" width="{w:.0f}" height="{h:.0f}" rx="{h / 2.6:.0f}"/>'
            f'<path d="M{x + w * .25:.0f} {y + h:.0f} l-10 24 l28 -24"/></g>'
            + trait(x + 22, y + h * .38, x + w * .7, y + h * .38, couleur, 3, o * .8) + trait(x + 22, y + h * .64, x + w * .45, y + h * .64, couleur, 3, o * .6))


def langues():
    cx, cy, r = W * .5, H * .5, 270
    globe = f'<circle cx="{cx:.0f}" cy="{cy:.0f}" r="{r}" fill="none" stroke="{MENTHE}" stroke-width="2.2" opacity=".85"/>'
    globe += "".join(f'<ellipse cx="{cx:.0f}" cy="{cy:.0f}" rx="{r * math.cos(a):.0f}" ry="{r}" fill="none" stroke="{VERT}" stroke-width="1.4" opacity=".75"/>' for a in (math.pi / 2 * k / 4 for k in (1, 2, 3)))
    globe += "".join(trait(cx - r * math.cos(b), cy + r * math.sin(b), cx + r * math.cos(b), cy + r * math.sin(b), VERT, 1.4, .75) for b in (math.pi / 2 * k / 4 * sg for k in (0, 1, 2, 3) for sg in ((1,) if k == 0 else (1, -1))))
    bulles = []
    for k in range(9):
        a = math.tau * k / 9 + random.uniform(-.2, .2)
        w, h = random.uniform(130, 210), random.uniform(56, 74)
        d = r + random.uniform(120, 230)
        bulles.append(bulle(cx + d * 1.25 * math.cos(a) - w / 2, cy + d * .72 * math.sin(a) - h / 2, w, h, AMBRE if k % 4 == 0 else MENTHE, random.uniform(.55, .9)))
    return svg(orbes(6, 80, 170), particules(70, rmax=3.2) + "".join(bulles[::2]), globe + "".join(bulles[1::2]) + particules(40), (.5, .5, .75))


def centralisation():
    fx, fy = W * .74, H * .5
    sources = [(random.uniform(40, 420), random.uniform(60, H - 60)) for _ in range(26)]
    courbes, perles = [], []
    for x, y in sources:
        c1 = (x + (fx - x) * .55, y)
        c2 = (fx - (fx - x) * .35, fy)
        courbes.append(f'<path d="M{x:.0f} {y:.0f} C{c1[0]:.0f} {c1[1]:.0f} {c2[0]:.0f} {c2[1]:.0f} {fx:.0f} {fy:.0f}" fill="none" stroke="{VERT}" stroke-width="1.3" opacity=".8"/>')
        for t in (random.uniform(.2, .8),):
            bx = (1 - t) ** 3 * x + 3 * (1 - t) ** 2 * t * c1[0] + 3 * (1 - t) * t ** 2 * c2[0] + t ** 3 * fx
            by = (1 - t) ** 3 * y + 3 * (1 - t) ** 2 * t * c1[1] + 3 * (1 - t) * t ** 2 * c2[1] + t ** 3 * fy
            perles.append(rond(bx, by, 3.2, AMBRE))
    noeuds = "".join(rond(x, y, 5, MENTHE) for x, y in sources)
    foyer = rond(fx, fy, 14, AMBRE) + "".join(f'<circle cx="{fx:.0f}" cy="{fy:.0f}" r="{rr}" fill="none" stroke="{AMBRE}" stroke-width="1.5" opacity="{o}"/>' for rr, o in ((34, .7), (60, .4)))
    return svg(rond(fx, fy, 170, MENTHE, .5) + orbes(4), "".join(courbes[::3]), "".join(courbes) + "".join(perles) + noeuds + foyer + particules(40), (.55, .5, .75))


def tarifs():
    faisceaux = "".join(
        f'<rect x="{x:.0f}" y="-200" width="{random.uniform(60, 140):.0f}" height="{H + 400}" fill="{random.choice((MENTHE, AMBRE))}" opacity=".28" transform="rotate(28 {x:.0f} {H / 2:.0f})"/>'
        for x in (W * .18, W * .42, W * .66, W * .86)
    )
    anneaux = "".join(f'<circle cx="{W * .5:.0f}" cy="{H * .55:.0f}" r="{r}" fill="none" stroke="{VERT}" stroke-width="1.2" opacity="{.7 - r / 1000:.2f}"/>' for r in (180, 300, 430, 570))
    return svg(faisceaux, anneaux, particules(60, rmax=2.2), (.5, .5, .75))


def faq():
    pas = 44
    points = "".join(rond(i * pas, j * pas, 1.6, MENTHE, random.uniform(.15, .55)) for j in range(1, H // pas) for i in range(1, W // pas) if random.random() < .55)
    return svg(orbes(4, 90, 160), f'<circle cx="{W * .8:.0f}" cy="{H * .3:.0f}" r="160" fill="none" stroke="{VERT}" stroke-width="2"/>', points, (.55, .45, .8))


def cta():
    cx, cy = W * .62, H * .5
    rayons = "".join(
        trait(cx + 40 * math.cos(a), cy + 40 * math.sin(a), cx + (l := random.uniform(260, 820)) * math.cos(a), cy + l * math.sin(a), random.choice((VERT, MENTHE, AMBRE)), random.uniform(1, 2.2), random.uniform(.35, .9))
        for a in (math.tau * k / 90 + random.uniform(-.02, .02) for k in range(90))
    )
    proches = particules(160, (cx - 500, cy - 380, cx + 500, cy + 380), 3, .3)
    return svg(rond(cx, cy, 200, AMBRE, .5) + orbes(6, 80, 170, (MENTHE, AMBRE)), rayons, proches + rond(cx, cy, 10, AMBRE), (.6, .5, .7))


FONDS = {
    "hero": hero, "problem": probleme, "deadlines": echeances, "notifications": notifications,
    "search": recherche, "recommendations": recommandations, "discovery": decouverte, "security": securite,
    "centralization": centralisation, "languages": langues, "pricing": tarifs, "faq": faq, "cta": cta,
}

if __name__ == "__main__":
    SORTIE.mkdir(parents=True, exist_ok=True)
    with tempfile.TemporaryDirectory() as dossier:
        for nom, motif in FONDS.items():
            random.seed(nom)
            source = Path(dossier) / f"{nom}.svg"
            source.write_text(motif())
            cible = SORTIE / f"{nom}-bg.webp"
            subprocess.run(["magick", str(source), "-resize", "1280x800",
                            # Un peu flou et assombri : le fond reste derriere le contenu.
                            "-blur", "0x3", "-evaluate", "multiply", "0.75", "-quality", "68",
                            "-alpha", "off", "-define", "webp:use-sharp-yuv=true", "-define", "webp:method=6", str(cible)], check=True)
            print(f"{cible.name}: {cible.stat().st_size // 1024} Ko")
