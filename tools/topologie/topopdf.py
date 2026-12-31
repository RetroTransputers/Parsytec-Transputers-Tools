"""topopdf : schemas de topologie de reseaux de transputers, style INMOS
(boites carrees, numero de lien physique au bout de chaque fil), en PDF.

Bibliotheque standard Python seulement ; polices DejaVu Sans incorporees
(code des polices repris de mdpdf.py, du depot doom-transputer, licence MIT).
Unites du dessin : millimetres, y vers le haut.

Couleurs des fils : bleu = liens 0 et 2 (NCU pair), rouge = liens 1 et 3
(NCU impair), violet = liaison pair - impair (pont entre NCU), gris
pointille = lien libre. Schema.verifie() compare les fils aux LINK du .dsc.
Licence MIT. Credit : Damien Carlier.
"""
import struct
import sys
import zlib

FONTDIR = '/usr/share/fonts/truetype/dejavu/'
FONTS = {'R': 'DejaVuSans.ttf', 'B': 'DejaVuSans-Bold.ttf'}
SUBST = {'→': '->', '←': '<-', '↔': '<->', '≥': '>=',
         '≤': '<=', '≠': '!=', '≈': '~', '\u202f': ' ',
         '\u2009': ' ', '\u00a0': ' ', '‑': '-'}

MM = 72 / 25.4
BLEU = (0.05, 0.25, 0.80)
ROUGE = (0.80, 0.08, 0.08)
VIOLET = (0.62, 0.18, 0.80)
GRIS = (0.45, 0.45, 0.45)
NOIR = (0, 0, 0)


# ---------------------------------------------------------------- polices
class TTF:
    def __init__(self, path):
        self.data = open(path, 'rb').read()
        d = self.data
        n = struct.unpack_from('>H', d, 4)[0]
        self.tab = {}
        for i in range(n):
            tag, _, off, ln = struct.unpack_from('>4sIII', d, 12 + 16 * i)
            self.tab[tag.decode()] = (off, ln)
        o = self.tab['head'][0]
        self.upem = struct.unpack_from('>H', d, o + 18)[0]
        self.bbox = struct.unpack_from('>hhhh', d, o + 36)
        o = self.tab['hhea'][0]
        self.asc, self.desc = struct.unpack_from('>hh', d, o + 4)
        nhm = struct.unpack_from('>H', d, o + 34)[0]
        o = self.tab['hmtx'][0]
        self.adv = [struct.unpack_from('>H', d, o + 4 * i)[0] for i in range(nhm)]
        self.cmap = self._cmap4()
        self.w = {}
        for code in range(32, 256):
            try:
                u = bytes([code]).decode('cp1252')
            except UnicodeDecodeError:
                u = None
            g = self.cmap.get(ord(u), 0) if u else 0
            a = self.adv[min(g, len(self.adv) - 1)]
            self.w[code] = a * 1000.0 / self.upem

    def _cmap4(self):
        d = self.data
        o = self.tab['cmap'][0]
        n = struct.unpack_from('>H', d, o + 2)[0]
        sub = None
        for i in range(n):
            pid, eid, off = struct.unpack_from('>HHI', d, o + 4 + 8 * i)
            if pid == 3 and eid == 1:
                sub = o + off
        m = {}
        segx2 = struct.unpack_from('>H', d, sub + 6)[0]
        seg = segx2 // 2
        ends = sub + 14
        starts = ends + segx2 + 2
        deltas = starts + segx2
        ranges = deltas + segx2
        for i in range(seg):
            end = struct.unpack_from('>H', d, ends + 2 * i)[0]
            st = struct.unpack_from('>H', d, starts + 2 * i)[0]
            dl = struct.unpack_from('>h', d, deltas + 2 * i)[0]
            ro = struct.unpack_from('>H', d, ranges + 2 * i)[0]
            for c in range(st, min(end, 0xfffe) + 1):
                if ro == 0:
                    g = (c + dl) & 0xffff
                else:
                    a = ranges + 2 * i + ro + 2 * (c - st)
                    g = struct.unpack_from('>H', d, a)[0]
                    if g:
                        g = (g + dl) & 0xffff
                m[c] = g
        return m

    def width(self, s, size):
        return sum(self.w.get(b, 500) for b in enc(s)) * size / 1000.0


def enc(s):
    for k, v in SUBST.items():
        s = s.replace(k, v)
    return s.encode('cp1252', 'replace')


# ---------------------------------------------------------------- page
class Page:
    def __init__(self, largeur, hauteur, ox, oy):
        """Page de largeur x hauteur mm ; (ox, oy) : origine du dessin (mm)."""
        self.f = {k: TTF(FONTDIR + v) for k, v in FONTS.items()}
        self.ops = []
        self.pw, self.ph = largeur * MM, hauteur * MM
        self.ox, self.oy = ox, oy

    def pt(self, x, y):
        return (x + self.ox) * MM, (y + self.oy) * MM

    def poly(self, pts, coul=NOIR, wd=0.8, pointille=False):
        d = b"[1.5 1.5] 0 d " if pointille else b""
        s = b"%.3f %.3f %.3f RG %.2f w " % (*coul, wd) + d
        for i, (x, y) in enumerate(pts):
            px, py = self.pt(x, y)
            s += b"%.2f %.2f %s " % (px, py, b"m" if i == 0 else b"l")
        self.ops.append(s + b"S [] 0 d 0 0 0 RG")

    def boite(self, x, y, w, h, gris=1.0):
        px, py = self.pt(x - w / 2, y - h / 2)
        self.ops.append(b"%.3f g %.2f %.2f %.2f %.2f re B 0 g 0.9 w"
                        % (gris, px, py, w * MM, h * MM))

    def texte(self, x, y, runs, taille, centre=True):
        """runs : liste de (texte, police 'R'/'B', couleur)."""
        if isinstance(runs, str):
            runs = [(runs, "R", NOIR)]
        lg = sum(self.f[f].width(t, taille) for t, f, _ in runs)
        px, py = self.pt(x, y)
        if centre:
            px -= lg / 2
        for t, f, c in runs:
            b = enc(t).replace(b"\\", b"\\\\").replace(
                b"(", b"\\(").replace(b")", b"\\)")
            self.ops.append(b"%.3f %.3f %.3f rg BT /F%s %.2f Tf %.2f %.2f Td ("
                            % (*c, f.encode(), taille, px, py) + b + b") Tj ET 0 g")
            px += self.f[f].width(t, taille)

    def enregistre(self, chemin, titre):
        objs = []

        def add(b):
            objs.append(b)
            return len(objs)

        fids = {}
        for k, t in self.f.items():
            ff = zlib.compress(t.data, 9)
            fo = add(b"<< /Length %d /Length1 %d /Filter /FlateDecode >>\nstream\n"
                     % (len(ff), len(t.data)) + ff + b"\nendstream")
            sc = 1000.0 / t.upem
            nom = FONTS[k][:-4].replace("-", "")
            fd = add(("<< /Type /FontDescriptor /FontName /%s /Flags 32 "
                      "/FontBBox [%d %d %d %d] /ItalicAngle 0 /Ascent %d "
                      "/Descent %d /CapHeight %d /StemV 80 /FontFile2 %d 0 R >>"
                      % (nom, t.bbox[0] * sc, t.bbox[1] * sc, t.bbox[2] * sc,
                         t.bbox[3] * sc, t.asc * sc, t.desc * sc, t.asc * sc,
                         fo)).encode())
            ws = " ".join("%d" % round(t.w[c]) for c in range(32, 256))
            fids[k] = add(("<< /Type /Font /Subtype /TrueType /BaseFont /%s "
                           "/FirstChar 32 /LastChar 255 /Widths [%s] "
                           "/Encoding /WinAnsiEncoding /FontDescriptor %d 0 R >>"
                           % (nom, ws, fd)).encode())
        res = ("<< /Font << %s >> >>" % " ".join(
            "/F%s %d 0 R" % (k, v) for k, v in fids.items())).encode()
        c = zlib.compress(b"\n".join(self.ops), 9)
        co = add(b"<< /Length %d /Filter /FlateDecode >>\nstream\n" % len(c)
                 + c + b"\nendstream")
        pages_id = len(objs) + 2
        pg = add(b"<< /Type /Page /Parent %d 0 R /MediaBox [0 0 %.2f %.2f] "
                 b"/Resources %s /Contents %d 0 R >>"
                 % (pages_id, self.pw, self.ph, res, co))
        assert add(b"<< /Type /Pages /Kids [%d 0 R] /Count 1 >>" % pg) == pages_id
        t16 = "﻿" + titre
        info = add(b"<< /Title <" + t16.encode("utf-16-be").hex().encode()
                   + b"> /Producer (topopdf) >>")
        cat = add(b"<< /Type /Catalog /Pages %d 0 R >>" % pages_id)
        out = bytearray(b"%PDF-1.4\n%\xe2\xe3\xcf\xd3\n")
        offs = []
        for i, o in enumerate(objs):
            offs.append(len(out))
            out += b"%d 0 obj\n" % (i + 1) + o + b"\nendobj\n"
        x = len(out)
        out += b"xref\n0 %d\n0000000000 65535 f \n" % (len(objs) + 1)
        for o in offs:
            out += b"%010d 00000 n \n" % o
        out += (b"trailer\n<< /Size %d /Root %d 0 R /Info %d 0 R >>\n"
                b"startxref\n%d\n%%%%EOF\n" % (len(objs) + 1, cat, info, x))
        open(chemin, "wb").write(out)


# ---------------------------------------------------------------- schema
class Schema(Page):
    """Page avec des noeuds a liens numerotes et des fils entre eux."""

    def __init__(self, largeur, hauteur, ox, oy):
        Page.__init__(self, largeur, hauteur, ox, oy)
        self.pts = {}      # (noeud, lien) -> (x, y, cote G/D/H/B)
        self.fils = []     # (a, la, b, lb)

    def noeud(self, x, y, lignes, w=10.0, h=10.0, gris=1.0):
        """Boite centree en (x, y) ; 1re ligne en gras, les autres en petit."""
        self.boite(x, y, w, h, gris)
        n = len(lignes)
        for i, l in enumerate(lignes):
            taille = 9 if i == 0 else 6
            yy = y + (n - 1) * 1.7 - i * 3.6 - (1.1 if i == 0 else 0.8)
            self.texte(x, yy, [(l, "B" if i == 0 else "R", NOIR)], taille)

    def attache(self, n, l, x, y, cote):
        assert (n, l) not in self.pts, (n, l)
        self.pts[(n, l)] = (x, y, cote)

    def etiquette(self, n, l, coul):
        x, y, c = self.pts[(n, l)]
        dx, dy = {"G": (-1.9, 0.9), "D": (1.9, 0.9), "H": (1.6, 1.0),
                  "B": (1.6, -3.0)}[c]
        self.texte(x + dx, y + dy, [(str(l), "B", coul)], 7)

    def fil(self, a, la, b, lb, chemin=(), pont=False):
        """Fil du lien la de a au lien lb de b, par les points de chemin.
        Une liaison pair - impair n'est admise qu'avec pont=True."""
        if la % 2 != lb % 2:
            assert pont, ("liaison pair - impair", a, la, b, lb)
            coul = VIOLET
        else:
            coul = BLEU if la % 2 == 0 else ROUGE
        self.poly([self.pts[(a, la)][:2], *chemin, self.pts[(b, lb)][:2]], coul)
        self.etiquette(a, la, coul)
        self.etiquette(b, lb, coul)
        self.fils.append((a, la, b, lb))

    def libre(self, n, l, long=4.0, note=None):
        x, y, c = self.pts[(n, l)]
        vx, vy = {"G": (-1, 0), "D": (1, 0), "H": (0, 1), "B": (0, -1)}[c]
        self.poly([(x, y), (x + vx * long, y + vy * long)], GRIS, pointille=True)
        self.etiquette(n, l, GRIS)
        if note:
            self.texte(x + vx * (long + 1.5), y + vy * (long + 1.5) - 2.2,
                       [(note, "R", GRIS)], 6, centre=(c in "HB"))

    def legende(self, x, y, lignes, taille=8, pas=5.0):
        for i, l in enumerate(lignes):
            self.texte(x, y - i * pas, l, taille, centre=False)

    def verifie(self, chemin_dsc):
        """Quitte en erreur si les fils ne sont pas exactement les LINK."""
        dsc = set()
        for ligne in open(chemin_dsc, encoding="latin-1"):
            m = ligne.split()
            if m and m[0] == "LINK":
                a, la, b, lb = ligne[4:].replace(",", " ").split()
                dsc.add(frozenset([(int(a), int(la)), (int(b), int(lb))]))
        dessin = {frozenset([(a, la), (b, lb)]) for a, la, b, lb in self.fils}
        assert len(dessin) == len(self.fils), "fil en double"
        if dessin != dsc:
            sys.exit("ecart avec le .dsc : en trop %s, manquants %s"
                     % (sorted(map(sorted, dessin - dsc)),
                        sorted(map(sorted, dsc - dessin))))
        sys.stderr.write("%s : %d fils, identiques aux LINK du .dsc\n"
                         % (chemin_dsc, len(self.fils)))


def legende_couleurs(nom_dsc, pont=False):
    """Les deux lignes de legende communes a tous les schemas."""
    l2 = [("bleu", "B", BLEU), (" : liens 0 et 2 (NCU pair)     ", "R", NOIR),
          ("rouge", "B", ROUGE), (" : liens 1 et 3 (NCU impair)     ", "R", NOIR)]
    if pont:
        l2 += [("violet", "B", VIOLET), (" : pair - impair, par un pont     ", "R", NOIR)]
    l2 += [("Pointillés : lien libre.", "R", NOIR)]
    return [[("Petits chiffres au bout des fils : numéro du lien physique "
              "(0 à 3) de la boîte d'à côté, comme dans %s." % nom_dsc,
              "R", NOIR)], l2]


def args(usage, n):
    if len(sys.argv) != n + 1:
        sys.exit("usage : " + usage)
    return sys.argv[1:]
