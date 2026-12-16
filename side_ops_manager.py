#!/usr/bin/env python3
# -*- coding: utf-8 -*-
"""
Side Ops Manager (prototipo) - MGSV / Infinite Heaven

Escolhe quais side ops addon o Infinite Heaven registra, para ficar dentro do
limite do save (TppDefine.QUEST_MAX). Grava a lista de desativadas em
    MGS_TPP\\mod\\quests\\ih_disabled_quests.lua
que e lida pelo InfQuest.lua modificado (junto deste programa).

Nomes e descricoes sao lidos dos arquivos .mgsv (zip) que voce tiver (por
exemplo, a pasta de mods do Snakebite), calculando os mesmos hashes de texto
que o jogo usa.

Requisitos: Python 3.8+, PyQt5 e Pillow (ver requirements.txt).
Uso:        python side_ops_manager.py
"""
import hashlib
import os
import re
import struct
import sys
import unicodedata
import zipfile
from PIL import Image

# Para funcionar como executável compilado
def get_base_path():
    """Retorna o diretório base (funciona tanto em script quanto em .exe)"""
    if getattr(sys, 'frozen', False):
        # Rodando como executável compilado
        return os.path.dirname(sys.executable)
    else:
        # Rodando como script Python
        return os.path.dirname(os.path.abspath(__file__))

def load_image(relative_path):
    """Carrega imagem do diretório de recursos (funciona em script e .exe)"""
    bases = []
    if getattr(sys, "_MEIPASS", None):
        bases.append(sys._MEIPASS)
    bases.extend((os.path.dirname(os.path.abspath(__file__)), get_base_path()))
    for base_path in dict.fromkeys(bases):
        try:
            return Image.open(os.path.join(base_path, relative_path))
        except (OSError, ValueError):
            continue
    return None

def apply_opacity(image, opacity=0.1):
    """Aplica opacidade a uma imagem (0.0 = transparente, 1.0 = opaco)"""
    if image.mode != 'RGBA':
        image = image.convert('RGBA')
    
    # Cria uma cópia com canal alpha ajustado
    img_array = image.copy()
    alpha = img_array.split()[3]
    alpha = alpha.point(lambda p: int(p * opacity))
    img_array.putalpha(alpha)
    return img_array

APP_TITLE = "Side Ops Manager"
DISABLED_LIST_STEM = "ih_disabled_quests"
# Side ops que o proprio IH/scripts consultam em conjunto (ex.: RlcRevengeQuest pergunta
# TppQuest.IsCleard para cada uma). Se so parte do grupo for registrada, o jogo recebe nil e a
# lista do iDroid imprime "SortByFlags ... Activable==nil" na tela. Por isso sao tudo-ou-nada.
GROUP_PREFIXES = ("rlc_revenge_",)


def group_key(stem):
    for pre in GROUP_PREFIXES:
        if stem.startswith(pre):
            return pre
    return None
LANGS = ["eng", "fre", "ger", "ita", "jpn", "por", "rus", "spa"]

# sigla -> (nome curto para a coluna, detalhe)
LOCATIONS = {
    "MAFR": ("África Central", "Região da África Central (fronteira Angola-Zaire)."),
    "AFGH": ("Afeganistão", "Região norte de Cabul, no Afeganistão."),
    "MTBS": ("Mother Base", "Plataformas da base dos Diamond Dogs nas Seychelles."),
    "SSAV": ("Savannah (MG Survive)",
             "Mapa Forsaken Ruins portado do Metal Gear Survive (baseado no terreno de Ditadi "
             "Abandoned Village em Middle Africa, originalmente planejado para a Missão 51)."),
    "GNTN": ("Guantánamo", "Camp Omega (base naval do Ground Zeroes), portado via mod para o The Phantom Pain."),
    "CYPR": ("Chipre", "Hospital de Dhekelia (Prólogo e Missão 46)."),
    "OMBS": ("Old Mother Base", "Plataforma da MSF em 1975 (cenário do prólogo/flashback do Ground Zeroes)."),
    "MBQF": ("Quarentena da Mother Base", "Plataforma de quarentena (Missão 43)."),
    "HLSP": ("Helispace", "Interior do helicóptero ACC (Aerial Command Center)."),
    "FLYK": ("Reino das Moscas",
             "Ilha cortada da Missão 51 (sobraram apenas referências residuais nos arquivos)."),
    "SSD": ("Metal Gear Survive (SSD)", "Prefixo usado para mapas portados do Survive (como o SSAV)."),
}


def loc_short(code):
    return LOCATIONS[code][0] if code in LOCATIONS else code


def loc_long(code):
    return LOCATIONS[code][1] if code in LOCATIONS else ""


THEMES = {
    "dark": dict(bg="#1e1f22", fg="#dcdcdc", field="#2b2d30", sel="#2f5d8a", selfg="#ffffff",
                 btn="#3a3d41", btnact="#4b4f55", head="#33363a", border="#4a4d52", dim="#7d8085",
                 over="#5c2323", noname="#e0a84a", good="#5fd38d", bad="#ff7b72", warn="#e0a84a",
                 tipbg="#3a3d41"),
    "light": dict(bg="#ececec", fg="#111111", field="#ffffff", sel="#3b78b8", selfg="#ffffff",
                  btn="#e1e1e1", btnact="#d0d0d0", head="#dcdcdc", border="#b5b5b5", dim="#8a8a8a",
                  over="#fbd5d5", noname="#8a5a00", good="#1a7f37", bad="#b42318", warn="#9a6700",
                  tipbg="#ffffe0"),
}


# ---------------------------------------------------------------------------
# Hash de texto do jogo (CityHash64 v1.0.x com seeds do Fox Engine)
# Validado contra hashes reais de name_/info_ de uma side op.
# ---------------------------------------------------------------------------
_M = (1 << 64) - 1
_K0 = 0xC3A5C85C97CB3127
_K1 = 0xB492B66FBE98F273
_K2 = 0x9AE16A3B2F90404F
_K3 = 0xC949D7C7509E6557


def _f64(s, i):
    return struct.unpack_from("<Q", s, i)[0]


def _f32(s, i):
    return struct.unpack_from("<I", s, i)[0]


def _rot(v, n):
    return v if n == 0 else ((v >> n) | (v << (64 - n))) & _M


def _smix(v):
    return v ^ (v >> 47)


def _h16(u, v, mul=0x9DDFEA08EB382D69):
    a = ((u ^ v) * mul) & _M
    a ^= a >> 47
    b = ((v ^ a) * mul) & _M
    b ^= b >> 47
    return (b * mul) & _M


def _city64(s):
    n = len(s)
    if n > 8 and n <= 16:
        a = _f64(s, 0)
        b = _f64(s, n - 8)
        return _h16(a, _rot((b + n) & _M, n)) ^ b
    if 4 <= n <= 8:
        a = _f32(s, 0)
        return _h16((n + (a << 3)) & _M, _f32(s, n - 4))
    if 0 < n < 4:
        a, b, c = s[0], s[n >> 1], s[n - 1]
        y = a + (b << 8)
        z = n + (c << 2)
        return (_smix((y * _K2 ^ z * _K3) & _M) * _K2) & _M
    if n == 0:
        return _K2
    if n <= 32:
        a = (_f64(s, 0) * _K1) & _M
        b = _f64(s, 8)
        c = (_f64(s, n - 8) * _K2) & _M
        d = (_f64(s, n - 16) * _K0) & _M
        return _h16((_rot((a - b) & _M, 43) + _rot(c, 30) + d) & _M,
                    (a + _rot(b ^ _K3, 20) - c + n) & _M)
    raise ValueError("texto longo demais para este prototipo")


def lang_hash(text):
    """Hash de 32 bits de um langId (ex.: 'name_q30607')."""
    b = text.encode("utf-8") + b"\0"
    h = _h16((_city64(b) - _K2) & _M, (b[0] << 16) + len(text))
    return h & 0xFFFFFFFF


# ---------------------------------------------------------------------------
# Leitura de .lng2 dentro dos .fpk
# ---------------------------------------------------------------------------
def _read_cstr(data, p):
    skip = 0
    while skip < 2 and p < len(data) and data[p] < 9:  # prefixo de controle (05 00)
        p += 1
        skip += 1
    e = data.find(b"\0", p)
    if e < 0:
        e = len(data)
    return data[p:e].decode("utf-8", "replace")


def parse_lang_blocks(data):
    """Gera dicts {hash: texto} para cada bloco LANG encontrado nos bytes."""
    pos = 0
    while True:
        i = data.find(b"LANG", pos)
        if i < 0:
            return
        pos = i + 4
        try:
            tag = data[i + 8:i + 10]
            if tag not in (b"BE", b"LE"):
                continue
            end = "<" if tag == b"LE" else ">"
            count, strbase, tbl = struct.unpack_from(end + "III", data, i + 12)
            if not (0 < count < 200000) or i + tbl + 8 * count > len(data):
                continue
            entries = {}
            for k in range(count):
                h, off = struct.unpack_from(end + "II", data, i + tbl + 8 * k)
                entries[h] = _read_cstr(data, i + strbase + off)
            yield entries
        except struct.error:
            continue


# ---------------------------------------------------------------------------
# Modelo
# ---------------------------------------------------------------------------
class Quest(object):
    def __init__(self, stem):
        self.stem = stem                       # ex.: ih_quest_q30607
        m = re.search(r"q(\d{5})$", stem)
        self.qid = "q" + m.group(1) if m else None
        self.num = int(m.group(1)) if m else None
        self.title = ""
        self.desc = ""
        self.location = ""
        self.category = ""
        self.pack = ""                          # nome do .mgsv de origem
        self.fpk_hint = ""                      # nome do .fpk da missao (fallback)
        self.installed = False

    @property
    def display_name(self):
        if self.title:
            return self.title
        if self.fpk_hint:
            return "(sem nome) " + self.fpk_hint.replace("_", " ")
        return "(sem nome)"

    def search_blob(self):
        return norm(" ".join([self.stem, self.title, self.desc, self.location,
                              loc_short(self.location), loc_long(self.location),
                              self.category, self.pack, self.fpk_hint]))


def norm(s):
    s = unicodedata.normalize("NFKD", s or "")
    return "".join(c for c in s if not unicodedata.combining(c)).lower()


def parse_lua_meta(text, q):
    m = re.search(r"LOCATION_ID\.(\w+)", text)
    if m:
        q.location = m.group(1)
    m = re.search(r"QUEST_CATEGORIES_ENUM\.(\w+)", text)
    if m:
        q.category = m.group(1)
    hints = re.findall(r'/quest/[^"\']*?/([^/"\']+)\.fpk', text)
    if hints:
        q.fpk_hint = hints[-1]


class PackIndex(object):
    """Indice de um .mgsv: quais quests ele tem e os textos por idioma."""

    def __init__(self, path):
        self.path = path
        self.name = os.path.basename(path)
        self.quests = {}        # stem -> lua text
        self._texts = {}        # lang -> {hash: texto}
        self.zip = None
        try:
            self.zip = zipfile.ZipFile(path)
            for n in self.zip.namelist():
                nn = n.replace("\\", "/")
                m = re.search(r"(?i)gamedir/mod/quests/([^/]+)\.lua$", nn)
                if m:
                    self.quests[m.group(1)] = self.zip.read(n).decode("utf-8", "replace")
        except Exception:
            self.zip = None

    def texts(self, lang):
        if lang in self._texts:
            return self._texts[lang]
        merged = {}
        if self.zip:
            for n in self.zip.namelist():
                low = n.lower().replace("\\", "/")
                if low.endswith(".fpk") and re.search(r"_%s\.fpk$" % lang, low):
                    try:
                        for block in parse_lang_blocks(self.zip.read(n)):
                            merged.update(block)
                    except Exception:
                        pass
        self._texts[lang] = merged
        return merged

    def lookup(self, qid, lang):
        for lg in [lang, "eng"] + LANGS:
            t = self.texts(lg)
            if not t:
                continue
            title = t.get(lang_hash("name_" + qid), "")
            desc = t.get(lang_hash("info_" + qid), "")
            if title or desc:
                return title, desc
        return "", ""


def collect_mgsv_paths(sources):
    out = []
    for s in sources:
        s = s.strip().strip('"')
        if not s:
            continue
        if os.path.isdir(s):
            for root, _dirs, files in os.walk(s):
                for f in files:
                    if f.lower().endswith(".mgsv"):
                        out.append(os.path.join(root, f))
        elif os.path.isfile(s) and s.lower().endswith(".mgsv"):
            out.append(s)
    return sorted(set(out))


def read_disabled_file(quests_dir):
    p = os.path.join(quests_dir, DISABLED_LIST_STEM + ".lua")
    if not os.path.isfile(p):
        return set()
    with open(p, "r", encoding="utf-8", errors="replace") as f:
        txt = f.read()
    txt = re.sub(r"--[^\n]*", "", txt)
    return set(re.findall(r'"([^"]+)"', txt))


def write_disabled_file(quests_dir, disabled):
    p = os.path.join(quests_dir, DISABLED_LIST_STEM + ".lua")
    # O IH carrega todo arquivo da pasta quests que contenha ".lua" no nome (inclusive ".lua.bak"),
    # entao o backup usa outro nome e o .bak antigo e movido.
    bak = os.path.join(quests_dir, DISABLED_LIST_STEM + "_backup.txt")
    old_bak = p + ".bak"
    try:
        if os.path.isfile(old_bak):
            if not os.path.isfile(bak):
                os.replace(old_bak, bak)
            else:
                os.remove(old_bak)
        if os.path.isfile(p) and not os.path.isfile(bak):
            with open(p, "rb") as a, open(bak, "wb") as b:
                b.write(a.read())
    except OSError:
        pass

    def key(s):
        m = re.search(r"q(\d{5})$", s)
        return (int(m.group(1)) if m else 10 ** 9, s)

    lines = [
        "-- " + DISABLED_LIST_STEM + ".lua  (gerado pelo Side Ops Manager)",
        "-- Side ops listadas aqui sao ignoradas pelo InfQuest.lua (patch) e nao ocupam vaga.",
        "local this={}",
        "this.disabled={",
    ]
    for s in sorted(disabled, key=key):
        lines.append('  "%s",' % s)
    lines += ["}", "return this", ""]
    tmp = p + ".tmp"
    with open(tmp, "w", encoding="utf-8", newline="\r\n") as f:
        f.write("\n".join(lines))
    os.replace(tmp, p)
    return p


def nil_quests_from_log(path):
    """Nomes de side ops que algum script consultou (TppQuest.IsCleard) e vieram nil no log."""
    out = set()
    with open(path, "r", encoding="utf-8", errors="replace") as f:
        for line in f:
            m = re.search(r"IsCleard (\S+): nil", line)
            if m:
                out.add(m.group(1))
    return out


def calibrate_from_log(path):
    """Le o ih_log.txt e devolve (primeiro_indice_addon, quest_max_ou_None)."""
    runs, cur, prev = [], [], -1
    last_idx = None
    with open(path, "r", encoding="utf-8", errors="replace") as f:
        for line in f:
            m = re.search(r"RegisterQuests (\S+) (\d+)\s*$", line)
            if m:
                idx = int(m.group(2))
                if idx <= prev and cur:
                    runs.append(cur)
                    cur = []
                cur.append([idx, False])
                prev = idx
                last_idx = cur[-1]
            elif "questIndex>TppDefine.QUEST_MAX" in line and last_idx is not None:
                last_idx[1] = True
    if cur:
        runs.append(cur)
    if not runs:
        return None, None
    run = runs[-1]
    first = min(r[0] for r in run)
    errs = [r[0] for r in run if r[1]]
    return first, (min(errs) if errs else None)



# ---------------------------------------------------------------------------
# Conflitos de ID e renumeracao de pacotes .mgsv
# ---------------------------------------------------------------------------
LANG_PREFIXES = ("name_", "info_")


def md5hex(b):
    return hashlib.md5(b).hexdigest().upper()


def qid_of(stem):
    m = re.search(r"q(\d{5})$", stem)
    return "q" + m.group(1) if m else None


def with_number(stem, num):
    return stem[:-5] + "%05d" % num


def text_ident(text):
    return hashlib.sha1(text.encode("utf-8", "replace")).hexdigest()


def text_norm_ident(text):
    """Identidade do conteudo ignorando o ID (q30607 -> q#####, questId = 30607) e espacos.

    Duas side ops com o mesmo valor aqui sao a MESMA missao, mesmo com ID/nome de arquivo diferentes."""
    t = text.replace("\r\n", "\n").replace("\r", "\n")
    t = re.sub(r"q\d{5}", "q#####", t)
    t = re.sub(r"(questId\s*=\s*)\d+", r"\1#####", t)
    t = "\n".join(ln.rstrip() for ln in t.split("\n")).strip()
    return hashlib.sha1(t.encode("utf-8", "replace")).hexdigest()


class Item(object):
    """Uma side op distinta (mesmo nome de arquivo + mesmo conteudo do .lua)."""

    def __init__(self, stem, ident):
        self.stem = stem
        self.ident = ident
        self.norm = None
        self.qid = qid_of(stem)
        self.num = int(self.qid[1:]) if self.qid else None
        self.installed = False
        self.packs = []
        self.title = ""
        self.title_src = ""               # .mgsv de onde veio o nome de uma instalada

    @property
    def key(self):
        return "%s|%s" % (self.stem, self.ident[:8])

    @property
    def patchable(self):
        return bool(self.packs)

    def origin(self):
        parts = []
        if self.installed:
            parts.append("instalada")
        parts += [pk.name for pk in self.packs]
        if self.installed and not self.packs:
            parts[0] = "instalada (sem .mgsv)"
        return " + ".join(parts)


def collect_items(qdir, packs, lang, ref_packs=()):
    items = {}
    if qdir and os.path.isdir(qdir):
        for fn in sorted(os.listdir(qdir)):
            if not fn.lower().endswith(".lua") or fn[:-4] == DISABLED_LIST_STEM:
                continue
            try:
                with open(os.path.join(qdir, fn), "r", encoding="utf-8", errors="replace", newline="") as f:
                    raw = f.read()
                ident = text_ident(raw)
            except OSError:
                continue
            it = items.setdefault((fn[:-4], ident), Item(fn[:-4], ident))
            it.norm = text_norm_ident(raw)
            it.installed = True
    for pk in packs:
        for stem, txt in pk.quests.items():
            it = items.setdefault((stem, text_ident(txt)), Item(stem, text_ident(txt)))
            it.norm = text_norm_ident(txt)
            if pk not in it.packs:
                it.packs.append(pk)
    for it in items.values():
        if it.packs and it.qid:
            it.title = it.packs[0].lookup(it.qid, lang)[0].strip()
        elif it.installed and it.qid:
            # instalada sem .mgsv no lote: acha o nome num .mgsv conhecido que tenha o MESMO conteudo
            # (mesmo arquivo + mesmo texto), para nao confundir com outra missao de mesmo ID
            for pk in ref_packs:
                txt = pk.quests.get(it.stem)
                if txt is not None and text_ident(txt) == it.ident:
                    t = pk.lookup(it.qid, lang)[0].strip()
                    if t:
                        it.title, it.title_src = t, pk.name
                        break
    return sorted(items.values(), key=lambda i: (i.num or 10 ** 9, i.stem))


def find_conflicts(items):
    groups = {}
    for it in items:
        if it.num is not None:
            groups.setdefault(it.num, []).append(it)
    return dict((n, g) for n, g in groups.items() if len(g) > 1)


def find_duplicates(items):
    """Grupos de side ops com o MESMO conteudo mas IDs diferentes (ex.: um .mgsv e a copia renumerada).

    Se as duas forem instaladas, a missao aparece duas vezes e gasta dois slots. So conta se algum
    item do grupo vem de um .mgsv do lote (o que ja esta instalado entre si nao e problema nosso)."""
    groups = {}
    for it in items:
        if it.norm and it.num is not None:
            groups.setdefault(it.norm, []).append(it)
    out = []
    for g in groups.values():
        if len(set(i.num for i in g)) > 1 and any(i.packs for i in g):
            out.append(sorted(g, key=lambda i: (i.num, i.stem)))
    return sorted(out, key=lambda g: g[0].num)


def pick_keeper(group):
    """Quem fica com o ID: o que nao da para corrigir > o instalado > o primeiro."""
    return sorted(group, key=lambda i: (i.patchable, not i.installed, i.stem, i.ident))[0]


def suggest_ids(count, used, lo, hi):
    out = []
    n = lo
    while len(out) < count and n <= hi:
        if n not in used and n not in out:
            out.append(n)
        n += 1
    return out


def _lang_headers(data):
    pos = 0
    while True:
        i = data.find(b"LANG", pos)
        if i < 0:
            return
        pos = i + 4
        tag = data[i + 8:i + 10]
        if tag not in (b"BE", b"LE"):
            continue
        end = "<" if tag == b"LE" else ">"
        try:
            count, strbase, tbl = struct.unpack_from(end + "III", data, i + 12)
        except struct.error:
            continue
        if 0 < count < 200000 and i + tbl + 8 * count <= len(data):
            yield i, end, count, tbl


def patch_lang_fpk(data, mapping, hmap):
    """Renomeia caminhos .lng2 e troca hashes name_/info_. Devolve (bytes, info)."""
    b = bytes(data)
    paths = []
    for m in re.finditer(rb"/[\w/.\-]*\.lng2", b):
        pth = m.group(0)
        for old, new in mapping.items():
            if old.encode() in pth:
                paths.append((m.start(), pth, pth.replace(old.encode(), new.encode())))
    for _pos, old_p, new_p in paths:
        if len(old_p) == len(new_p):
            b = b.replace(old_p, new_p)
            b = b.replace(hashlib.md5(old_p).digest(), hashlib.md5(new_p).digest())
    d = bytearray(b)
    blocks = []
    changed = False
    for i, end, count, tbl in list(_lang_headers(bytes(d))):
        ents = [struct.unpack_from(end + "II", d, i + tbl + 8 * k) for k in range(count)]
        new = [(hmap.get(h, h), off) for h, off in ents]
        if new != ents:
            if ents == sorted(ents):
                new.sort(key=lambda e: e[0])
            for k, (h, off) in enumerate(new):
                struct.pack_into(end + "II", d, i + tbl + 8 * k, h, off)
            changed = True
        blocks.append(md5hex(bytes(d[i:i + tbl + 8 * count])))
    info = {"paths": [(o, n) for _p, o, n in paths], "blocks": blocks,
            "changed": changed or bool(paths)}
    return bytes(d), info


def renumber_mgsv(src_path, mapping, out_path, progress=None):
    """mapping: {stem_antigo: stem_novo}. Gera um novo .mgsv; devolve lista de avisos."""
    warnings = []
    hmap = {}
    for old, new in mapping.items():
        qo, qn = qid_of(old), qid_of(new)
        for pre in LANG_PREFIXES:
            hmap[lang_hash(pre + qo)] = lang_hash(pre + qn)
    olds = [(o, qid_of(o)) for o in mapping]
    zin = zipfile.ZipFile(src_path)
    fpk_info = {}
    out_members = []
    meta_idx = None
    for zi in zin.infolist():
        name = zi.filename
        if name.endswith("/"):
            continue
        low = name.replace("\\", "/")
        data = zin.read(name)
        new_name = name
        m = re.search(r"(?i)^(.*gamedir/mod/quests/)([^/]+)\.lua$", low)
        if m and m.group(2) in mapping:
            stem = m.group(2)
            new_name = m.group(1) + mapping[stem] + ".lua"
            txt = data.decode("utf-8", "replace")
            txt = txt.replace(stem, mapping[stem]).replace(qid_of(stem), qid_of(mapping[stem]))
            old_num = str(int(qid_of(stem)[1:]))
            txt = re.sub(r"(questId\s*=\s*)%s\b" % old_num, lambda mm: mm.group(1) + str(int(qid_of(mapping[stem])[1:])), txt)
            data = txt.encode("utf-8")
        elif low.lower().endswith(".fpk") and b"LANG" in data:
            data2, info = patch_lang_fpk(data, mapping, hmap)
            if info["changed"]:
                fpk_info["/" + low.lstrip("/")] = dict(info, md5=md5hex(data2))
                data = data2
        elif low.lower().endswith("metadata.xml"):
            meta_idx = len(out_members)
        else:
            for old, qo in olds:
                if qo.encode() in data or old.encode() in data:
                    warnings.append("%s ainda cita %s (nao foi alterado; teste a missao)" % (name, qo))
                    break
        out_members.append([new_name, data])

    if meta_idx is not None:
        xml = out_members[meta_idx][1].decode("utf-8", "replace")
        for fpk, info in fpk_info.items():
            xml = re.sub(r'(FilePath="%s"[^>]*?ContentHash=")[0-9A-Fa-f]{32}' % re.escape(fpk),
                         lambda mm: mm.group(1) + info["md5"], xml)
            ps, bl = info["paths"], info["blocks"]
            for j, (op, np_) in enumerate(ps):
                h = bl[j] if len(bl) == len(ps) else None
                if h is None:
                    warnings.append("%s: varios blocos de idioma; hash do FpkEntry nao atualizado" % fpk)
                pat = r'(FpkFile="%s"\s+FilePath=")%s("\s+ContentHash=")[0-9A-Fa-f]{32}' % (
                    re.escape(fpk), re.escape(op.decode()))
                xml, n = re.subn(pat, lambda mm: mm.group(1) + np_.decode() + mm.group(2) +
                                 (h or "0" * 32), xml)
                if n == 0:
                    xml = xml.replace(op.decode(), np_.decode())
        for old, new in mapping.items():
            xml = xml.replace("ih_quest_" + qid_of(old) + ".lua", "ih_quest_" + qid_of(new) + ".lua")
            xml = xml.replace(old + ".lua", new + ".lua")
        suffix = " (" + ", ".join(qid_of(n) for n in mapping.values()) + ")"
        xml = re.sub(r'(<ModEntry[^>]*?\sName=")([^"]*)(")',
                     lambda mm: mm.group(1) + re.sub(r"\s\(q\d{5}(, q\d{5})*\)$", "", mm.group(2)) + suffix + mm.group(3),
                     xml, count=1)
        out_members[meta_idx][1] = xml.encode("utf-8")

    tmp = out_path + ".tmp"
    with zipfile.ZipFile(tmp, "w", zipfile.ZIP_DEFLATED) as zo:
        for nm, dt in out_members:
            zo.writestr(nm, dt)
    os.replace(tmp, out_path)
    return warnings

# ---------------------------------------------------------------------------
# Interface
# ---------------------------------------------------------------------------
def config_path():
    here = get_base_path()
    p = os.path.join(here, "side_ops_manager.json")
    try:
        with open(p, "a"):
            pass
        return p
    except OSError:
        return os.path.join(os.path.expanduser("~"), "side_ops_manager.json")



def open_folder(path):
    try:
        if sys.platform.startswith("win"):
            os.startfile(path)  # noqa
        elif sys.platform == "darwin":
            os.system('open "%s"' % path)
        else:
            os.system('xdg-open "%s" >/dev/null 2>&1 &' % path)
    except Exception:
        pass


def main():
    from qt_interface import run
    return run(sys.modules[__name__])


if __name__ == "__main__":
    main()
