import os
# -*- coding: utf-8 -*-
import json, re, html, datetime

BASE = os.path.dirname(os.path.abspath(__file__))

def asset_v(rel):
    """Asset-URL mit Inhalts-Hash (?v=...) - netlify.toml cached /assets/* ein Jahr
    "immutable"; ohne neuen URL-Parameter kaemen geaenderte Bilder nie bei den Nutzern an."""
    import hashlib as _hl
    p = os.path.join(BASE, rel)
    try:
        return rel + "?v=" + _hl.sha1(open(p, "rb").read()).hexdigest()[:8]
    except OSError:
        return rel


# ---------------------------------------------------------------------------
# Sportarten-Konfiguration: ftem_sports.json
#   id    -> interner Schluessel (auch fuer #hash-Navigation) und Standard-Datendatei
#   name  -> Anzeigename
#   short -> Kuerzel auf den Auswahl-Karten
#   file  -> (optional) Datendatei; sonst wird ftem_data_<id>.json gesucht
# Sprachen: uebersetzte Texte in translations.json (fr/it, Fallback = Deutsch).
# Ausgabe: pro Sprache EINE Datei (index.html = DE, fr.html, it.html) mit
# Startseite + allen Sportarten, Wechsel per JS/#hash.
# ---------------------------------------------------------------------------
SPORTS = json.load(open(os.path.join(BASE, "ftem_sports.json"), encoding="utf-8"))["sports"]
try:
    TR = json.load(open(os.path.join(BASE, "translations.json"), encoding="utf-8"))
except FileNotFoundError:
    TR = {}
# Link-Uebersetzungen: URL der FR/IT/EN-Version eines verlinkten Dokuments
# (gepflegt ueber links-sprachen-inventar.xlsx). Fehlt eine Sprache,
# bleibt automatisch der deutsche Link.
try:
    LINK_TR = json.load(open(os.path.join(BASE, "link_translations.json"), encoding="utf-8"))
except FileNotFoundError:
    LINK_TR = {}

def lhref(href, lang):
    if lang == "de" or not href:
        return href
    return LINK_TR.get(href, {}).get(lang) or href
LANGS = ["de", "fr", "it", "en"]
FILES = {"de": "index.html", "fr": "fr.html", "it": "it.html", "en": "en.html"}

# --- Admin-Bereich -----------------------------------------------------------
# Passwort fuer den Admin-/Bearbeitungsbereich (dezentes Schloss-Icon unten auf der Startseite)
ADMIN_PW = "ftem26*"
# Passwort fuer den versteckten Praesentationsmodus (dezentes ⛶-Symbol unten auf den Sportseiten)
PRES_PW = "FTEMP"
# Uebergeordnete Mission-Seite (Link folgt). Solange leer, oeffnet der Mission-Button
# eine Auswahl der Sportarten-Missionen (aus ftem_sports.json).
MISSION_URL = ""
PRES_TITLE = {"de": "Präsentationsmodus", "fr": "Mode présentation", "it": "Modalità presentazione", "en": "Presentation mode"}
PRES_PWPH = {"de": "Passwort", "fr": "Mot de passe", "it": "Password", "en": "Password"}
# Cloud-Speicher (Supabase) fuer direkt gespeicherte, fuer alle sichtbare Aenderungen.
# Einmalig eintragen (siehe SETUP-ADMIN.md). Solange leer: Seite laeuft normal,
# Admin bietet dann Datei-Download als Rueckfall.
SUPABASE_URL = "https://xphbwnzyebbejsdeqled.supabase.co"
SUPABASE_ANON_KEY = "sb_publishable_UQLqY8OqccllVy9t1FRlFQ_HZr_--D_"

# Live-Adresse der Seite (Netlify), z. B. "https://ftem-projekt.netlify.app".
# Wird fuer das Teilen-Vorschaubild (Open Graph) als absolute Bild-URL genutzt.
# Leer lassen = relative URL (funktioniert bei vielen, aber nicht allen Diensten).
SITE_URL = "https://my.ftem.swiss-ski.ch"

# Englische UI-Texte fuer tr()-Aufrufe (Inhalte aus den Excels bleiben vorerst deutsch)
TR_EN_UI = {
    "Athlet:innen-Weg": "Athlete pathway",
    "Zu Thema springen…": "Jump to topic…",
    "mehr ▾": "more ▾",
    "weniger ▴": "less ▴",
    "Spalte hervorheben": "Highlight column",
    "Stufe hervorheben": "Highlight stage",
    "Drucken / als PDF speichern": "Print / save as PDF",
    "Quelle:": "Source:",
    "aufbereitet am": "prepared on",
    "Themen mit Treffern": "Topics with hits",
    "Themen · F1–M": "Topics · F1–M",
    "Sport & Athlet:in": "Sport & athlete",
    "Material": "Equipment",
    "Strukturen & Umfeld": "Structures & environment",
    "Für Trainer:innen": "For coaches",
}

def tr(s, lang):
    if lang == "de" or s is None:
        return s
    if lang == "en":
        return TR_EN_UI.get(s, TR.get("en", {}).get(s, s))
    return TR.get(lang, {}).get(s, s)

# Kurzbeschrieb "Was ist FTEM?" auf der Auswahlseite (mit Swiss Olympic)
FTEM_INFO = {
 "de": {
   "title": "Was ist FTEM?",
   "lead": 'FTEM ist das gemeinsame Rahmenkonzept von <b>Swiss Olympic</b> und <b>Swiss-Ski</b> für die langfristige Athlet:innen- und Sportentwicklung im Schneesport. Es beschreibt den ganzen Weg – vom ersten Schneekontakt bis zur Weltspitze – in vier Schlüsselphasen und zehn Entwicklungsstufen (F1–M).',
   "phases": [
     ("F","Foundation","F1–F3","Fundament legen: vielseitige Bewegungs- und Schneesport-Grundlagen erwerben, anwenden und festigen."),
     ("T","Talent","T1–T4","Potenzial zeigen und entwickeln: Talente bestätigen sich, trainieren gezielt und schaffen den Durchbruch."),
     ("E","Elite","E1–E2","Die Schweiz international vertreten: Weltcup, WM und Olympische Spiele auf Elite-Niveau."),
     ("M","Mastery","M","Die Weltspitze prägen: über Jahre nachhaltig Erfolge auf höchstem Niveau."),
   ],
 },
 "fr": {
   "title": "Qu&#x27;est-ce que FTEM ?",
   "lead": 'FTEM est le cadre de référence commun de <b>Swiss Olympic</b> et <b>Swiss-Ski</b> pour le développement à long terme des athlètes et du sport dans les sports de neige. Il décrit tout le parcours – du premier contact avec la neige jusqu&#x27;à l&#x27;élite mondiale – en quatre phases clés et dix niveaux de développement (F1–M).',
   "phases": [
     ("F","Foundation","F1–F3","Poser les bases : acquérir, appliquer et consolider des bases variées de mouvement et de sports de neige."),
     ("T","Talent","T1–T4","Révéler et développer le potentiel : les talents se confirment, s&#x27;entraînent de manière ciblée et percent."),
     ("E","Elite","E1–E2","Représenter la Suisse au niveau international : Coupe du monde, championnats du monde et Jeux olympiques."),
     ("M","Mastery","M","Marquer l&#x27;élite mondiale : des succès durables au plus haut niveau pendant des années."),
   ],
 },
 "it": {
   "title": "Che cos&#x27;è FTEM?",
   "lead": 'FTEM è il quadro di riferimento comune di <b>Swiss Olympic</b> e <b>Swiss-Ski</b> per lo sviluppo a lungo termine degli atleti e dello sport negli sport sulla neve. Descrive l&#x27;intero percorso – dal primo contatto con la neve fino all&#x27;élite mondiale – in quattro fasi chiave e dieci livelli di sviluppo (F1–M).',
   "phases": [
     ("F","Foundation","F1–F3","Costruire le basi: acquisire, applicare e consolidare basi motorie e di sport sulla neve variate."),
     ("T","Talent","T1–T4","Mostrare e sviluppare il potenziale: i talenti si confermano, si allenano in modo mirato e sfondano."),
     ("E","Elite","E1–E2","Rappresentare la Svizzera a livello internazionale: Coppa del Mondo, Mondiali e Giochi olimpici."),
     ("M","Mastery","M","Segnare l&#x27;élite mondiale: successi duraturi al massimo livello per anni."),
   ],
 },
 "en": {
   "title": "What is FTEM?",
   "lead": 'FTEM is the shared framework of <b>Swiss Olympic</b> and <b>Swiss-Ski</b> for long-term athlete and sport development in snow sports. It describes the entire journey – from the first contact with snow to the world class – in four key phases and ten development stages (F1–M).',
   "phases": [
     ("F","Foundation","F1–F3","Building the foundation: acquiring, applying and consolidating versatile movement and snow-sport basics."),
     ("T","Talent","T1–T4","Showing and developing potential: talents confirm themselves, train purposefully and achieve the breakthrough."),
     ("E","Elite","E1–E2","Representing Switzerland internationally: World Cup, World Championships and Olympic Games at elite level."),
     ("M","Mastery","M","Shaping the world class: sustained success at the highest level over years."),
   ],
 },
}
PLACE = {
 "de": 'Der Athlet:innen-Weg für <b>{name}</b> ist noch nicht erfasst – Inhalte folgen.<br><br>Sobald die Daten vorliegen, kommen sie in die Datei <code>{file}</code> und die Seite wird mit <code>python3 build.py</code> neu erzeugt.',
 "fr": 'Le parcours de l&#x27;athlète pour <b>{name}</b> n&#x27;est pas encore saisi – contenus à venir.<br><br>Dès que les données seront disponibles, elles seront ajoutées au fichier <code>{file}</code> et la page sera régénérée avec <code>python3 build.py</code>.',
 "it": 'Il percorso dell&#x27;atleta per <b>{name}</b> non è ancora disponibile – contenuti in arrivo.<br><br>Non appena i dati saranno disponibili, verranno inseriti nel file <code>{file}</code> e la pagina sarà rigenerata con <code>python3 build.py</code>.',
 "en": 'The athlete pathway for <b>{name}</b> is not yet available – content coming soon.<br><br>Once the data is available, it will be added to <code>{file}</code> and the page rebuilt with <code>python3 build.py</code>.',
}
HOME_SUB = {
 "de": "Swiss-Ski Entwicklungsstufen F1–M · Sportart auswählen",
 "fr": "Niveaux de développement Swiss-Ski F1–M · Choisir un sport",
 "it": "Livelli di sviluppo Swiss-Ski F1–M · Scegliere lo sport",
 "en": "Swiss-Ski development stages F1–M · Choose a sport",
}
NODATA = {"de": "Inhalte folgen", "fr": "Contenus à venir", "it": "Contenuti in arrivo", "en": "Content coming soon"}
BACK = {"de": "← Sportarten", "fr": "← Sports", "it": "← Sport", "en": "← Sports"}
BACK_TITLE = {"de": "Zurück zur Auswahl", "fr": "Retour à la sélection", "it": "Torna alla selezione", "en": "Back to selection"}
SEARCH_PH = {"de": "Suche…", "fr": "Rechercher…", "it": "Cerca…", "en": "Search…"}
EXPAND_ALL = {"de": "Alle öffnen", "fr": "Tout ouvrir", "it": "Apri tutto", "en": "Open all"}
COLLAPSE_ALL = {"de": "Alle schliessen", "fr": "Tout fermer", "it": "Chiudi tutto", "en": "Close all"}
CLEAR_LBL = {"de": "Leeren", "fr": "Effacer", "it": "Cancella", "en": "Clear"}
CHAT_BTN = {"de": "FTEM-Coach (KI)", "fr": "Coach FTEM (IA)", "it": "Coach FTEM (IA)", "en": "FTEM Coach (AI)"}

FULL = {"F1":"Foundation 1","F2":"Foundation 2","F3":"Foundation 3","T1":"Talent 1","T2":"Talent 2","T3":"Talent 3","T4":"Talent 4","E1":"Elite 1","E2":"Elite 2","M":"Mastery"}
# Fallback, falls eine Datendatei keine "ages" enthaelt (Alterskategorien pro Sportart)
AGE = {"F1":"U8","F2":"U8–U10","F3":"U10–U12","T1":"U12–U14","T2":"U14–U16","T3":"U16+","T4":"U18+","E1":"","E2":"","M":""}
GROUP_ORDER = ["Sport & Athlet:in","Material","Strukturen & Umfeld","Für Trainer:innen"]

def ph(st): return "foundation" if st[0]=="F" else "talent" if st[0]=="T" else "elite" if st[0]=="E" else "mastery"
def esc(s): return html.escape(s, quote=True)

# "FTEM" in den vier Phasenfarben (Anpassung von Luca, Commit "Farben FTEM")
FTEM = '<span class="fF">F</span><span class="fT">T</span><span class="fE">E</span><span class="fM">M</span>'

# SC/ST/LT + optionale Nummer + optionaler Zusatz ("ST Nachwuchs:", "ST Elite:", "ST relève :")
SC_RE = re.compile(r'^((?:SC|ST|LT|TB)(?:\s?\d+[a-z]?)?(?:\s+[A-Za-zÀ-ÿ]{2,14})?)\s*[:.\)]\s*(.*)$', re.S)
def _badge(lbl):
    # LT = Leistungstest: eigene Farbe, damit SC und LT auf einen Blick unterscheidbar sind
    lbl = lbl.strip()
    return '<span class="badge'+(' lt' if re.match(r'LT\b|LT\s?\d', lbl) else '')+'">'+esc(lbl)+'</span>'

# Einheitliche Titel-Erkennung (ueber alle Themen/Sportarten/Stufen gleich)
# "Label: Wert" nur mit Leerzeichen nach dem Doppelpunkt -> schuetzt Gender-Doppelpunkt
# (z.B. "Trainer:innen", "Athlet:innen" werden NICHT als Label erkannt).
LABELVAL_RE = re.compile(r'^([^:\n]{2,44}):[ \t\xa0]+(\S.*)$', re.S)

def _is_title_label(lab):
    lab = (lab or "").strip()
    if len(lab) < 2 or len(lab) > 44: return False
    if not (lab[0].isalpha() and lab[0].isupper()): return False   # Titel beginnen gross
    if lab.endswith((".", "!", "?")) or ". " in lab: return False  # keine ganzen Saetze
    return True

def _is_head_line(s):
    s = (s or "").strip()
    if len(s) < 2 or len(s) > 50: return False
    if s.endswith((".", ",", ";", "!", "?", ":")): return False
    if "," in s or ":" in s: return False
    if not (s[0].isalpha() and s[0].isupper()): return False       # Zahlen/Werte beginnen nicht gross
    return len(s.split()) <= 6

def _bodyhtml(txt):
    txt = (txt or "").strip()
    if not txt: return ""
    bl = bullets_from_text(txt)
    if bl: return bl
    return '<p>'+esc(txt).replace("\n", "<br>")+'</p>'

def render_block(block, link_texts):
    b = block.strip()
    if not b: return ""
    # Stern-Absatz ("*Mädchen: …", "* Window of Opportunity …") = schlichter
    # Absatz; gsd_wrap macht daraus ggf. den markierten Geschlechter-Kasten
    if b.startswith("*"):
        return '<p>'+esc(b).replace("\n", "<br>")+'</p>'
    # Explizite Admin-Schreibweise: "---" allein = Trennstrich
    if re.fullmatch(r'-{3,}', b):
        return '<hr class="chr">'
    if b in link_texts:  # pure link-label token, shown as button instead
        return ""
    # "ON SNOW" / "OFF SNOW" als Kopfzeile -> Zonen-Chip wie im Athlet:innen-Weg
    _l0 = b.split("\n", 1)
    if _SNOW_RE.match(_l0[0].strip()) and _l0[0].strip() != _l0[0].strip().upper():   # GROSS = normale Kopfzeile
        return _snow_zone_html(_l0[0].strip(), _l0[1] if len(_l0) > 1 else "")
    # Explizite Admin-Schreibweise: "((Label))" als erste Zeile = Zonen-Chip
    _mz = re.match(r'^\(\((.{1,28})\)\)\s*$', _l0[0].strip())
    if _mz:
        zbody, _zl = _zone_body(_l0[1] if len(_l0) > 1 else "")
        return '<div class="zone"><span class="zlab">'+esc(_mz.group(1).strip())+'</span>'+zbody+'</div>'
    lines = [l for l in b.split("\n")]
    nonempty = [l.strip() for l in lines if l.strip()]
    # Explizite Admin-Schreibweise: "[[Etikett]] Text"-Zeilen = Badge-Liste
    _bg = [re.match(r'^\[\[(.{1,28})\]\]\s*(.*)$', l) or SC_RE.match(l) for l in nonempty]
    if nonempty and sum(1 for m in _bg if m) >= max(1, len(nonempty)-1):
        out = '<ul class="sc">'
        for l, m in zip(nonempty, _bg):
            if m:
                out += '<li>'+_badge(m.group(1))+' '+esc(m.group(2).strip())+'</li>'
            else:
                out += '<li>'+esc(l)+'</li>'
        return out + '</ul>'
    # bullet list ("•", "·", "- " oder "– " am Zeilenanfang)
    if any(_is_bul(l) for l in lines):
        intro, items = [], []
        for l in lines:
            ls = l.strip()
            if _is_bul(ls):
                items.append(_unbul(ls))
            elif ls:
                if not items: intro.append(ls)
                else: items.append(ls)
        out = ""
        if intro: out += '<p class="bi">'+esc(intro[0])+'</p>'
        if len(intro) > 1: out += '<p>'+esc(" ".join(intro[1:]))+'</p>'
        out += '<ul class="bl">'+"".join('<li>'+esc(i)+'</li>' for i in items if i)+'</ul>'
        return out
    # SC/ST list
    sc_hits = [l for l in nonempty if SC_RE.match(l)]
    if len(nonempty) >= 1 and len(sc_hits) >= 1 and len(sc_hits) >= max(1, len(nonempty)-1):
        out = '<ul class="sc">'
        for ls in nonempty:
            m = SC_RE.match(ls)
            if m:
                out += '<li>'+_badge(m.group(1))+' '+esc(m.group(2).strip())+'</li>'
            else:
                out += '<li>'+esc(ls)+'</li>'
        out += '</ul>'
        return out
    ne = [l.strip() for l in lines if l.strip()]
    # Fall A: mehrere "Label: Wert"-Zeilen -> jede Zeile Titel + Wert (z.B. Rot/Gelb/Gruen)
    ms = [LABELVAL_RE.match(l) for l in ne]
    if len(ne) >= 2 and all(ms) and all(_is_title_label(m.group(1)) for m in ms):
        out = ""
        for m in ms:
            out += '<p class="bh">'+esc(m.group(1).strip())+'</p>'
            val = m.group(2).strip()
            if val: out += '<p>'+esc(val)+'</p>'
        return out
    first = lines[0].strip()
    # Fall B: erste Zeile "Label: Wert" -> Titel + (Wert & restliche Zeilen als Text)
    mf = LABELVAL_RE.match(first)
    if mf and _is_title_label(mf.group(1)):
        head = mf.group(1).strip()
        rest = "\n".join([mf.group(2).strip()] + list(lines[1:])).strip()
        return '<p class="bh">'+esc(head)+'</p>'+_bodyhtml(rest)
    # Fall C: erste Zeile endet mit ":" -> reine Titelzeile + Rest
    # (fuehrende Anfuehrungszeichen zaehlen nicht, z.B. '"Sich konzentrieren":')
    _fc = first.lstrip('"«»\'„“”')
    if first.endswith(":") and 2 <= len(first) <= 60 and _fc[:1].isupper():
        head = first[:-1].strip()
        if head:
            return '<p class="bh">'+esc(head)+'</p>'+_bodyhtml("\n".join(lines[1:]))
    # Fall D: kurze Titelzeile ohne Satzzeichen + Rest als Text.
    # ABER: sieht die Folgezeile selbst wie ein Titel aus (gleichartige kurze
    # Phrasen untereinander, z.B. "Psychologische Grundtechniken erlernen"/
    # "Regenerations-& Präventionsmassn. ausprobieren"), dann ist es eine
    # Aufzaehlung gleichwertiger Zeilen -> alles in einheitlicher Schrift.
    if len(lines) >= 2 and _is_head_line(first) and not _is_head_line(lines[1].strip()):
        return '<p class="bh">'+esc(first)+'</p>'+_bodyhtml("\n".join(lines[1:]))
    # Fall E: einzelne kurze Titel-Phrase (z.B. "Familie", "Belastungsvertraeglichkeit aufbauen")
    if len(ne) == 1 and _is_head_line(ne[0]):
        return '<p class="bh">'+esc(ne[0])+'</p>'
    return _bodyhtml(b)

def clean_ws(s):
    # nur fuer die Anzeige: Tabs zu Leerzeichen, Mehrfach-Leerzeichen und
    # riesige Luecken zusammenfassen, Zeilenenden trimmen. Absaetze (\n\n) bleiben.
    s = s.replace("\t", " ")
    lines = [re.sub(r" {2,}", " ", ln).rstrip() for ln in s.split("\n")]
    return re.sub(r"\n{3,}", "\n\n", "\n".join(lines)).strip()

# Off-Snow / On-Snow Zonen-Gruppierung: "Ziele Off-Snow: ..." -> Zone "Off-Snow"
ZONE_RE = re.compile(r'^(.{1,20}?)\s+(Off-Snow|On-Snow)\s*[:.]\s*(.*)$', re.S)

# "ON SNOW"/"OFF SNOW" als eigenstaendige Kopfzeile (Startseiten-Popups) -> gleicher Chip-Look
_SNOW_RE = re.compile(r'^(on|off)[\s -]?snow:?$', re.I)

def _snow_zone_html(first, rest):
    lab = 'On-Snow' if first.strip().lower().startswith('on') else 'Off-Snow'
    items, other = [], []
    for l in (rest or "").split("\n"):
        ls = l.strip()
        if not ls: continue
        if ls[:1] in "-–•":
            items.append(ls.lstrip("-–•").strip())
        elif items:
            items[-1] += " " + ls      # Zeilenumbruch innerhalb eines Punkts
        else:
            other.append(ls)
    body = ""
    if other: body += '<p>'+esc(" ".join(other))+'</p>'
    if items: body += '<ul class="bl">'+"".join('<li>'+esc(i)+'</li>' for i in items if i)+'</ul>'
    if not body and (rest or "").strip(): body = _bodyhtml(rest)
    return '<div class="zone"><span class="zlab">'+lab+'</span>'+body+'</div>'

# Mehrsatz-Fliesstext -> Stichpunkte (ein Satz = ein Bullet), mit Abkuerzungs-Schutz
_ABBR = ["z.B.","z. B.","u.a.","u. a.","d.h.","d. h.","u.v.m.","o.ä.","u.ä.","ca.","bzw.",
         "inkl.","exkl.","max.","min.","Nr.","sek.","Sek.","Min.","Std.","etc.","usw.",
         "evtl.","ggf.","vs.","engl.","env.","p.ex.","p. ex.","c.-à-d.","ecc.","Bsp.","versch.","bspw.","mind.","insb.","sog.","vgl.","spez.","allg.","resp.","e.g.","i.e.","p.es.","p. es.","cfr."]
_SENT_SPLIT = re.compile(r'(?<=[.!?])\s+(?=[«"„(\[A-ZÄÖÜ0-9])')
def split_sentences(text):
    t = text
    for a in _ABBR:
        t = t.replace(a, a.replace(".", "\x00"))
    t = re.sub(r'(\d)\.(\d)', lambda m: m.group(1)+"\x00"+m.group(2), t)   # Dezimalzahlen
    t = re.sub(r'\b(\d{1,2})\.(?=\s[A-ZÄÖÜ])', lambda m: m.group(1)+"\x00", t)  # Ordinalzahlen
    parts = [p.strip() for p in _SENT_SPLIT.split(t) if p.strip()]
    out = []
    for p in parts:
        p = p.replace("\x00", ".").strip()
        if p.endswith(".") and not p.endswith(".."):
            p = p[:-1]
        out.append(p)
    return out
# Wörter nach einem Komma, die einen Nebensatz einleiten (kein Aufzählungsglied)
_CONNECTORS = {"um","damit","sodass","wobei","weil","da","wenn","falls","aber","sondern",
    "denn","dabei","während","bis","obwohl","indem","ohne","statt","anstatt","jedoch",
    "allerdings","sowie","respektive","resp","bzw","evtl","ggf","wodurch","womit",
    "welche","welcher","welches","was","also","dann","je","und","oder",
    "für","mit","im","in","auf","bei","von","zur","zum","nach","über","unter",
    "durch","gegen","an","am","aus","vor","als"}
def split_commas(s):
    # Trennung an Top-Level-Kommas; Klammern, Dezimalkommas (1,3) und Nebensatz-Kommas bleiben
    parts, depth, cur, n = [], 0, "", len(s)
    for i, ch in enumerate(s):
        if ch in "([{": depth += 1
        elif ch in ")]}": depth = max(0, depth - 1)
        if ch == "," and depth == 0:
            prevc = s[i-1] if i > 0 else ""
            if prevc.isdigit() and i+1 < n and s[i+1].isdigit():
                cur += ch; continue          # Dezimalkomma
            j = i + 1
            while j < n and s[j] == " ": j += 1
            w = ""
            while j < n and s[j].isalpha(): w += s[j]; j += 1
            if w.lower() in _CONNECTORS:
                cur += ch; continue          # Nebensatz-/Konjunktions-Komma
            parts.append(cur); cur = ""
        else:
            cur += ch
    parts.append(cur)
    return [p.strip() for p in parts if p.strip()]

def sentence_bullets(text):
    # Satz- UND Komma-Aufzählungen -> Liste von Stichpunkten (oder None)
    if "\n" in text or "•" in text:
        return None
    items = []
    for s in split_sentences(text):
        parts = split_commas(s)
        if len(parts) >= 2:
            items.extend(parts)
        else:
            items.append(s)
    return items if len(items) >= 2 else None

def bullets_from_text(text):
    items = sentence_bullets(text)
    if items:
        return '<ul class="bl">'+"".join('<li>'+esc(s)+'</li>' for s in items)+'</ul>'
    return None

_BUL_RE = re.compile(r'^([•·‣]|[-–]\s)')
def _is_bul(l): return bool(_BUL_RE.match((l or "").strip()))
def _unbul(l): return re.sub(r'^[•·‣\-–]+\s*', '', (l or "").strip()).strip()

def _zone_body(text):
    lines = text.split("\n")
    if any(_is_bul(l) for l in lines):
        items = [_unbul(l) for l in lines if _is_bul(l)]
        intro = " ".join(l.strip() for l in lines if l.strip() and not _is_bul(l))
        html = (esc(intro)+" ") if intro else ""
        html += '<ul class="bl">'+"".join('<li>'+esc(i)+'</li>' for i in items if i)+'</ul>'
        return html, True
    bl = bullets_from_text(text)
    if bl:
        return bl, True
    return esc(text).replace("\n", "<br>"), False

def render_zone_groups(blocks):
    parsed = []
    for b in blocks:
        b = b.strip()
        if not b: continue
        head = b.split("\n", 1)
        m = ZONE_RE.match(head[0].strip())
        if not m: return None
        label, zone, rest = m.group(1).strip(), m.group(2), m.group(3).strip()
        tail = head[1] if len(head) > 1 else ""
        text = "\n".join(x for x in ([rest] if rest else []) + ([tail] if tail.strip() else [])).strip()
        parsed.append((zone, label, text))
    if len(parsed) < 2: return None
    order, buckets = [], {}
    for zone, label, text in parsed:
        if zone not in buckets: buckets[zone] = []; order.append(zone)
        buckets[zone].append((label, text))
    out = ""
    for zone in order:
        out += '<div class="zone"><span class="zlab">'+esc(zone)+'</span>'
        for label, text in buckets[zone]:
            body, is_list = _zone_body(text)
            if is_list:
                out += '<div class="zsub zsub-l"><span class="zk">'+esc(label)+'</span>'+body+'</div>'
            else:
                out += '<div class="zsub"><span class="zk">'+esc(label)+'</span> '+body+'</div>'
        out += '</div>'
    return out

def fnv36(s):
    """FNV-1a (32 Bit, base36) - identisch zur JS-Version (Math.imul). Fingerabdruck
    des deutschen Quelltexts: Overrides, die dem Quelltext entsprechen, werden im
    Frontend ignoriert (sie wuerden sonst die Uebersetzungen ueberdecken)."""
    h = 0x811C9DC5
    for _c in s:
        h ^= ord(_c)
        h = (h * 0x01000193) & 0xFFFFFFFF
    if h == 0: return "0"
    _d = "0123456789abcdefghijklmnopqrstuvwxyz"; _r = ""
    while h: _r = _d[h % 36] + _r; h //= 36
    return _r

_MDLNK_RE = re.compile(r'\[([^\[\]]+)\]\((https?://[^\s<>"\')]+)\)')
_URL_RE = re.compile(r'(^|[\s>(])(https?://[^\s<>"\']+)')

def linkify_html(h):
    """Gegenstueck zu linkifyHtml() im Frontend: "[Text](https://…)" und nackte
    http(s)-Adressen in bereits escapetem HTML klickbar machen. Nur http/https;
    Anfuehrungszeichen sind in der URL nicht erlaubt (kein Attribut-Ausbruch)."""
    keep = []
    def _md(m):
        keep.append('<a class="txtlnk" href="'+m.group(2)+'" target="_blank" rel="noopener">'+m.group(1)+'</a>')
        return ''+str(len(keep)-1)+''
    h = _MDLNK_RE.sub(_md, h)
    def _bare(m):
        u = m.group(2); tail = ''
        m2 = re.search(r'[.,;:!?)]+$', u)
        if m2:
            tail = m2.group(0); u = u[:-len(tail)]
        lbl = re.sub(r'^https?://', '', u)
        if not lbl:
            return m.group(0)
        keep.append('<a class="txtlnk" href="'+u+'" target="_blank" rel="noopener">'+lbl+'</a>')
        return m.group(1)+''+str(len(keep)-1)+''+tail
    h = _URL_RE.sub(_bare, h)
    return re.sub(r'(\d+)', lambda m: keep[int(m.group(1))], h)


# --- Geschlechtsspezifische Hinweise hervorheben (Icon + dezenter Rahmen) -----
# Uebergangsloesung (Entscheid Michael/Marine): Der Text bleibt stehen, wird aber
# markiert. Zwei Formen, rein aus der Darstellung abgeleitet (Quelldaten und
# Uebersetzungen bleiben unveraendert, keine neuen Pendenzen):
#  1) Stern-Absaetze ("* Window of Opportunity bei Maedchen T1" usw.) werden zum
#     Kasten mit Icon und Titelzeile - aber nur, wenn sie Geschlechts-/Adoleszenz-
#     Begriffe enthalten ("*Windows of Opportunity 8-13 Jahre" bleibt normal).
#  2) "Window of Opportunity" im Fliesstext (Makroplanung, Startseiten-Popups)
#     bekommt eine kleine Inline-Markierung mit Icon.
GSD_CAP = {"de": "Geschlechtsspezifische Unterschiede", "fr": "Diff\u00e9rences li\u00e9es au sexe",
           "it": "Differenze legate al sesso", "en": "Sex-specific differences"}
_GSD_KW = re.compile(r'M[\u00e4a]dchen|Jungen|Knaben|filles|gar[c\u00e7]ons|ragazz[ei]|girls|boys|Adoleszenz|adolescence|adolescenza', re.I)
_GSD_P  = re.compile(r'<p>(\*(?:(?!</p>).)*)</p>', re.S)
_GSD_INL = re.compile(r'(?<!\w)[Ww]indow of [Oo]pportunity(?!s)')

def _gsd_icon(cls):
    return '<img class="'+cls+'" src="'+asset_v("assets/gsd-icon.png")+'" alt="" loading="lazy">'

def gsd_wrap(html, lang):
    if 'pportunity' not in html and not _GSD_KW.search(html):
        return html
    cap = GSD_CAP.get(lang, GSD_CAP["de"])
    hold = []
    def _box(m):
        body = m.group(1)
        if not _GSD_KW.search(body):
            return m.group(0)
        lines = [re.sub(r'^\*\s*', '', l.strip()) for l in body.split('<br>')]
        hold.append('<div class="gsdbox">'+_gsd_icon("gsd-ic")
                    + '<span class="gsd-tx"><b class="gsd-cap">'+esc(cap)+'</b>'
                    + '<br>'.join(lines)+'</span></div>')
        return '\x02'+str(len(hold)-1)+'\x02'
    html = _GSD_P.sub(_box, html)
    html = _GSD_INL.sub(lambda m: '<span class="gsdinl">'+_gsd_icon("gsd-ici")+m.group(0)+'</span>', html)
    return re.sub('\x02(\\d+)\x02', lambda m: hold[int(m.group(1))], html)


def _mdlinks(lks, lang="de"):
    """Bestehende Link-Buttons als "[Text](URL)"-Zeilen (Admin-Schreibweise)."""
    seen = set(); out = []
    for l in (lks or []):
        h = l.get("href")
        if not h or h in seen: continue
        seen.add(h)
        t = l.get("text") or "Dokument"
        if lang != "de":
            t = tr(t, lang); h = lhref(h, lang)
        out.append("["+t+"]("+h+")")
    return out

def edit_text_with_links(v, lks, lang="de"):
    """Zellentext fuer den Admin-Editor: vorhandene Links werden am Ende als
    eigene "[Text](URL)"-Zeilen angezeigt - im selben Format, in dem Admins
    Links auch neu erfassen. Beim Speichern uebernimmt die Seite diese Zeilen
    wieder als Link-Buttons (siehe applyOverrides im Frontend)."""
    v = (v or "").rstrip()
    md = _mdlinks(lks, lang)
    if not md:
        return v
    return (v+"\n\n" if v else "")+"\n".join(md)

# Eigenstaendige "[Text](URL)"-Zeile -> Link-Knopf an Ort und Stelle
_LNKLINE_RE = re.compile(r'^\[([^\]]{1,140})\]\((https?://[^\s)]+)\)$')

def _lks_html(lines, lang):
    seen = set(); btns = ""
    for l in lines:
        m = _LNKLINE_RE.match(l.strip())
        if not m: continue
        href = lhref(m.group(2), lang)
        if href in seen: continue
        seen.add(href)
        btns += '<a href="'+esc(href)+'" target="_blank" rel="noopener">'+esc(m.group(1).strip())+'</a>'
    return '<div class="lks">'+btns+'</div>' if btns else ""

def render_cell(seg, lang, cid=None, edit=False):
    if edit:
        raw = edit_text_with_links(seg.get("v"), seg.get("l"))
        return '<textarea class="cedit" data-cid="'+esc(cid or "")+'">'+esc(raw)+'</textarea>'
    txt = clean_ws((tr(seg["v"], lang) or "").strip())
    link_texts = set(tr(l["text"], lang) for l in seg["l"] if l.get("text"))
    inner = ""
    if txt:
        blocks = re.split(r'\n\s*\n', txt)
        zoned = render_zone_groups(blocks)
        if zoned is not None:
            inner = zoned
        else:
            # "[Text](URL)"-Zeilen werden GENAU dort zum Link-Knopf, wo sie im
            # Zellentext stehen (auch mitten in der Zelle) - gleiche Logik wie
            # structCell im Frontend.
            parts = []
            for bl in blocks:
                tbuf, lbuf = [], []
                def _flush_t():
                    if tbuf:
                        p = render_block("\n".join(tbuf), link_texts)
                        if p: parts.append(p)
                        del tbuf[:]
                def _flush_l():
                    if lbuf:
                        p = _lks_html(lbuf, lang)
                        if p: parts.append(p)
                        del lbuf[:]
                for ln in bl.split("\n"):
                    if _LNKLINE_RE.match(ln.strip()):
                        _flush_t(); lbuf.append(ln)
                    else:
                        _flush_l(); tbuf.append(ln)
                _flush_t(); _flush_l()
            inner = "".join(parts)
        inner = gsd_wrap(linkify_html(inner), lang)
    text_html = inner or '<div class="empty">–</div>'
    cidattr = (' data-cid="'+esc(cid)+'" data-bh="'+fnv36(seg.get("v") or "")+'"') if cid else ''
    out = '<div class="ctext"'+cidattr+'>'+text_html+'</div>'
    if seg["l"]:
        seen=set(); btns=""
        for l in seg["l"]:
            key=l.get("href")
            if key in seen: continue
            seen.add(key)
            btns += '<a href="'+esc(lhref(l["href"], lang) or "#")+'" target="_blank" rel="noopener">'+esc(tr(l.get("text"), lang) or "Dokument")+'</a>'
        if btns: out += '<div class="lks">'+btns+'</div>'
    # Download-Karten ("dl" im Segment): ein-/ausklappbare Karte mit Titel,
    # Stufen-Chips, Beschreibung und PDF-Knoepfen (z.B. Trainer-Downloads).
    # Standard: eingeklappt, damit der Bereich kompakt bleibt.
    for d in seg.get("dl") or []:
        if d.get("langs") and lang not in d["langs"]:
            continue   # Karte nur in bestimmten Sprachen zeigen (z.B. Dokument nur DE)
        chips = ""
        for c in d.get("chips") or []:
            k = (c or " ")[0].lower()
            k = k if k in "ftem" else "f"
            chips += '<span class="dch-'+k+'">'+esc(c)+'</span>'
        files = ""
        for f in d.get("files") or []:
            href = lhref(f.get("href") or "#", lang)   # Sprachversion des Dokuments, falls vorhanden
            if not href.startswith("http"):
                href = asset_v(href)
            files += ('<a class="dlbtn" href="'+esc(href)+'" download target="_blank" rel="noopener">'
                      '<span class="dic">PDF</span><span><b>'+esc(tr(f.get("label"), lang) or "")+'</b>'
                      '<small>'+esc(tr(f.get("hint"), lang) or "")+'</small></span></a>')
        note = esc(tr(d.get("note"), lang) or "")
        out += ('<details class="dlc"><summary><span class="dlpdf">PDF</span>'
                '<span class="dlt">'+esc(tr(d.get("title"), lang) or "")+'</span>'
                + ('<span class="dlchips">'+chips+'</span>' if chips else '')
                + '<span class="dlchev"></span></summary>'
                '<div class="dlbody">'
                + ('<p class="dldesc">'+esc(tr(d.get("desc"), lang) or "")+'</p>' if d.get("desc") else '')
                + ('<div class="dlrow">'+files+'</div>' if files else '')
                + ('<div class="dlnote">'+note+'</div>' if note else '')
                + '</div></details>')
    return out

# --- Themen-Icons (Inline-SVG, offline) + dezente Bereichsfarben ---
# Einheitlich neutral (Feedback Bjoern: keine unterschiedlichen/blauen Titel-Farben)
GROUP_COLORS = {
    "Sport & Athlet:in":    ("#4a5563", "rgba(74,85,99,.13)"),
    "Material":             ("#4a5563", "rgba(74,85,99,.13)"),
    "Strukturen & Umfeld":  ("#4a5563", "rgba(74,85,99,.13)"),
    "Für Trainer:innen":    ("#4a5563", "rgba(74,85,99,.13)"),
}
def group_accent(g):
    return GROUP_COLORS.get(g, ("#7a828c", "rgba(122,130,140,.15)"))

def mission_url(s, lang):
    """Missions-Link einer Sportart, sprachspezifisch falls vorhanden
    (ftem_sports.json: "missions": {"fr": ...}); sonst deutsche Version."""
    return ((s.get("missions") or {}).get(lang)) or s.get("mission")

_ICONS = {
 "steps": '<path d="M3 20.5h4.5V16H12v-4.5h4.5V7"/><path d="M16.5 7l4-4"/><path d="M16 3h4.5v4.5"/>',
 "coachpt": '<circle cx="12" cy="12" r="8.2"/><circle cx="12" cy="12" r="3.2"/><path d="M12 3.8v2.4M12 17.8v2.4M3.8 12h2.4M17.8 12h2.4"/>',
 "dl": '<path d="M12 4v10.5M12 14.5l-4.5-4.5M12 14.5l4.5-4.5"/><path d="M4.5 16.5v2.5a1.5 1.5 0 0 0 1.5 1.5h12a1.5 1.5 0 0 0 1.5-1.5v-2.5"/>',
 "clock": '<circle cx="12" cy="12" r="9"/><path d="M12 7v5l3 2"/>',
 "calendar": '<rect x="4" y="5" width="16" height="15" rx="2"/><path d="M8 3v4M16 3v4M4 10h16"/>',
 "apple": '<path d="M12 8c1.4-2.2 5-1.8 5 1.6 0 3.6-2.4 8.4-5 8.4S7 13.2 7 9.6C7 6.2 10.6 5.8 12 8z"/><path d="M12 8c0-2 .9-3 2.2-3.4"/>',
 "moon": '<path d="M12 3a6.5 6.5 0 0 0 9 9 9 9 0 1 1-9-9z"/>',
 "mood": '<circle cx="12" cy="12" r="9"/><path d="M9 10h.01M15 10h.01M9 14.5c.9 1 2 1 3 1s2.1 0 3-1"/>',
 "activity": '<path d="M3 12h4l2.5 6 4-13 2.5 7H21"/>',
 "rom": '<path d="M12 19 5 12.5M12 19l7-6.5"/><path d="M5.5 10.5a9 9 0 0 1 13 0"/><path d="M5.5 10.5l.2-2.7M5.5 10.5l2.7.4M18.5 10.5l-.2-2.7M18.5 10.5l-2.7.4"/><circle cx="12" cy="19" r="1.4" fill="currentColor" stroke="none"/>',
 "barbell": '<path d="M2 12h2M20 12h2M4 9v6M20 9v6M7 7.5v9M17 7.5v9M7 12h10"/>',
 "bolt": '<path d="M13 3 4 14h6l-1 7 9-11h-6l1-7z"/>',
 "target": '<circle cx="12" cy="12" r="9"/><circle cx="12" cy="12" r="5"/><circle cx="12" cy="12" r="1.4" fill="currentColor" stroke="none"/>',
 "box": '<path d="M3 8l9-4 9 4-9 4-9-4z"/><path d="M3 8v8l9 4 9-4V8"/><path d="M12 12v8"/>',
 "trophy": '<path d="M8 4h8v5a4 4 0 0 1-8 0V4z"/><path d="M8 6H5.5a2 2 0 0 0 2.5 3M16 6h2.5a2 2 0 0 1-2.5 3"/><path d="M10 15h4M9 20h6M11 15l-1 5M13 15l1 5"/>',
 "flag": '<path d="M6 21V4M6 4h12l-2.5 4L18 12H6"/>',
 "carve": '<path d="M8.5 3c7.5 2.5-7.5 6.5 0 9s-7.5 6.5 0 9"/><path d="M17 4.5v6.5"/><path d="M17 4.5l4 1.5-4 1.6"/>',
 "slzigzag": '<path d="M6 4l12 4L6 12l12 4-12 4"/>',
 # Park & Pipe: Kicker mit Flugkurve, Rail, Halfpipe
 "ppjump": '<path d="M2 19h7l5-5"/><path d="M14 14c2-5.5 5-8 8-8" stroke-dasharray="2.5 2.2"/>',
 "pprail": '<path d="M3 12h18"/><path d="M6 12v7M18 12v7"/><path d="M4 8c4-3 12-3 16 0"/>',
 "pphalfpipe": '<path d="M3 5v5a9 9 0 0 0 18 0V5"/><path d="M1.5 5h3M19.5 5h3"/>',
 "skateboard": '<path d="M3 11c0 1.1.9 2 2 2h14a2 2 0 0 0 2-2"/><circle cx="7" cy="17" r="1.6"/><circle cx="17" cy="17" r="1.6"/><path d="M7 13v2.4M17 13v2.4"/>',
 "inlineskate": '<path d="M7 3h4v8l6 2.5V16H5V3z"/><circle cx="6.5" cy="19.5" r="1.5"/><circle cx="11" cy="19.5" r="1.5"/><circle cx="15.5" cy="19.5" r="1.5"/>',
 "gscurve": '<path d="M5 4c13 2 13 6.5 7 8s-6 6.5 7 8"/>',
 # Skicross/Boardercross: Startmaschine (45 Grad), Schwung um SX-Flaggen,
 # Wellen+Sprungelement, Linienwahl ums Tor (mehrere Linien)
 "sxstart": '<path d="M7 4h7"/><path d="M7 4v14"/><path d="M14 4l6 14"/><path d="M7 10H4v8"/>',
 "sxturn": '<path d="M18 3.5v5h5z"/><path d="M10 13v5h5z"/><path d="M16 2c-8 3-8 7 0 10s8 6 0 9"/>',
 "sxwaves": '<path d="M1 19c2-6.5 5-6.5 7 0"/><path d="M8 19c2-6.5 5-6.5 7 0"/><path d="M15 19l3.5-9.5L22 19"/>',
 "sxlines": '<path d="M15 3v6h7z"/><path d="M15 9v4"/><path d="M7 21c6-3 6.5-7.5 6-11"/><path d="M2 15c5-2 6-5 7-9" stroke-dasharray="2.8 2.4"/>',
 "speedarrow": '<path d="M6 5l13 11.5"/><path d="M19 16.5l-3.7-.2M19 16.5l-.2-3.7"/><path d="M4 11.5l3.6 3.2M3.5 16.2l2.7 2.4"/>',
 "funnel": '<path d="M4 5h16l-6.2 7v5.6l-3.6 2.4v-8L4 5z"/>',
 "podium": '<rect x="9" y="9" width="6" height="11"/><rect x="3" y="13" width="6" height="7"/><rect x="15" y="15" width="6" height="5"/><path d="M12 3v3M10.6 4.5h2.8"/>',
 "users": '<circle cx="9" cy="8" r="3"/><path d="M4 20c0-2.8 2.2-5 5-5s5 2.2 5 5"/><path d="M15 5.5a3 3 0 0 1 0 5M20 20c0-2-1.1-3.7-2.7-4.5"/>',
 "medical": '<path d="M9.5 3.5h5v6h6v5h-6v6h-5v-6h-6v-5h6z"/>',
 "list": '<path d="M8 6h12M8 12h12M8 18h12"/><circle cx="4" cy="6" r="1" fill="currentColor" stroke="none"/><circle cx="4" cy="12" r="1" fill="currentColor" stroke="none"/><circle cx="4" cy="18" r="1" fill="currentColor" stroke="none"/>',
}
_KEYMAP = [
 (("medizin","gesundheit"),"medical"),
 (("trainingsstund","entwicklungsfokus","trainings","stunden","umfang"),"clock"),
 (("makroplan","periodis","jahresplan","planung"),"calendar"),
 (("ernähr","ernaehr","nutrition"),"apple"),
 (("schlaf","regenerat","erholung","recovery"),"moon"),
 (("psyche","mental","kopf"),"mood"),
 (("ausdauer","kondition","kapazit"),"activity"),
 (("mobilit","beweglich","flexib"),"rom"),
 (("kraft","explosiv","power"),"barbell"),
 # Disziplin-spezifische Technik-&-Taktik-Themen VOR dem generischen carve-Icon
 # ("riesenslalom" vor "slalom" pruefen – der String enthaelt "slalom"!)
 (("jumps",),"ppjump"),
 (("rails",),"pprail"),
 (("halfpipe",),"pphalfpipe"),
 (("skate",),"skateboard"),
 (("inline",),"inlineskate"),
 (("riesenslalom",),"gscurve"),
 (("slalom",),"slzigzag"),
 # Skicross & Snowboard Cross ("cross start" trifft auch "Skicross Start" usw.);
 # "strategie" muss VOR dem generischen ("technik","taktik")-Eintrag stehen
 (("cross start","taktik start"),"sxstart"),
 (("cross schwung",),"sxturn"),
 (("elemente, gel",),"sxwaves"),
 (("strategie",),"sxlines"),
 (("sg/dh","speed (sg"),"speedarrow"),
 (("technik","taktik"),"carve"),
 (("schnellig","agilit","speed"),"bolt"),
 (("material","ausrüst","ausruest"),"box"),
 (("förderge","foerderge","gefäss","gefaess","kader","talentpool"),"trophy"),
 (("selekt",),"funnel"),
 (("förderstruktur","foerderstruktur","wettkampf","wettkämpf","wettkaempf","rennen"),"podium"),
 (("umfeld","eltern","schule","beruf","management","betreu"),"users"),
 (("ausbildungsweg",),"steps"),
 (("coachpoint",),"coachpt"),
 (("download",),"dl"),
]
def theme_icon(title):
    t = (title or "").lower()
    for keys, name in _KEYMAP:
        if any(k in t for k in keys):
            return '<svg viewBox="0 0 24 24" aria-hidden="true">'+_ICONS[name]+'</svg>'
    return '<svg viewBox="0 0 24 24" aria-hidden="true">'+_ICONS["list"]+'</svg>'

def theme_html(t, idx, stages, prefix, lang, ages, edit=False, group=None, alt=False):
    title = tr(t["title"], lang)
    bar, chip = group_accent(group)
    # cid-Basis: sportuebergreifende Themen bekommen eine sportunabhaengige
    # Kennung, damit EIN Override in allen betroffenen Sportarten wirkt.
    cidb = ("shared|"+t["_sh"]) if t.get("_sh") else (prefix+"|"+str(idx))
    if edit and t.get("_sh") and prefix != "shared-adm":
        # Im Admin erscheint das Thema nur im zentralen Bereich (keine
        # doppelten cids im DOM - sonst Geister-"ungespeichert"-Anzeigen).
        return ('<details class="theme edit shref" id="'+prefix+'-t'+str(idx)+'" style="border-left-color:'+bar+'">'
                '<summary><span class="ticon" style="color:'+bar+';background:'+chip+'">'+theme_icon(t["title"])+'</span>'
                '<span class="tt">'+esc(title)+' <span class="adm-tag">sportartübergreifend</span></span>'
                '<span class="tchev"></span></summary>'
                '<div class="adm-home"><p class="adm-shnote">Dieser Abschnitt gilt für mehrere Sportarten und wird zentral bearbeitet: '
                'oben bei der Sportart «Sportartübergreifend» auswählen. Änderungen dort wirken hier automatisch.</p></div></details>')
    # header row ("nohead": true im Thema -> keine F1-M-Kacheln, z.B. Trainer-Themen
    # mit einer durchgehenden Zelle ohne Stufenbezug)
    th = '<div class="r head"><div class="rl corner"></div>'
    for si,s in enumerate(stages):
        age = ages.get(s,"")
        th += '<div class="c hd ph-'+ph(s)+'" data-idx="'+str(si)+'" title="'+esc(tr("Spalte hervorheben", lang))+'"><span class="st">'+FULL[s]+'</span>'+('<span class="stf">'+age+'</span>' if age else '')+'</div>'
    th += '</div>'
    if t.get("nohead"):
        th = ''
    body = ""
    for ri, r in enumerate(t["rows"]):
        lbl = tr(r["label"], lang) or ""
        # data-rid: Zeilen-Kennung fuer Spalten-Layouts aus dem Admin ("lay|<rid>")
        body += '<div class="r" data-rid="'+esc(cidb+"|"+str(ri))+'">'
        # Mehrzeilige Beschriftung: 1. Zeile = Name, weitere Zeilen klein darunter (z.B. Phasen)
        if lbl and "\n" in lbl:
            _l = [x.strip() for x in lbl.split("\n") if x.strip()]
            body += '<div class="rl rlm"><span>'+esc(_l[0])+'</span> <span class="rlsub">'+'<br>'.join(esc(x) for x in _l[1:])+'</span></div>'
        else:
            body += '<div class="rl">'+esc(lbl)+'</div>' if lbl else '<div class="rl nolbl"></div>'
        # render segs with spans; we lay out as 10 cells using grid-column span
        # Gleiche benachbarte Zellen werden ueber Phasen hinweg zu einem Block verbunden
        # (nicht nur innerhalb F/T/E/M) – so entsteht bei identischem Inhalt eine Spalte.
        for si, seg in enumerate(merge_same_segs(r["segs"])):
            span = seg["to"] - seg["from"] + 1
            cls = "ph-"+ph(stages[seg["from"]])
            # Phasenuebergreifende Zellen: Farbverlauf ueber die enthaltenen Phasen
            phs = set(ph(stages[i]) for i in range(seg["from"], seg["to"]+1))
            grad = ""
            if len(phs) > 1:
                cls = "ph-multi"
                PHR = [("foundation",0,2,"--phf"),("talent",3,6,"--pht"),("elite",7,8,"--phe"),("mastery",9,9,"--phm")]
                a, b = seg["from"], seg["to"]; w = float(b - a + 1)
                stops = []
                for _nm, s0, s1, var in PHR:
                    if s1 < a or s0 > b: continue
                    cen = ((max(s0, a) + min(s1, b)) / 2.0 - a + 0.5) / w * 100.0
                    stops.append("var("+var+") %.0f%%" % cen)
                grad = "--mg:linear-gradient(90deg,"+",".join(stops)+");"
            cid = cidb+"|"+str(ri)+"|"+str(si)
            more = '' if edit else '<button class="more" hidden>'+esc(tr("mehr ▾", lang))+'</button>'
            body += '<div class="c cell '+cls+'" data-k="'+str(si)+'" data-from="'+str(seg["from"])+'" data-to="'+str(seg["to"])+'" style="'+grad+'grid-column: span '+str(span)+'"><div class="cwrap">'+render_cell(seg, lang, cid, edit)+'</div>'+more+'</div>'
        body += '</div>'
    opn = ''  # auch im Bearbeitungsmodus eingeklappt starten (schnelleres Navigieren)
    if edit:
        # Titel des Abschnitts im Admin als eigenes Feld (cid: sport|ti|title)
        _tag = ('<span class="adm-tag adm-shtag">'+esc(t["_shlbl"])+'</span>') if t.get("_shlbl") else ''
        tt_span = '<span class="tt">'+esc(title)+_tag+'</span>'
        _who = ('<div class="adm-shwho">gilt für: '+esc(t["_shwho"])+'</div>') if t.get("_shwho") else ''
        tfield = ('<div class="adm-home adm-title">'+_who
                  + _adm_field("Titel des Abschnitts", cidb+"|title", t["title"])
                  + _adm_field("Bemerkung zum Abschnitt", cidb+"|note", t.get("note") or "",
                               "optional – erscheint auf der Seite nur, wenn etwas eingetragen ist")
                  + '</div>')
    else:
        tt_span = ('<span class="tt ovr-txt" data-cid="'+cidb+'|title" data-bh="'+fnv36(t["title"] or "")+'">'+esc(title)+'</span>')
        # Bemerkung zum Abschnitt (optional): Kasten unter dem Titel, nur sichtbar
        # wenn Text vorhanden (aus den Daten oder per Admin). Standard: am Computer
        # offen, am Handy zu (siehe tnoteInit im Frontend).
        _nt = t.get("note") or ""
        tt_span += '<span class="tni" title="'+esc(tr("Bemerkung", lang))+'"'+('' if _nt.strip() else ' hidden')+'>ⓘ</span>'
        tfield = ('<details class="tnote"'+('' if _nt.strip() else ' hidden')+'><summary><span class="tn-i">ⓘ</span>'
                  '<span class="tn-l">'+esc(tr("Bemerkung", lang))+'</span><span class="tn-c"></span></summary>'
                  '<div class="tn-tx ovr-txt" data-cid="'+cidb+'|note" data-bh="'+fnv36(_nt)+'">'
                  + esc(tr(_nt, lang)).replace("\n", "<br>") + '</div></details>')
    return ('<details class="theme'+(' edit' if edit else '')+(' alt' if alt else '')+(' nohd' if t.get("nohead") else '')+'"'+opn+' id="'+prefix+'-t'+str(idx)+'" data-title="'+esc(title.lower())+'" data-k="'+esc(t["title"] or "")+'" style="border-left-color:'+bar+'">'
            '<summary><span class="ticon" style="color:'+bar+';background:'+chip+'">'+theme_icon(t["title"])+'</span>'
            + tt_span + '<span class="tchev"></span></summary>'
            + tfield +
            '<div class="scroller"><div class="grid">'+th+body+'</div></div></details>')

# Startseiten-Popups: optional zusammengefasste Stufen pro Sportart
# (data["home"]["groups"] = [["F1","F2","F3"],["T1","T2"],...]). Eine Gruppe
# = EINE Box mit Titel "F1–F3"; Inhalt + Admin-Feld laufen ueber die erste Stufe.
def home_units(hm, stages):
    # Gruppen duerfen ueber eine Phase hinausgehen (z.B. E1–M): sie erscheinen
    # dann in jedem betroffenen Popup mit demselben Inhalt (erste Stufe).
    groups = [g for g in ((hm or {}).get("groups") or []) if g and any(s in stages for s in g)]
    out, done = [], set()
    for st in stages:
        if st in done: continue
        g = next((g for g in groups if st in g), None)
        if g:
            out.append((g[0]+"–"+g[-1], list(g))); done.update(g)
        else:
            out.append((st, [st])); done.add(st)
    return out

def merge_same_segs(segs):
    """Benachbarte Segmente mit identischem Inhalt (Text + Links) zu einem Block
    zusammenfassen – auch ueber Phasengrenzen (F/T/E/M) hinweg."""
    out = []
    for s in segs:
        if out:
            p = out[-1]
            same_v = (p.get("v") or "").strip() == (s.get("v") or "").strip()
            pl = [(l.get("href"), l.get("text")) for l in (p.get("l") or [])]
            sl = [(l.get("href"), l.get("text")) for l in (s.get("l") or [])]
            if same_v and pl == sl:
                out[-1] = {"v": p.get("v"), "from": p["from"], "to": s["to"], "l": p.get("l") or []}
                continue
        out.append(dict(s))
    return out

def build_sections(d, prefix, lang, edit=False):
    # "removed": true = Thema entfernt, bleibt aber als Platzhalter in der Liste,
    # damit die Positionen (cids "<sport>|<index>|...") der folgenden Themen und
    # damit alle Admin-Texte gueltig bleiben.
    themes = [t if not t.get("removed") else None for t in d["themes"]]
    stages = d["stages"]
    ages = {k: v for k, v in (d.get("ages") or AGE).items() if v}
    seen = list(dict.fromkeys(t["group"] for t in themes if t))
    order = [g for g in GROUP_ORDER if g in seen] + [g for g in seen if g not in GROUP_ORDER]
    sections=""
    for g in order:
        # "sort" (optional): Anzeigeposition, ohne den Index (cid) zu aendern -
        # so koennen neue Themen hinten angehaengt und trotzdem z.B. nach
        # "Schlaf" angezeigt werden (bestehende Admin-Texte bleiben gueltig).
        items=sorted([(i,t) for i,t in enumerate(themes) if t and t["group"]==g], key=lambda x: x[1].get("sort", x[0]))
        if not items: continue
        gbar, gchip = group_accent(g)
        sections += '<h2 class="grp" style="--gc:'+gbar+'">'+esc(tr(g, lang))+'</h2>'
        for k2,(i,t) in enumerate(items):
            # Zebra startet pro Bereich neu; einzelne Themen bleiben weiss (Kontrast)
            sections += theme_html(t,i,stages,prefix,lang,ages,edit,g, alt=(len(items)>1 and k2%2==1))
    jump = "".join('<option value="'+prefix+'-t'+str(i)+'">'+esc(tr(t["title"], lang))+'</option>' for i,t in sorted([(i,t) for i,t in enumerate(themes) if t], key=lambda x: x[1].get("sort", x[0])))
    return sections, jump

# --- Sportartuebergreifende Themenbloecke -----------------------------------
# ftem_shared.json enthaelt zentral gepflegte Themen (id, title, group, rows,
# sports). In den Sport-Dateien steht an der jeweiligen Position nur noch ein
# Verweis {"shared": "<id>"}. Beim Laden wird er aufgeloest; das Thema erhaelt
# _sh=<id>, wodurch seine cids sportunabhaengig werden ("shared|<id>|...") und
# eine Admin-Korrektur automatisch in allen betroffenen Sportarten wirkt.
SHARED_BLOCKS = {}
_shp = os.path.join(BASE, "ftem_shared.json")
if os.path.exists(_shp):
    SHARED_BLOCKS = {b["id"]: b for b in json.load(open(_shp, encoding="utf-8"))["blocks"]}

def _resolve_shared(d):
    if not d:
        return d
    out = []
    for t in d.get("themes", []):
        if "shared" in t:
            b = SHARED_BLOCKS.get(t["shared"])
            if b:
                nt = {"title": b["title"], "group": b["group"],
                      "rows": b["rows"], "_sh": b["id"]}
                if b.get("note"): nt["note"] = b["note"]
                if "sort" in t: nt["sort"] = t["sort"]
                out.append(nt)
            # unbekannte Referenz: Thema still weglassen (statt Absturz)
        else:
            out.append(t)
    d["themes"] = out
    return d

def sport_data(sport):
    f = sport.get("file") or ("ftem_data_"+sport["id"]+".json")
    path = os.path.join(BASE, f)
    if os.path.exists(path):
        return _resolve_shared(json.load(open(path, encoding="utf-8")))
    return None

datestr = datetime.date.today().strftime("%d.%m.%Y")

def footer(lang):
    return ('<footer>'+esc(tr("Quelle:", lang))+' <a href="https://my.ftem.swiss-ski.ch" target="_blank" rel="noopener">my.ftem.swiss-ski.ch</a> · '
            +esc(tr("aufbereitet am", lang))+' '+datestr+'</footer>')

def lang_switch(active):
    out = '<div class="langsw">'
    for l in LANGS:
        cls = ' class="active"' if l == active else ''
        out += '<a'+cls+' data-f="'+FILES[l]+'" href="'+FILES[l]+'">'+l.upper()+'</a>'
    return out + '</div>'

CLOSE_W = {"de": "schliessen", "fr": "fermer", "it": "chiudi", "en": "close"}

def theme_toggle(lang="de"):
    tt = {"de": "Hell / Dunkel", "fr": "Clair / Sombre", "it": "Chiaro / Scuro", "en": "Light / Dark"}[lang]
    ta = {"de": "Hell/Dunkel umschalten", "fr": "Basculer clair/sombre", "it": "Commuta chiaro/scuro", "en": "Toggle light/dark"}[lang]
    return ('<button class="themebtn" type="button" onclick="toggleTheme()" '
            'title="'+esc(tt)+'" aria-label="'+esc(ta)+'">'
            '<svg class="ic-moon" viewBox="0 0 24 24" aria-hidden="true"><path d="M21 12.8A9 9 0 1 1 11.2 3a7 7 0 0 0 9.8 9.8z"/></svg>'
            '<svg class="ic-sun" viewBox="0 0 24 24" aria-hidden="true"><circle cx="12" cy="12" r="4"/>'
            '<path d="M12 2v2M12 20v2M4.9 4.9l1.4 1.4M17.7 17.7l1.4 1.4M2 12h2M20 12h2M4.9 19.1l1.4-1.4M17.7 6.3l1.4-1.4"/></svg>'
            '</button>')

def stage_bar(stages, lang):
    btns = "".join('<button class="sb ph-'+ph(s)+'" data-si="'+str(i)+'" aria-pressed="false" '
                   'title="'+esc(FULL.get(s,s))+'">'+esc(s)+'</button>' for i, s in enumerate(stages))
    return ('<div class="stagebar" role="group" aria-label="'+esc(tr("Stufe hervorheben", lang))+'">'+btns+'</div>')

FILTER_LBL = {"de": "Filter", "fr": "Filtre", "it": "Filtro", "en": "Filter"}

def sport_section(sport, d, lang, edit=False):
    sid = sport["id"]; name = tr(sport["name"], lang)
    if edit and d is not None:
        sections, _ = build_sections(d, sid, lang, edit=True)
        return ('<section class="sport" data-sport="'+sid+'" hidden><div class="wrap">'
                + home_edit_html(sport, d) + sections + '</div></section>')
    aw = esc(tr("Athlet:innen-Weg", lang))
    back = ('<a class="back" href="#" title="'+esc(BACK_TITLE[lang])+'" aria-label="'+esc(BACK_TITLE[lang])+'">'
            '<svg viewBox="0 0 24 24" aria-hidden="true"><path d="M15 5l-7 7 7 7"/></svg></a>')
    if sport.get("icon"):
        back += '<img class="sicon" src="'+esc(sport["icon"])+'" alt="'+esc(name)+'" width="32" height="32" decoding="async">'
    # Sportarten-Wechsel direkt im Titel (Dropdown statt fixer Ueberschrift)
    sport_opts = "".join('<option value="'+x["id"]+'"'+(' selected' if x["id"] == sid else '')+'>'
                         + esc(tr(x["name"], lang)) + '</option>' for x in SPORTS)
    _chg = {"de": "Sportart wechseln", "fr": "Changer de sport", "it": "Cambia sport", "en": "Change sport"}[lang]
    title_sel = '<select class="sportsel2" aria-label="'+esc(_chg)+'">'+sport_opts+'</select>'
    if d is None:
        return ('<section class="sport" data-sport="'+sid+'" hidden>'
            '<header class="top"><div class="ht-l">'+back+title_sel+'</div>'
            '<div class="ht-r">'+lang_switch(lang)+theme_toggle(lang)+'</div></header>'
            '<div class="wrap"><div class="placeholder">'
            '<div class="big">'+esc(name)+'</div>'
            +PLACE[lang].format(name=esc(name), file='ftem_data_'+esc(sid)+'.json')+
            '</div></div></section>')
    sections, jump_opts = build_sections(d, sid, lang)
    n_themes = len([t for t in d["themes"] if not t.get("removed")])
    return ('<section class="sport" data-sport="'+sid+'" hidden>'
        '<header class="top"><div class="ht-l">'+back+title_sel+'</div>'
        '<div class="ht-c"><div class="qbox">'
        '<svg class="qic" viewBox="0 0 24 24" aria-hidden="true"><circle cx="11" cy="11" r="7"/><path d="M20.5 20.5l-3.6-3.6"/></svg>'
        '<input class="q" type="search" placeholder="'+esc(SEARCH_PH[lang])+'" aria-label="'+esc(SEARCH_PH[lang])+'">'
        '<span class="hits"></span>'
        '<button class="qx" type="button" hidden title="'+esc(CLEAR_LBL[lang])+'" aria-label="'+esc(CLEAR_LBL[lang])+'">&times;</button>'
        '</div></div>'
        '<div class="ht-r"><button class="fltbtn" type="button" title="'+esc(FILTER_LBL[lang])+'">'
        '<svg viewBox="0 0 24 24" aria-hidden="true"><path d="M4 6h16M7 12h10M10 18h4"/></svg>'
        '<span class="flt-word">'+esc(FILTER_LBL[lang])+'</span><span class="fltn" hidden>0</span></button>'
        '<button class="toggleall" type="button" title="'+esc(EXPAND_ALL[lang])+'" aria-label="'+esc(EXPAND_ALL[lang])+'" data-open="'+esc(EXPAND_ALL[lang])+'" data-close="'+esc(COLLAPSE_ALL[lang])+'"><svg viewBox="0 0 24 24" aria-hidden="true"><path d="M7 13l5 5 5-5"/><path d="M7 6l5 5 5-5"/></svg></button>'
        '<button class="pdf" title="'+esc(tr("Drucken / als PDF speichern", lang))+'" aria-label="'+esc(tr("Drucken / als PDF speichern", lang))+'"><svg viewBox="0 0 24 24" aria-hidden="true"><path d="M6 9V3h12v6"/><path d="M6 18H4a2 2 0 0 1-2-2v-4a2 2 0 0 1 2-2h16a2 2 0 0 1 2 2v4a2 2 0 0 1-2 2h-2"/><rect x="6" y="14" width="12" height="7" rx="1"/><circle cx="17.5" cy="12" r="1" fill="currentColor" stroke="none"/></svg></button>'
        '<span class="hdiv" aria-hidden="true"></span>'
        +lang_switch(lang)+theme_toggle(lang)+'</div></header>'
        '<div class="wrap">'
        +sections
        # Praesentationsmodus nur noch ueber den ⛶-Knopf auf der Startseite
        +'</div>'
        +stage_bar(d["stages"], lang)+'</section>')

# --- Startseite (Sportart-Auswahl) -----------------------------------------
# Positionen der Sternbild-Knoten (x%, y%) auf der Hero-Flaeche
# Entlang der Bergsilhouette von hero.jpg: unten links im Vorgelaende startend,
# ueber den linken Grat zum Gipfelbereich, rechts wieder abfallend.
# Strenges Zickzack (Gipfel/Tal im Wechsel): so laufen die Linien immer VON der
# Beschriftung weg und keine Schrift kreuzt eine Linie.
# Kammlinie des Hero-Fotos (automatisch + manuell nachgezeichnet), Koordinaten in Bildpixeln (1896x986)
RIDGE_PATH = "M0,986 L0,563.6 L0,563.6 L8,564.9 L21,569.6 L28,569.9 L39,567.0 L65,556.2 L80,554.8 L94,557.6 L119,565.6 L161,583.3 L200,586.5 L234,591.7 L244,591.6 L253,589.6 L276,578.9 L313,552.0 L394,466.3 L410,452.1 L432,437.7 L440,428.7 L451,423.4 L476,414.9 L505,400.6 L519,390.1 L542,367.7 L558,355.6 L573,340.9 L578,340.9 L599,347.4 L611,344.9 L623,345.6 L635,342.9 L653,335.7 L662,328.0 L666,327.4 L678,330.0 L707,340.0 L749,356.4 L768,358.9 L773,358.2 L780,354.6 L791,351.6 L813,342.9 L824,343.5 L838,339.4 L854,342.0 L870,340.5 L878,338.0 L886,338.6 L896,334.8 L917,321.4 L924,316.4 L930,309.8 L936,309.0 L949,297.1 L967,285.2 L983,269.6 L997,253.8 L1014,230.1 L1018,227.3 L1026,225.8 L1034,230.4 L1039,229.9 L1047,237.4 L1069,249.2 L1080,261.8 L1090,277.0 L1102,284.5 L1113,302.4 L1120,307.7 L1127,317.3 L1133,320.8 L1141,323.3 L1149,331.3 L1168,341.2 L1176,341.9 L1184,345.0 L1197,355.2 L1208,360.6 L1216,370.5 L1230,373.8 L1238,378.3 L1246,377.3 L1255,380.7 L1262,384.5 L1269,391.4 L1276,393.0 L1289,400.7 L1299,408.8 L1307,413.1 L1311,413.6 L1325,427.9 L1333,433.5 L1339,435.3 L1345,445.1 L1351,451.2 L1360,464.2 L1387,473.7 L1423,477.4 L1437,474.9 L1457,474.0 L1465,468.2 L1480,461.4 L1488,455.6 L1498,450.4 L1502,450.6 L1508,453.9 L1516,454.7 L1528,451.9 L1542,440.7 L1552,435.4 L1566,420.4 L1572,417.7 L1579,409.0 L1589,406.6 L1600,412.6 L1607,411.4 L1613,414.3 L1628,414.8 L1632,412.1 L1639,402.4 L1646,399.7 L1677,412.5 L1684,418.5 L1693,430.5 L1723,452.1 L1735,455.0 L1749,456.3 L1766,463.9 L1780,472.3 L1792,476.1 L1807,474.9 L1820,471.1 L1840,460.4 L1858,454.6 L1879,438.2 L1895,432.0 L1896,432.0 L1896,986 Z"

# Himmel-Flaeche = Inverse der Bergsilhouette (gleiche Kammlinie, oben geschlossen).
# Dient als ClipPath fuer die Blau-Toenung des Himmels (freundlicherer Look).
SKY_PATH = "M0,0 " + RIDGE_PATH[len("M0,986 "):].rsplit("L1896,986", 1)[0] + "L1896,0 Z"

CONS_POS = [(6,74),(12.5,50),(19,71),(25.5,36),(32,64),(39,48),(47,72),(55,41),(63,67),(71,44),(80,70),(90,46)]
# durchgehende Linien (Sport-Indizes): Nordisch-Gruppe, Cross-Gruppe, Park&Pipe-Gruppe
# 0 ski-alpin,1 langlauf,2 biathlon,3 skispringen,4 nord.komb,5 skicross,
# 6 freeski-pp,7 sb-alpin,8 sb-cross,9 sb-pp,10 aerials,11 moguls
CONS_LINKS = [(1,2),(2,3),(3,4),(5,8),(8,7),(6,9),(10,11)]

# --- Newsbox -----------------------------------------------------------------
# Neue Meldung? Einfach oben in diese Liste einen Block einfuegen (neueste zuerst).
#   "title"   : Ueberschrift
#   "date"    : Datum der Meldung (frei, z. B. "Juli 2026" oder "03.08.2026")
#   "body"    : Liste von Absaetzen (Text)
#   "bullets" : optionale Liste von Aufzaehlungspunkten
#   "url"     : Link -> wird als "Link"-Button gezeigt (leer lassen = kein Button)
#   "sports"  : optional - nur bei diesen Sportarten zeigen (Auswahl auf der Startseite)
NEWS = [
    {
        "title": "Snowboard & Ski Freestyle Days – Gemeinsam die Zukunft des Freestyle-Sports gestalten",
        "date": "November 2026",
        "body": ["Rund 100 Trainerinnen und Trainer sowie Funktionärinnen und Funktionäre aus der Freestyle-Community trafen sich vom 20. bis 22. November in St. Moritz zu Weiterbildung, Austausch und Networking."],
        "bullets": ["Fortbildung in Theorie und Praxis: Athletik und Leistungstests, ADHS im Spitzensport sowie disziplinenspezifische Workshops auf und neben dem Schnee",
                    "Strukturforum: Weltstandanalyse, Athletik und FTEM, mit Fokus auf die Nachwuchsförderung"],
        "url": "https://www.swiss-ski.ch/snowboard/news/news/snowboard-ski-freestyle-days-gemeinsam-die-zukunft-des-freestyle-sports-gestalten",
        # Artikel gibt es nur auf DE und FR (IT/EN fallen auf DE zurueck)
        "url_lang": {"fr": "https://www.swiss-ski.ch/fr/snowboard/news/news/snowboard-ski-freestyle-days-faconnons-ensemble-lavenir-des-sports-freestyle"},
    },
    {
        "title": "Schneesportforum: Mit dem Lasergewehr am Fusse des Matterhorns",
        "date": "November 2026",
        "body": ["Rund 30 Langlauf-Expertinnen und -Experten von J+S und Swiss Snowsports trafen sich in Zermatt zum Fokusthema «Konzentration»."],
        "bullets": ["Aufmerksamkeitsformen und gezielte Lenkung der Konzentration",
                    "Workshop «Biathlon mit dem Lasergewehr» mit Selina Gasparin und Aurel Dittli: Übungen für Verein und Schule, die Konzentration, Koordination und Motivation fördern"],
        "url": "https://www.swiss-ski.ch/newsroom/news/schneesportforum-mit-dem-lasergewehr-am-fusse-des-matterhorns-1",
    },
    {
        "title": "News Schneesport 26/27",
        "date": "Oktober 2026",
        "body": ["Die Schneesportnews 26/27 von Jugend+Sport sind online! Alle Neuigkeiten in folgenden Bereichen:"],
        "bullets": ["Swiss Snowsports: Kurse, SnowHow & neue Swiss Snow League",
                    "Swiss-Ski: J+S- & esa-News, neue Ausbildungsstruktur ab 2027",
                    "Disziplinen-News: Ski | Snowboard | Langlauf | Telemark | Disabled"],
        "url": "https://tool.jugendundsport.ch/modules/6a96ec7cb6267c1c550aa6f3?preview=&lang=de",
        # J+S-Modul gibt es auf DE/FR/IT (EN faellt auf DE zurueck)
        "url_lang": {
            "fr": "https://tool.jugendundsport.ch/modules/6a96ec7cb6267c1c550aa6f3?preview=&lang=fr",
            "it": "https://tool.jugendundsport.ch/modules/6a96ec7cb6267c1c550aa6f3?preview=&lang=it",
        },
    },
    {
        "title": "Swiss-Ski Ausbildungsnews Oktober 26",
        "date": "Oktober 2026",
        "body": ["Verschiedene News in folgenden Bereichen:"],
        "bullets": ["Gut zu wissen",
                    "Kurse: Ski Alpin | Langlauf | Biathlon | Ski Freestyle / Snowboard | Skispringen | Tourenwesen"],
        "url": "https://www.swiss-ski.ch/ueber-swiss-ski/ausbildung/ausbildungsnews/",
        "foot": "Im Archiv auf der verlinkten Webseite findest du alle bereits verschickten Newsletter.",
    },
]

# Einleitungssatz der schwarzen Fusszeile (im Admin editierbar: cid "start|footintro")
FOOT_INTRO = {"de": "Sportartübergreifende Grundlagen:",
              "fr": "Bases transversales :",
              "it": "Basi trasversali:",
              "en": "Cross-sport foundations:"}

def news_html(lang):
    if not NEWS:
        return ""
    heading = {"de":"News","fr":"Actualités","it":"Notizie","en":"News"}.get(lang, "News")
    upd = {"de":"Aktualisiert am ","fr":"Mis à jour le ","it":"Aggiornato il ","en":"Updated on "}.get(lang, "Aktualisiert am ")
    cards = ""
    for i, it in enumerate(NEWS):
        # Texte tragen data-cid -> im Admin-Bereich editierbar (Links/Struktur nicht)
        body = "".join('<p>'+esc(tr(p, lang))+'</p>' for p in it.get("body", []))
        if it.get("bullets"):
            body += '<ul>'+"".join('<li>'+esc(tr(b, lang))+'</li>' for b in it["bullets"])+'</ul>'
        if it.get("foot"):
            body += '<p>'+esc(tr(it["foot"], lang))+'</p>'
        _urls = (' data-urls=\''+json.dumps(it["urls"], ensure_ascii=False)+'\'') if it.get("urls") else ''
        # Sprachversion des Links, falls vorhanden (url_lang: {fr/it/en: ...})
        _u = it.get("url_lang", {}).get(lang) or it.get("url")
        link = ('<a class="news-link" href="'+esc(_u)+'"'+_urls+' target="_blank" rel="noopener">Link ↗</a>') if _u else ''
        date = ('<span class="news-date">'+esc(tr(it["date"], lang))+'</span>') if it.get("date") else ''
        new_badge = '<span class="news-new">NEU</span>' if i == 0 else ''
        _sp = (' data-sports="'+" ".join(it["sports"])+'"') if it.get("sports") else ''
        cards += ('<article class="news-card"'+_sp+'><div class="news-meta">'+date+new_badge+'</div>'
                  '<h3>'+esc(tr(it["title"], lang))+'</h3>'
                  '<div class="news-body">'+body+'</div>'+link+'</article>')
    return ('<section class="news"><h2 class="news-h">'+esc(heading)+'</h2>'
            '<div class="news-upd">'+esc(upd)+datestr+'</div>'
            '<div class="news-grid">'+cards+'</div></section>')

INSTALL_HINT = {
 "de": {"title": "Als App aufs Handy legen",
        "body": "Diese Seite lässt sich wie eine App speichern – ohne Download.<br>"
                "<b>iPhone (Safari):</b> «Teilen» <span class=\"ai-i\">&#8593;</span> → «Zum Home-Bildschirm».<br>"
                "<b>Android (Chrome):</b> Menü ⋮ → «App installieren».<br>"
                "<span class=\"ai-note\">Hinweis Samsung-Browser: Beim Installieren kann eine Play-Protect-Warnung erscheinen – sie stammt vom Samsung-Browser selbst. Einfach in Chrome installieren oder mit «OK / Trotzdem installieren» bestätigen.</span>"},
 "fr": {"title": "Ajouter comme app",
        "body": "Cette page s'enregistre comme une app – sans téléchargement.<br>"
                "<b>iPhone (Safari) :</b> « Partager » <span class=\"ai-i\">&#8593;</span> → « Sur l'écran d'accueil ».<br>"
                "<b>Android (Chrome) :</b> menu ⋮ → « Installer l'application ».<br>"
                "<span class=\"ai-note\">Navigateur Samsung : un avertissement Play Protect peut apparaître – il vient du navigateur Samsung lui-même. Installez via Chrome ou confirmez avec « OK / Installer quand même ».</span>"},
 "en": {"title": "Add as an app",
        "body": "This page can be saved like an app – no download needed.<br>"
                "<b>iPhone (Safari):</b> \u201cShare\u201d <span class=\"ai-i\">&#8593;</span> \u2192 \u201cAdd to Home Screen\u201d.<br>"
                "<b>Android (Chrome):</b> menu \u22ee \u2192 \u201cInstall app\u201d.<br>"
                "<span class=\"ai-note\">Samsung browser: a Play Protect warning may appear – it comes from the Samsung browser itself. Install via Chrome or confirm with \u201cOK / Install anyway\u201d.</span>"},
 "it": {"title": "Aggiungi come app",
        "body": "Questa pagina si salva come un'app – senza download.<br>"
                "<b>iPhone (Safari):</b> « Condividi » <span class=\"ai-i\">&#8593;</span> → « Aggiungi a Home ».<br>"
                "<b>Android (Chrome):</b> menu ⋮ → « Installa app ».<br>"
                "<span class=\"ai-note\">Browser Samsung: può apparire un avviso Play Protect – proviene dal browser Samsung stesso. Installa tramite Chrome o conferma con « OK / Installa comunque ».</span>"},
}

# --- App-Update-Hinweis (Banner in der installierten iPhone/iPad-App) --------
# Hintergrund: Inhalte aktualisieren sich in der App automatisch bei jedem
# Oeffnen. Nur die "Huelle" (Icon, Name, Splash, Vollbild-Verhalten) wird bei
# der Installation eingefroren. Android erneuert die Huelle von selbst,
# iOS nicht - dort hilft nur Loeschen + neu Hinzufuegen.
#
# SHELL_V   = aktuelle Huellen-Generation. Bei jeder Aenderung an
#             manifest.webmanifest / Icons / Apple-Metas, die eine
#             Neuinstallation braucht, um 1 erhoehen.
# NEED_SHELL = 0  -> Banner AUS (Normalzustand).
#            = SHELL_V setzen (im selben Deploy wie das grosse Paket), damit
#              bestehende Installationen mit aelterer Huelle den Hinweis sehen.
#
# Funktionsweise: Beim ersten Oeffnen merkt sich die App ihre Huellen-
# Generation (localStorage 'ftem-shellv'). Loescht man die App auf iOS,
# loescht iOS diesen Speicher mit -> nach der Neuinstallation wird die neue
# Generation vermerkt und das Banner verschwindet von selbst.
SHELL_V = 2
NEED_SHELL = 0

APP_UPDATE = {
 "de": {"t": "Neue App-Version verfügbar",
        "b": "Bitte die App einmal vom Home-Bildschirm löschen und die Seite in Safari über «Teilen → Zum Home-Bildschirm» neu hinzufügen. Es geht nichts verloren."},
 "fr": {"t": "Nouvelle version de l'app disponible",
        "b": "Supprime l'app de l'écran d'accueil, puis rajoute la page depuis Safari via « Partager → Sur l'écran d'accueil ». Rien ne se perd."},
 "it": {"t": "Nuova versione dell'app disponibile",
        "b": "Elimina l'app dalla schermata Home e aggiungi di nuovo la pagina da Safari tramite « Condividi → Aggiungi a Home ». Non si perde nulla."},
 "en": {"t": "New app version available",
        "b": "Please remove the app from your home screen once and re-add the page from Safari via “Share → Add to Home Screen”. Nothing is lost."},
}

def install_hint(lang):
    t = INSTALL_HINT.get(lang, INSTALL_HINT["de"])
    return ('<div class="appinstall">'
            '<img class="ai-icon" src="assets/icon-192.png" width="60" height="60" '
            'alt="FTEM App-Icon" decoding="async">'
            '<div class="ai-txt"><div class="ai-h">'+esc(t["title"])+'</div>'
            '<p>'+t["body"]+'</p></div></div>')

def home_html(datamap, lang):
    n = len(SPORTS)
    nodes = ""
    two_line = {"freeski-park-pipe","snowboard-alpin","snowboard-cross","snowboard-park-pipe","nordische-kombination"}
    for i, s in enumerate(SPORTS):
        name = tr(s["name"], lang)
        label = esc(name).replace(" ", "<br>", 1) if s["id"] in two_line else esc(name)
        x, y = CONS_POS[i % len(CONS_POS)]
        icon = s.get("icon")
        ticon = None
        if icon:
            cand = "assets/sporticons/" + os.path.splitext(os.path.basename(icon))[0] + ".png"
            if os.path.exists(cand):
                ticon = cand
        img_tag = ('<img class="nicon" src="'+esc(ticon)+'" alt="" width="200" height="200" loading="lazy" decoding="async">') if ticon else ''
        hover = '<span class="nhover">'+img_tag+'<span class="nname">'+label+'</span></span>'
        # "Gipfel"-Punkt (hoeher als beide Nachbarn) -> Text/Popup oben, sonst unten
        neigh = ([CONS_POS[i-1][1]] if i > 0 else []) + ([CONS_POS[i+1][1]] if i+1 < n else [])
        up = bool(neigh) and y < min(neigh)
        # Klick-Popup: Wahl zwischen Athlet:innen-Weg (intern) und Mission Swiss-Ski (FTEM-Tool)
        mission = mission_url(s, lang)
        pop = ('<span class="npop">'
               '<a href="#'+s["id"]+'">'+esc(tr("Athlet:innen-Weg", lang))+'</a>'
               + (('<a class="np-mission" href="'+esc(mission)+'" data-title="'+esc(name)+' – Mission Swiss-Ski">Mission Swiss-Ski</a>') if mission else '')
               + '</span>')
        edge = ' edge-l' if x <= 24 else (' edge-r' if x >= 76 else '')
        nodes += ('<div class="node'+(' up' if up else '')+edge+'" tabindex="0" role="button" '
                  'aria-haspopup="true" data-sport="'+s["id"]+'" '
                  'style="left:'+str(x)+'%;top:'+str(y)+'%;--d:'+str(i*150)+'ms">'
                  + hover +
                  '<span class="dot"></span>'
                  '<span class="nlabel">'+label+'</span>'+pop+'</div>')
    chain = " ".join(str(CONS_POS[i][0])+","+str(CONS_POS[i][1]) for i in range(min(n, len(CONS_POS))))
    lines = ('<svg class="clines" viewBox="0 0 100 100" preserveAspectRatio="none">'
             '<polyline class="cl" points="'+chain+'" vector-effect="non-scaling-stroke"/>')
    for a, b in CONS_LINKS:
        if a < n and b < n:
            lines += ('<line class="cl2" x1="'+str(CONS_POS[a][0])+'" y1="'+str(CONS_POS[a][1])+
                      '" x2="'+str(CONS_POS[b][0])+'" y2="'+str(CONS_POS[b][1])+'" vector-effect="non-scaling-stroke"/>')
    lines += '</svg>'
    info = FTEM_INFO[lang]
    # "Was ist FTEM?" als aufsteigender Weg (F1 -> M) mit allen 10 Entwicklungsstufen (Luca)
    WEG_ENDS = {"de": ("Erster Schneekontakt", "Weltspitze"),
                "fr": ("Premier contact neige", "Élite mondiale"),
                "it": ("Primo contatto neve", "Élite mondiale"),
                "en": ("First snow contact", "World class")}[lang]
    PH_HEX = {"F": "#1f8fa6", "T": "#e2a900", "E": "#e8772e", "M": "#d52b1e"}
    weg_stages = ["F1", "F2", "F3", "T1", "T2", "T3", "T4", "E1", "E2", "M"]
    def _nx(i): return 60 + i * (840 / 9.0)
    def _ny(i): return 246 - i * (176 / 9.0)
    _pathd = "M" + " L".join("%.0f %.0f" % (_nx(i), _ny(i)) for i in range(10))
    _nodes = ""
    for i, st in enumerate(weg_stages):
        _nodes += ('<g class="wn"><circle cx="%.0f" cy="%.0f" r="16" fill="%s"/>'
                   '<text x="%.0f" y="%.0f" class="wn-t">%s</text></g>'
                   % (_nx(i), _ny(i), PH_HEX[st[0]], _nx(i), _ny(i), esc(st)))
    _groups = [(0, 2), (3, 6), (7, 8), (9, 9)]
    _plabels = ""
    for (a, b), (pk, pn, pr, desc) in zip(_groups, info["phases"]):
        xc = (_nx(a) + _nx(b)) / 2.0; yc = (_ny(a) + _ny(b)) / 2.0
        _plabels += ('<text x="%.0f" y="%.0f" class="wl" fill="%s" text-anchor="middle">%s</text>'
                     % (xc, yc - 34, PH_HEX[pk], esc(pn)))
    _ends = ('<text x="60" y="286" class="we" text-anchor="middle">' + esc(WEG_ENDS[0]) + '</text>'
             '<text x="884" y="104" class="we" text-anchor="middle">' + esc(WEG_ENDS[1]) + '</text>')
    _gondel = ('<g class="gondel" style="offset-path:path(\'' + _pathd + '\')">'
               '<line x1="-6" y1="-9" x2="-6" y2="-13" class="gcable"/>'
               '<line x1="6" y1="-9" x2="6" y2="-13" class="gcable"/>'
               '<rect x="-13" y="-9" width="26" height="16" rx="4" fill="#d52b1e"/>'
               '<rect x="-9" y="-6" width="18" height="5" rx="1.5" fill="rgba(255,255,255,.85)"/></g>')
    weg_svg = ('<svg class="fweg" viewBox="0 0 960 300" role="img" aria-label="FTEM Entwicklungsstufen F1 bis M">'
               '<polygon class="fmt2" points="0,300 250,150 480,300 720,120 960,300"/>'
               '<polygon class="fmt1" points="0,300 170,205 380,300 560,178 780,300 960,150 960,300"/>'
               '<path class="fweg-line" d="' + _pathd + '"/>'
               + _gondel + _plabels + _nodes + _ends + '</svg>')
    pc2 = {"F": "f", "T": "t", "E": "e", "M": "m"}
    _desc = "".join('<div class="fwd fwd-' + pc2[pk] + '"><span class="fwd-h"><b>' + pn + '</b> ' + pr + '</span>'
                    '<p>' + desc + '</p></div>' for pk, pn, pr, desc in info["phases"])
    ftem_info = ('<div class="ftem-info">'
                 '<h2>' + info["title"] + '</h2>'
                 '<p class="lead">' + info["lead"] + '</p>'
                 '<div class="fweg-wrap">' + weg_svg + '</div>'
                 '<div class="fweg-desc">' + _desc + '</div></div>')
    fb_ph = {"de":"Dein Feedback …","fr":"Votre commentaire …","it":"Il tuo feedback …","en":"Your feedback …"}.get(lang, "Dein Feedback …")
    fb_send = {"de":"Senden","fr":"Envoyer","it":"Invia","en":"Send"}.get(lang, "Senden")
    # Feedback als sichtbare Karte links im Hero (Bjoern-Mock: kein Hamburger mehr)
    fb_title = {"de":"Feedback geben","fr":"Donner un feedback","it":"Dare un feedback","en":"Give feedback"}.get(lang, "Feedback geben")
    fb_sub = {"de":"Deine Meinung zählt!","fr":"Ton avis compte !","it":"La tua opinione conta!","en":"Your opinion matters!"}.get(lang, "Deine Meinung zählt!")
    fb_anon = {"de":"Anonym senden","fr":"Envoyer anonymement","it":"Invia in forma anonima","en":"Send anonymously"}.get(lang, "Anonym senden")
    fb_name = {"de":"Name","fr":"Nom","it":"Nome","en":"Name"}.get(lang, "Name")
    fb_verb = {"de":"Verband / Klub","fr":"Association / club","it":"Federazione / club","en":"Association / club"}.get(lang, "Verband / Klub")
    fb_mail = {"de":"E-Mail (optional)","fr":"E-mail (facultatif)","it":"E-mail (facoltativo)","en":"Email (optional)"}.get(lang, "E-Mail (optional)")
    fb_m = {"de":{"s":"Wird gesendet …","o":"Danke! Feedback gesendet.","e":"Senden fehlgeschlagen – bitte später erneut versuchen.","x":"Bitte zuerst etwas schreiben."},
            "fr":{"s":"Envoi …","o":"Merci ! Commentaire envoyé.","e":"Échec de l’envoi – réessaie plus tard.","x":"Merci d’écrire d’abord un message."},
            "it":{"s":"Invio …","o":"Grazie! Feedback inviato.","e":"Invio non riuscito – riprova più tardi.","x":"Scrivi prima un messaggio."},
            "en":{"s":"Sending …","o":"Thanks! Feedback sent.","e":"Sending failed – please try again later.","x":"Please write something first."}}.get(lang, None)
    fb_m = fb_m or {"s":"Wird gesendet …","o":"Danke! Feedback gesendet.","e":"Senden fehlgeschlagen.","x":"Bitte zuerst etwas schreiben."}
    fb = ('<div class="fb-wrap">'
          '<button class="fb-card" type="button" '
          'onclick="var p=this.nextElementSibling;p.hidden=!p.hidden;if(!p.hidden)p.querySelector(&#39;textarea&#39;).focus()">'
          '<span class="fbc-ic"><svg viewBox="0 0 24 24" aria-hidden="true"><path d="M21 12a8 8 0 1 0-3.1 6.3L21 20l-1-3.4A8 8 0 0 0 21 12z"/><path d="M8.5 10.5h7M8.5 13.5h4.5"/></svg></span>'
          '<span class="fbc-tx"><b><span class="fbc-full">'+esc(fb_title)+'</span><span class="fbc-short">Feedback</span></b><small>'+esc(fb_sub)+'</small></span>'
          '<span class="fbc-ar">→</span></button>'
          '<div class="fb-panel" hidden data-sending="'+esc(fb_m["s"])+'" data-ok="'+esc(fb_m["o"])+'" data-err="'+esc(fb_m["e"])+'" data-empty="'+esc(fb_m["x"])+'">'
          '<button class="fb-x" type="button" aria-label="'+esc(CLOSE_W[lang])+'" '
          'onclick="this.closest(&#39;.fb-panel&#39;).hidden=true">&times;</button>'
          '<textarea class="fb-text" placeholder="'+esc(fb_ph)+'"></textarea>'
          '<label class="fb-anon"><input type="checkbox" class="fb-anon-cb"> <span>'+esc(fb_anon)+'</span></label>'
          '<div class="fb-id">'
          '<input class="fb-name" type="text" placeholder="'+esc(fb_name)+'" autocomplete="name">'
          '<input class="fb-verband" type="text" placeholder="'+esc(fb_verb)+'">'
          '<input class="fb-email" type="email" placeholder="'+esc(fb_mail)+'" autocomplete="email">'
          '</div>'
          '<button class="fb-send" type="button">'+esc(fb_send)+'</button>'
          '<div class="fb-msg" hidden></div>'
          '</div></div>')
    # FTEM-Weg als Berg-Schichten (Design "Beispiel 2"): F unten -> M Gipfel, Talent dominant.
    # Farben bewusst entsaettigt/transparent, damit sie mit dem Bergfoto verschmelzen.
    band_lbl = {"de": ["FOUNDATION","TALENT","ELITE","MASTERY"],
                "fr": ["FOUNDATION","TALENT","ELITE","MASTERY"],
                "it": ["FOUNDATION","TALENT","ELITE","MASTERY"],
                "en": ["FOUNDATION","TALENT","ELITE","MASTERY"]}[lang]
    # FTEM-Zonen folgen der echten Bergsilhouette: SVG mit Foto + ClipPath auf der Kammlinie.
    # Die Farbbaender sind Hoehenzonen des Bergs (M = Gipfel, F = Basis).
    # Beschriftungen liegen IM SVG (gleiche Bildkoordinaten) -> sie sitzen bei jeder
    # Fenstergroesse exakt auf ihrer Zone, alle zentriert in einer Linie.
    # preserveAspectRatio "YMin": bei breiten/flachen Fenstern wird unten (Wald) statt
    # oben (Himmel) beschnitten -> der Titel ueberlappt den Gipfel nicht mehr.
    # Labels auf der Vertikalen der Bergspitze (x=1018 im Bild), nicht in der Bildmitte.
    # viewBox oben um 110px beschnitten: in den Berg gezoomt, weniger Himmel sichtbar
    hero_svg = ('<svg class="heromt" viewBox="0 110 1896 876" preserveAspectRatio="xMidYMin slice" aria-hidden="true">'
        '<defs>'
        '<clipPath id="mtclip"><path d="'+RIDGE_PATH+'"/></clipPath>'
        '<clipPath id="skyclip"><path d="'+SKY_PATH+'"/></clipPath>'
        # Helle Startseite (Feedback Wala/Bjoern): weisser Schleier oben und unten
        # statt Abdunklung; das Foto bleibt natuerlich hell.
        '<linearGradient id="herodark" x1="0" y1="0" x2="0" y2="1">'
        '<stop offset="0" stop-color="rgba(255,255,255,.40)"/><stop offset=".34" stop-color="rgba(255,255,255,.08)"/>'
        '<stop offset=".55" stop-color="rgba(255,255,255,0)"/><stop offset=".88" stop-color="rgba(255,255,255,.50)"/>'
        '<stop offset="1" stop-color="rgba(255,255,255,.72)"/></linearGradient>'
        # Durchgehender weicher FTEM-Verlauf ueber dem Berg (M Gipfel -> F Basis).
        # Die Stop-Offsets werden beim Hover ueber die FTEM-Knoepfe animiert (Zone waechst).
        # Zwei Ebenen wie im Mockup: kraeftige Farben im Overlay-Blend + leichte Deckschicht
        '<linearGradient id="zonegrad" x1="0" y1="0" x2="0" y2="1">'
        '<stop offset="0" stop-color="rgba(213,43,30,.48)"/><stop offset=".355" stop-color="rgba(213,43,30,.48)"/>'
        '<stop offset=".406" stop-color="rgba(232,119,46,.48)"/><stop offset=".522" stop-color="rgba(232,119,46,.48)"/>'
        '<stop offset=".573" stop-color="rgba(226,169,0,.48)"/><stop offset=".755" stop-color="rgba(226,169,0,.48)"/>'
        '<stop offset=".848" stop-color="rgba(31,143,166,.45)"/><stop offset="1" stop-color="rgba(31,143,166,.45)"/>'
        '</linearGradient>'
        '<linearGradient id="zonegrad2" x1="0" y1="0" x2="0" y2="1">'
        '<stop offset="0" stop-color="rgba(213,43,30,.14)"/><stop offset=".355" stop-color="rgba(213,43,30,.14)"/>'
        '<stop offset=".406" stop-color="rgba(232,119,46,.14)"/><stop offset=".522" stop-color="rgba(232,119,46,.14)"/>'
        '<stop offset=".573" stop-color="rgba(226,169,0,.14)"/><stop offset=".755" stop-color="rgba(226,169,0,.14)"/>'
        '<stop offset=".848" stop-color="rgba(31,143,166,.14)"/><stop offset="1" stop-color="rgba(31,143,166,.14)"/>'
        '</linearGradient>'
        '<linearGradient id="linegrad" gradientUnits="userSpaceOnUse" x1="0" y1="0" x2="0" y2="986">'
        '<stop offset="0" stop-color="#ff6d60"/><stop offset=".355" stop-color="#ff6d60"/>'
        '<stop offset=".406" stop-color="#ff9b57"/><stop offset=".522" stop-color="#ff9b57"/>'
        '<stop offset=".573" stop-color="#ffd45c"/><stop offset=".776" stop-color="#ffd45c"/>'
        '<stop offset=".827" stop-color="#57cce4"/><stop offset="1" stop-color="#57cce4"/>'
        '</linearGradient>'
        '</defs>'
        '<image href="'+asset_v('assets/hero.jpg')+'" x="0" y="0" width="1896" height="986" preserveAspectRatio="none"/>'
        '<rect x="0" y="0" width="1896" height="986" fill="url(#herodark)"/>'
        # Zonen-Overlays unsichtbar (opacity 0), aber im DOM belassen: die Hover-
        # Animation (zoneAnim) greift weiter auf die Gradient-Stops zu.
        '<g clip-path="url(#mtclip)" opacity="0">'
        '<rect x="0" y="0" width="1896" height="986" fill="url(#zonegrad)"/>'
        '<rect x="0" y="0" width="1896" height="986" fill="url(#zonegrad2)"/>'
        '</g>'
        + '</svg>')
    # Die vier 3D-FTEM-Knoepfe (Wiedererkennung zur alten Landingpage): aufsteigend
    # von unten links nach oben rechts, F/T groesser als E/M; Klick -> Stufen-Popup.
    _fb = [("f", "Foundation", "F1–F3"), ("t", "Talent", "T1–T4"),
           ("e", "Elite", "E1–E2"), ("m", "Mastery", "M")]
    fbtns = '<div class="fbtns" role="navigation" aria-label="FTEM-Stufen">'
    for _k, _n, _r in _fb:
        fbtns += ('<button class="fbtnw w-'+_k+'" type="button" data-ph="'+_k+'" aria-label="'+_n+' '+_r+'">'
                  '<span class="fb3d fb-'+_k+'"><i class="fl">'+_k.upper()+'</i>'
                  '<span class="fbl">'+_n+'<small>'+_r+'</small></span></span></button>')
    fbtns += '</div>'
    pyr = hero_svg + fbtns
    # Klick auf eine Stufe -> Sportarten-Auswahl -> Athlet:innen-Weg der Sportart
    choose_lbl = {"de": "Sportart wählen", "fr": "Choisir un sport", "it": "Scegli lo sport", "en": "Choose a sport"}[lang]
    spitems = ""
    for s2 in SPORTS:
        nm = tr(s2["name"], lang)
        ic = s2.get("icon")
        inner2 = ('<img src="'+esc(ic)+'" alt="" loading="lazy">') if ic else ('<span class="spcode">'+esc(s2["short"])+'</span>')
        spitems += '<a href="#'+s2["id"]+'">'+inner2+'<b>'+esc(nm)+'</b></a>'
    spmodal = ('<div class="spmodal" hidden><div class="sp-box">'
               '<div class="sp-bar"><span>'+esc(choose_lbl)+'</span><button class="sp-x" type="button" aria-label="'+esc(CLOSE_W[lang])+'">✕</button></div>'
               '<div class="sp-grid">'+spitems+'</div></div></div>')
    # Meeting-Paket: News-Button oben rechts, Mission-Button unter dem Logo,
    # Startseite ohne Scrollen (News/Infos als Overlays), Admin-Schloss unten im Hero.
    news_label = {"de": "News", "fr": "Actualités", "it": "Notizie", "en": "News"}[lang]
    info_label = FTEM_INFO[lang]["title"].replace("&#x27;", "'")
    mission_items = "".join(
        '<a class="mission-item" href="'+esc(mission_url(s2, lang))+'" data-title="'+esc(tr(s2["name"], lang))+' – Mission Swiss-Ski">'
        + esc(tr(s2["name"], lang)) + '</a>'
        for s2 in SPORTS if mission_url(s2, lang))
    # "Mission Sportart": oeffnet direkt die Mission der oben vorgewaehlten Sportart
    misp_lbl = {"de": "Mission Sportart", "fr": "Mission du sport", "it": "Missione sport", "en": "Sport mission"}[lang]
    mission_btn = '<button class="mp-item mp-mission np-sportmission" type="button">'+esc(misp_lbl)+'</button>'
    # App-Hinweis als eigener Knopf (nicht mehr in den News)
    app_lbl = INSTALL_HINT.get(lang, INSTALL_HINT["de"])["title"]
    # "Athlet:innen Weg"-Knopf oben Mitte (Bjoern-Mock) + Piste im Berg
    aw_lbl = tr("Athlet:innen-Weg", lang)
    go_lbl = {"de": "Zum Athlet:innen-Weg", "fr": "Vers le parcours de l'athlète", "it": "Al percorso dell'atleta", "en": "To the athlete pathway"}[lang]
    aw_cta = ('<div class="aw-cta"><button class="aw-btn" type="button">'+esc(aw_lbl)+
              ' <span class="aw-ar">→</span></button></div>')
    # Stufen-Summaries (Klick auf Zone -> Kurzbeschrieb statt direkt Athletenweg).
    # Pro Sportart aus dem "homepage"-Sheet des Excels (data["home"]); generischer
    # FTEM-Text als Fallback, falls eine Sportart keine Zusammenfassung hat.
    PH_STAGES = {"f": ["F1","F2","F3"], "t": ["T1","T2","T3","T4"], "e": ["E1","E2"], "m": ["M"]}
    ph_tpls = ""
    for k, (letter, pname, prng, pdesc) in zip(["f","t","e","m"], info["phases"]):
        ph_tpls += ('<template id="tpl-ph-'+k+'" data-t="'+esc(pname)+' · '+esc(prng)+'">'
                    '<div class="ph-sum ps-'+k+'"><div class="ps-head"><span class="ps-badge">'+esc(letter)+'</span>'
                    '<div><div class="ps-name">'+esc(pname)+'</div><div class="ps-rng">'+esc(prng)+'</div></div></div>'
                    '<p class="ps-desc">'+pdesc+'</p>'
                    '<button class="aw-go" type="button">'+esc(go_lbl)+' →</button></div></template>')
    for s2 in SPORTS:
        d2 = datamap.get(s2["id"])
        hm = (d2 or {}).get("home")
        if not hm:
            continue
        ages2 = {kk: vv for kk, vv in ((d2.get("ages") or {}) if d2 else {}).items() if vv}
        # "Wie viel trainieren?" kommt automatisch aus dem Thema "Trainingsstunden"
        # des Athlet:innen-Wegs (inkl. Admin-Aenderungen, zur Laufzeit zusammengesetzt,
        # siehe autoWV im Frontend) - so koennen Startseite und Athlet:innen-Weg
        # nicht mehr auseinanderlaufen.
        ts_auto = None
        _st2 = d2.get("stages") or ["F1","F2","F3","T1","T2","T3","T4","E1","E2","M"]
        for _ti, _t in enumerate(d2.get("themes") or []):
            if _t and not _t.get("removed") and "trainingsstunden" in (_t.get("title") or "").lower():
                _cb = ("shared|"+_t["_sh"]) if _t.get("_sh") else (s2["id"]+"|"+str(_ti))
                _rows = []
                for _ri, _r in enumerate(_t.get("rows") or []):
                    _lb = (_r.get("label") or "").split("\n")[0].strip()
                    if not _lb or _lb.lower().startswith("entwicklungsfokus"):
                        continue
                    _cells = []
                    for _k, _sg in enumerate(merge_same_segs(_r["segs"])):
                        _cells.append({"a": _sg["from"], "b": _sg["to"], "cid": _cb+"|"+str(_ri)+"|"+str(_k),
                                       "v": clean_ws((tr(_sg.get("v") or "", lang) or "").strip()),
                                       "bh": fnv36(_sg.get("v") or "")})
                    _rows.append({"l": tr(_lb, lang), "c": _cells})
                ts_auto = {"st": _st2, "rows": _rows}
                break
        for k, (letter, pname, prng, pdesc) in zip(["f","t","e","m"], info["phases"]):
            intro2 = (hm.get("intro") or {}).get(k) or pdesc
            secs = ""
            units2 = home_units(hm, PH_STAGES[k])
            for si2, sec in enumerate(hm.get("sections", [])):
                cols = ""
                ncols = 0
                _auto = bool(ts_auto) and "viel" in (sec.get("title") or "").lower()
                for ulbl, ust in units2:
                    st = ust[0]
                    cell = (sec.get("cells") or {}).get(st)
                    if _auto:
                        _ia = [_st2.index(x) for x in ust if x in _st2]
                        _au = {"st": [x for x in ust if x in _st2],
                               "rows": [{"l": r["l"], "c": [c for c in r["c"] if c["b"] >= min(_ia) and c["a"] <= max(_ia)]}
                                        for r in ts_auto["rows"]]} if _ia else None
                        if not _au:
                            continue
                        _au["idx"] = _ia
                        body2 = ('<div class="ctext ps-auto" data-auto=\''
                                 + json.dumps(_au, ensure_ascii=False).replace("&", "&amp;").replace("'", "&#39;").replace("<", "&lt;")
                                 + '\'></div>')
                    elif not cell or not (cell.get("v") or cell.get("l")):
                        continue
                    else:
                        # gleiche Aufbereitung wie die Zellen im Athlet:innen-Weg
                        # (data-cid -> im Admin-Bereich als Startseiten-Inhalt editierbar)
                        body2 = render_cell({"v": cell.get("v") or "", "l": cell.get("l") or []}, lang,
                                            cid="home|"+s2["id"]+"|"+str(si2)+"|"+st)
                    age2 = ages2.get(st, "") if len(ust) == 1 else ""
                    ncols += 1
                    cols += ('<div class="ps-col" data-st="'+" ".join(ust)+'"><div class="ps-st">'+ulbl
                             + ('<i>'+esc(age2)+'</i>' if age2 else '') + '</div>'
                             + '<div class="cwrap">'+body2+'</div></div>')
                if cols:
                    # wie im Athlet:innen-Weg: einklappbare Themenzeile, standardmaessig zu
                    secs += ('<details class="theme ps-theme">'
                             '<summary><span class="ticon" style="color:#4a5563;background:rgba(74,85,99,.13)">'
                             + theme_icon(sec["title"]) + '</span>'
                             '<span class="tt ovr-txt" data-cid="home|'+s2["id"]+'|'+str(si2)+'|title" data-bh="'+fnv36(sec["title"] or "")+'">'+esc(tr(sec["title"], lang))+'</span><span class="tchev"></span></summary>'
                             '<div class="ps-secbody"><div class="ps-cols" style="--nc:'+str(ncols)+'">'+cols+'</div></div></details>')
            # Stufenleiste (Variante B): «Alle X-Stufen» + die Stufen der Phase
            # als Filter fuer die drei Abschnitte. Bei Mastery (nur M) unnoetig.
            stbar = ""
            if secs and len(units2) > 1:
                all_lbl = {"de": "Alle "+letter+"-Stufen", "fr": "Tous les niveaux "+letter,
                           "it": "Tutti i livelli "+letter, "en": "All "+letter+" stages"}[lang]
                stbar = ('<div class="ps-stb"><button class="ps-sb on" type="button" data-st="alle"><b>'+esc(all_lbl)+'</b></button>'
                         + "".join('<button class="ps-sb" type="button" data-st="'+ust[0]+'"><b>'+ulbl+'</b>'
                                   + ('<small>'+esc(ages2.get(ust[0], ""))+'</small>' if len(ust) == 1 and ages2.get(ust[0]) else '')
                                   + '</button>' for ulbl, ust in units2)
                         + '</div>')
            # Die ganze Kopfzeile (Titel + Beschreibung + Stufenleiste) in einen
            # Wrapper, damit sie beim Scrollen gemeinsam oben fixiert bleibt.
            fixcls = ' has-stb' if stbar else ''
            ph_tpls += ('<template id="tpl-ph-'+k+'-'+s2["id"]+'" data-t="'+esc(pname)+' · '+esc(prng)+' – '+esc(tr(s2["name"], lang))+'">'
                        '<div class="ph-sum ph-wide ps-'+k+'"><div class="ps-fix'+fixcls+'"><div class="ps-head"><span class="ps-badge">'+esc(letter)+'</span>'
                        '<div><div class="ps-name ovr-txt" data-cid="home|'+s2["id"]+'|'+k+'|ptitle" data-bh="'+fnv36(pname)+'">'+esc(pname)+'</div><div class="ps-rng">'+esc(prng)+' · '+esc(tr(s2["name"], lang))+'</div></div></div>'
                        '<p class="ps-desc ovr-txt" data-cid="home|'+s2["id"]+'|'+k+'|intro" data-bh="'+fnv36(intro2)+'">'+esc(tr(intro2, lang)).replace("\n", "<br>")+'</p>'
                        + stbar + '</div>' + secs +
                        '<button class="aw-go" type="button">'+esc(go_lbl)+' →</button></div></template>')
    # Drei Grundlagen-Links im "Was ist FTEM?"-Overlay
    fi_links = [
        ({"de":"Übersicht FTEM","fr":"Aperçu FTEM","it":"Panoramica FTEM","en":"FTEM overview"}[lang], "https://snowsports.flink.host/s/MmP6sY7Z"),
        ("How to use FTEM", "https://snowsports.flink.host/s/3FPbJJwC"),
        ({"de":"Leitsätze der Athlet:innen-Entwicklung","fr":"Principes du développement des athlètes","it":"Principi dello sviluppo degli atleti","en":"Guiding principles of athlete development"}[lang], "https://snowsports.flink.host/s/Ur9yhq2P/"),
    ]
    fi_html = ('<div class="mlist fi-links">'
               + "".join('<a class="mission-item" href="'+esc(u2)+'" data-title="'+esc(t2)+'">'+esc(t2)+'</a>' for t2, u2 in fi_links)
               + '</div>')
    # Unten im Hero: Admin-Schloss + Praesentations-Knopf nebeneinander, gemeinsam
    # zentriert, beide mit demselben Farbverlauf (#adminlk).
    adminlk = ('<div class="adminlink mp-admin preslink"><a href="admin.html" title="Admin-Login" aria-label="Admin-Login">'
            '<svg viewBox="0 0 24 24" fill="none" stroke="url(#adminlk)" stroke-width="1.8" stroke-linecap="round" stroke-linejoin="round" aria-hidden="true">'
            '<defs><linearGradient id="adminlk" x1="0" y1="0" x2="1" y2="1">'
            '<stop offset="0" stop-color="#1f8fa6"/><stop offset=".4" stop-color="#e2a900"/><stop offset=".7" stop-color="#e8772e"/><stop offset="1" stop-color="#d52b1e"/></linearGradient></defs>'
            '<rect x="4.6" y="10.4" width="14.8" height="10.2" rx="2.4"/><path d="M8 10.4V7.4a4 4 0 0 1 8 0v3"/>'
            '<circle cx="12" cy="15" r="1.5" fill="url(#adminlk)" stroke="none"/></svg></a></div>')
    # Praesentationsmodus: Knopf ist in den Admin-Bereich gezuegelt (index.html?pres=1,
    # ohne eigenes Passwort - Entscheid Michael); das Schloss bleibt, aber unsichtbar.
    # Folie "Die Website" fuer den Praesentationsmodus
    web_head = {"de": ("Die Website", "Alles zur Athlet:innen-Entwicklung im Schneesport – auf einer Seite:"),
                "fr": ("Le site web", "Tout sur le développement des athlètes dans les sports de neige – sur une seule page :"),
                "it": ("Il sito web", "Tutto sullo sviluppo degli atleti negli sport sulla neve – su un'unica pagina:"),
                "en": ("The website", "Everything about athlete development in snow sports – on one page:")}[lang]
    web_feats = {"de": [
        ("Athlet:innen-Weg", "Alle 10 Sportarten im Detail – Themen und Inhalte über die Stufen F1–M, mit Suche, Stufen-Fokus und PDF-Export."),
        ("Stufen-Überblick", "Kurz-Zusammenfassung pro Phase (Foundation, Talent, Elite, Mastery) direkt auf dem Titelberg – pro Sportart."),
        ("Mission Swiss-Ski", "Die Mission jeder Sportart als integrierte Ansicht, plus Grundlagen wie Übersicht FTEM und Leitsätze."),
        ("News & Dokumente", "Aktuelle Ausbildungsnews mit Datum sowie verlinkte Dokumente direkt aus den Inhalten heraus."),
        ("FTEM-Coach (KI)", "Dein KI-Coach – fragt, erklärt, findet. Z. B. «Material in F3?», «Kraft-Ziele in T2?», «Welche Kader?»."),
        ("3 Sprachen & App", "Komplett auf Deutsch, Französisch und Italienisch – und als App auf dem Handy installierbar."),
    ], "fr": [
        ("Chemin des athlètes", "Les 10 sports en détail – thèmes et contenus sur les niveaux F1–M, avec recherche, focus par niveau et export PDF."),
        ("Aperçu des niveaux", "Résumé par phase (Foundation, Talent, Elite, Mastery) directement sur la montagne – par sport."),
        ("Mission Swiss-Ski", "La mission de chaque sport en vue intégrée, plus les bases comme l'aperçu FTEM et les principes."),
        ("Actualités & documents", "Actualités de la formation avec date et documents liés directement depuis les contenus."),
        ("Coach FTEM (IA)", "Ton coach IA – demande, explique, trouve. Ex. « Matériel en F3 ? », « Objectifs de force en T2 ? », « Quels cadres ? »."),
        ("3 langues & app", "Entièrement en allemand, français et italien – installable comme app sur le téléphone."),
    ], "it": [
        ("Percorso dell'atleta", "Tutti i 10 sport nel dettaglio – temi e contenuti sui livelli F1–M, con ricerca, focus per livello ed export PDF."),
        ("Panoramica dei livelli", "Riassunto per fase (Foundation, Talent, Elite, Mastery) direttamente sulla montagna – per sport."),
        ("Missione Swiss-Ski", "La missione di ogni sport in vista integrata, più le basi come panoramica FTEM e principi."),
        ("Notizie & documenti", "Notizie sulla formazione con data e documenti collegati direttamente dai contenuti."),
        ("Coach FTEM (IA)", "Il tuo coach IA – chiedi, spiega, trova. Es. «Materiale in F3?», «Obiettivi di forza in T2?», «Quali quadri?»."),
        ("3 lingue & app", "Completamente in tedesco, francese e italiano – installabile come app sul telefono."),
    ], "en": [
        ("Athlete pathway", "All 10 sports in detail – topics and content across stages F1–M, with search, stage focus and PDF export."),
        ("Stage overview", "Short summary per phase (Foundation, Talent, Elite, Mastery) directly on the mountain – per sport."),
        ("Mission Swiss-Ski", "Each sport's mission as an integrated view, plus fundamentals such as the FTEM overview and guiding principles."),
        ("News & documents", "Current education news with dates, and linked documents directly from the content."),
        ("FTEM Coach (AI)", "Your AI coach – ask, explain, find. E.g. 'Gear in F3?', 'Strength goals in T2?', 'Which squads?'."),
        ("4 languages & app", "In German, French, Italian and English – installable as an app on your phone."),
    ]}[lang]
    _wf = ""
    _acts = ["aw", "stages", "mission", "news", "coach", "app"]
    # Reihenfolge der Kacheln (hochkant, eine Spalte): Mission, Stufen, Weg, News, Coach
    # "Sprachen & App" entfaellt auf dieser Folie.
    _order = [2, 1, 0, 3, 4]
    for n, i in enumerate(_order):
        ft, fd = web_feats[i]
        _wf += ('<button type="button" class="fwd fwd-'+["f","t","e","m"][n % 4]+' pdw" data-act="'+_acts[i]+'" data-t="'+esc(ft)+'">'
                '<span class="fwd-h"><b>'+esc(ft)+'</b></span><p>'+esc(fd)+'</p></button>')
    pres_web = ('<template id="tpl-pres-web"><div class="pd-web"><h2>'+esc(web_head[0])+'</h2>'
                '<p class="lead">'+esc(web_head[1])+' <b>my.ftem.swiss-ski.ch</b></p>'
                '<div class="pd-feats">'+_wf+'</div></div></template>')
    # Schwarze Fusszeile: sportartuebergreifende Grundlagen (oeffnen als iframe-Overlay)
    foot_links = [
        # FAPS-Strategie: eigene Fassungen DE und FR; IT/EN nutzen die deutsche (Regel:
        # ohne expliziten Link in der Sprache gilt der deutsche).
        ("FAPS", "FAPS – Strategie Swiss-Ski",
         {"de": "https://snowsports.flink.host/s/uJTS6lOF",
          "fr": "https://snowsports.flink.host/s/keI3qQVw",
          "it": "https://snowsports.flink.host/s/uJTS6lOF",
          "en": "https://snowsports.flink.host/s/uJTS6lOF"}[lang]),
        ({"de": "Schneesport 2050", "fr": "Sports de neige 2050", "it": "Sport sulla neve 2050", "en": "Snow sports 2050"}[lang],
         "Schneesport 2050", "https://snowsports.flink.host/s/soSSzlmC"),
        ({"de": "Ethik-Kompass", "fr": "Boussole éthique", "it": "Bussola etica", "en": "Ethics compass"}[lang],
         "Ethik-Kompass für die Schneesport-Praxis", "https://snowsports.flink.host/s/NxOLBkit"),
        ({"de": "Nachhaltigkeit im Schneesport", "fr": "Durabilité dans les sports de neige", "it": "Sostenibilità negli sport sulla neve", "en": "Sustainability in snow sports"}[lang],
         "Nachhaltigkeit im Schneesport", "https://tool.jugendundsport.ch/modules/654e2b8784846dba7a0ad962?lang=de"),
    ]
    foot_intro = FOOT_INTRO[lang]
    # Fusszeile (Bjoern-Mock, aber in bestehender Farbwelt und mit bestehenden Labels):
    # Mission Sportart links · Grundlagen-Knoepfe · rechts Admin/Praesentation + Info
    footbar = ('<div class="bottombar">'
               # Label zeigt die aktuell gewaehlte Sportart ("Mission Ski Alpin" usw.)
               '<button class="bb-mission np-sportmission" type="button">'
               '<b>'+esc({"de":"Mission","fr":"Mission","it":"Missione","en":"Mission"}.get(lang,"Mission"))
               +' <span class="bb-msport">'+esc(tr(SPORTS[0]["name"], lang))+'</span></b>'
               '</button>'
               '<span class="bb-div" aria-hidden="true"></span>'
               '<span class="bb-intro">'+esc(foot_intro)+'</span>'
               '<div class="bb-links">'
               + "".join('<a class="bb-item np-mission" href="'+esc(u)+'" data-title="'+esc(t)+'">'+esc(l)+'</a>'
                         for l, t, u in foot_links)
               + '</div>'
               # "Als App installieren" nur auf dem Handy sichtbar
               '<button class="bb-item bb-app" type="button" data-open="tpl-app" data-t="'+esc(app_lbl)+'">'+esc(app_lbl)+'</button>'
               '<div class="bb-tools">'+adminlk+
               # "FTEM kurz erklärt" statt Info-Symbol (oeffnet das "Was ist FTEM?"-Overlay)
               '<button class="bb-item bb-ftem" type="button" data-open="tpl-info" data-t="'+esc(info_label)+'">'
               +esc({"de":"FTEM kurz erklärt","fr":"FTEM en bref","it":"FTEM in breve","en":"FTEM in a nutshell"}.get(lang,"FTEM kurz erklärt"))+'</button>'
               '</div></div>')
    nbadge = ''  # Zaehler-Badge entfernt (Wunsch Michael)
    # Sportartspezifische Mini-Icons (monoline) fuer den Home-Sportpicker
    SPORT_ICONS = {
        "ski-alpin": '<path d="M4 20h16"/><path d="M8 20V5"/><path d="M8 5l7 2-7 2"/>',
        "langlauf": '<path d="M3 16.5 19 7"/><path d="M5 19 21 9.5"/><path d="M19 7l1.6 1.2"/>',
        "biathlon": '<circle cx="12" cy="12" r="8"/><circle cx="12" cy="12" r="3.2"/>',
        "skispringen": '<path d="M3 20c8 0 13-5 17-16"/><path d="M11 12l6 3"/>',
        "nordische-kombination": '<path d="M2 19c6 0 10-4 13-11"/><circle cx="18" cy="15" r="3.4"/>',
        "skicross": '<path d="M6 20V6l5 1.6L6 9.2"/><path d="M15 20V6l5 1.6L15 9.2"/>',
        "freeski-park-pipe": '<path d="M5 4v9a7 5 0 0 0 14 0V4"/>',
        "snowboard-alpin": '<rect x="9.5" y="3" width="5" height="18" rx="2.5" transform="rotate(32 12 12)"/>',
        "snowboard-cross": '<rect x="8.5" y="4" width="4.6" height="15" rx="2.2" transform="rotate(32 11 12)"/><path d="M18 4v6"/><path d="M18 4l3 1-3 1"/>',
        "snowboard-park-pipe": '<rect x="7" y="4" width="4.6" height="15" rx="2.2" transform="rotate(32 9.5 12)"/><path d="M15 6v4a3 2.4 0 0 0 6 0V6"/>',
        "aerials": '<path d="M4 19c2-9 14-9 16 0"/><circle cx="12" cy="6.5" r="2.3"/><path d="M17.5 13.5l2.5 5.5-5-1"/>',
        "moguls": '<path d="M2 18c2-3.2 4-3.2 6 0s4 3.2 6 0 4-3.2 6 0"/><path d="M9 4l3 8"/><path d="M15 4l-3 8"/>',
    }
    def sport_icon(sid):
        # Piktogramm-Figuren aus dem Athletenweg (schwarz, transparenter Hintergrund);
        # auf dem dunklen Knopf per CSS-Filter weiss invertiert.
        return '<img class="sp-ic" src="'+asset_v('assets/sporticons/mono-'+sid+'.png')+'" alt="" loading="lazy">'
    _sp0 = SPORTS[0]
    sportpick = ('<div class="sportpick">'
                 '<button class="sp-btn" type="button" aria-haspopup="listbox" aria-expanded="false" aria-label="'
                 + esc({"de":"Sportart wählen","fr":"Choisir un sport","it":"Scegli lo sport","en":"Choose a sport"}[lang]) + '">'
                 '<span class="sp-cur-ic">' + sport_icon(_sp0["id"]) + '</span>'
                 '<span class="sp-lbl">' + esc(tr(_sp0["name"], lang)) + '</span>'
                 '<svg class="sp-chev" viewBox="0 0 24 24" aria-hidden="true"><path d="M6 9l6 6 6-6"/></svg>'
                 '</button>'
                 '<ul class="sp-list" role="listbox" hidden>'
                 + "".join('<li class="sp-opt" role="option" data-val="'+x["id"]+'"'
                           + (' aria-selected="true"' if x is _sp0 else '') + '>'
                           + sport_icon(x["id"]) + '<span>' + esc(tr(x["name"], lang)) + '</span></li>'
                           for x in SPORTS)
                 + '</ul></div>')
    # Interaktive Kurzanleitung (Tour): beim ersten Besuch der Startseite Schritt fuer
    # Schritt, jeweils als Sprechblase beim beschriebenen Element. Der Coach-Schritt
    # erscheint separat beim ersten Oeffnen des Athlet:innen-Wegs. "?" startet neu.
    TOUR = {
     "de": {"t": "Kurzanleitung", "next": "Weiter", "back": "Zurück", "skip": "Überspringen", "done": "Los geht’s", "ok": "Verstanden",
      "steps": [
       ("Sprache wählen", "Hier wechselst du zwischen Deutsch, Französisch, Italienisch und Englisch."),
       ("Sportart wählen", "Wähle deine Sportart. Alle Inhalte passen sich daran an."),
       ("Stufen & Athlet:innen-Weg", "Tippe auf F, T, E oder M für einen Überblick: was und wie viel auf dieser Stufe trainiert wird und welches Umfeld es braucht. Der rote Knopf «Athlet:innen-Weg» führt zu allen Themen, Stufe für Stufe von F1 bis M, mit Suche und Filter."),
       ("Grundlagen, News & Feedback", "Unten findest du die Mission deiner Sportart, sportartübergreifende Grundlagen und «FTEM kurz erklärt». Dazu die aktuellen News und die Möglichkeit, uns Feedback zu geben."),
      ],
      "coach": ("FTEM-Coach", "Hast du eine Frage zu den Inhalten? Der FTEM-Coach beantwortet sie dir direkt.")},
     "fr": {"t": "Guide rapide", "next": "Suivant", "back": "Retour", "skip": "Passer", "done": "C’est parti", "ok": "Compris",
      "steps": [
       ("Choisir la langue", "Ici, tu passes de l’allemand au français, à l’italien ou à l’anglais."),
       ("Choisir un sport", "Choisis ton sport. Tous les contenus s’y adaptent."),
       ("Niveaux & chemin des athlètes", "Clique sur F, T, E ou M pour un aperçu : quoi et combien entraîner à ce niveau, et quel environnement est nécessaire. Le bouton rouge « Chemin des athlètes » mène à tous les thèmes, niveau par niveau de F1 à M, avec recherche et filtre."),
       ("Bases, actualités & feedback", "En bas, tu trouves la mission de ton sport, les bases communes à tous les sports et « FTEM en bref ». S’y ajoutent les actualités et la possibilité de nous donner ton feedback."),
      ],
      "coach": ("Coach FTEM", "Une question sur les contenus ? Le coach FTEM y répond directement.")},
     "it": {"t": "Guida rapida", "next": "Avanti", "back": "Indietro", "skip": "Salta", "done": "Iniziamo", "ok": "Capito",
      "steps": [
       ("Scegliere la lingua", "Qui passi dal tedesco al francese, all’italiano o all’inglese."),
       ("Scegliere lo sport", "Scegli il tuo sport. Tutti i contenuti si adattano."),
       ("Livelli & percorso dell’atleta", "Tocca F, T, E o M per una panoramica: cosa e quanto allenare a questo livello e di quale contesto c’è bisogno. Il pulsante rosso «Percorso dell’atleta» porta a tutti i temi, livello per livello da F1 a M, con ricerca e filtro."),
       ("Basi, notizie & feedback", "In basso trovi la missione del tuo sport, le basi comuni a tutti gli sport e «FTEM in breve». Inoltre le notizie attuali e la possibilità di darci un feedback."),
      ],
      "coach": ("Coach FTEM", "Hai una domanda sui contenuti? Il coach FTEM ti risponde direttamente.")},
     "en": {"t": "Quick guide", "next": "Next", "back": "Back", "skip": "Skip", "done": "Let’s go", "ok": "Got it",
      "steps": [
       ("Choose a language", "Switch between German, French, Italian and English here."),
       ("Choose a sport", "Choose your sport. All content adapts to it."),
       ("Stages & athlete pathway", "Tap F, T, E or M for an overview: what and how much to train at that stage and what environment it needs. The red “Athlete pathway” button leads to all topics, stage by stage from F1 to M, with search and filter."),
       ("Basics, news & feedback", "At the bottom you’ll find your sport’s mission, cross-sport basics and “FTEM in a nutshell”, plus the latest news and a way to give us feedback."),
      ],
      "coach": ("FTEM coach", "Got a question about the content? The FTEM coach answers it right away.")},
    }[lang]
    # Ziele je Schritt: erstes Element = Anker der Sprechblase, weitere werden mit hervorgehoben
    _tsel = [["#home .lang-ic .lang-ic-btn"], ["#home .sp-btn"], ["#home .aw-btn", "#home .fbtnw"],
             ["#home .bottombar", "#home .news-box", "#home .news-btn", "#home .fb-wrap"]]
    _tour = {k: TOUR[k] for k in ("t", "next", "back", "skip", "done", "ok")}
    _tour["steps"] = [{"h": h, "p": d, "sel": sel} for (h, d), sel in zip(TOUR["steps"], _tsel)]
    _tour["coach"] = {"h": TOUR["coach"][0], "p": TOUR["coach"][1], "sel": [".steady"]}
    # Sportart-Wahl nach der Tour ("Waehle deine Sportart"), Reihenfolge wie SPORTS
    _tour["pick"] = {
     "de": {"t": "Wähle deine Sportart", "sub": "Die Seite zeigt dir danach immer deine Sportart. Ändern kannst du sie jederzeit oben rechts.", "later": "Später", "note": "Gespeichert nur in diesem Browser"},
     "fr": {"t": "Choisis ton sport", "sub": "La page affichera ensuite toujours ton sport. Tu peux le changer à tout moment en haut à droite.", "later": "Plus tard", "note": "Enregistré uniquement dans ce navigateur"},
     "it": {"t": "Scegli il tuo sport", "sub": "La pagina ti mostrerà poi sempre il tuo sport. Puoi cambiarlo in qualsiasi momento in alto a destra.", "later": "Più tardi", "note": "Salvato solo in questo browser"},
     "en": {"t": "Choose your sport", "sub": "The page will then always show your sport. You can change it at any time at the top right.", "later": "Later", "note": "Saved in this browser only"},
    }[lang]
    # Kleiner Hinweis beim ersten Besuch (statt automatischer Tour)
    _tour["hint"] = {
     "de": {"t": "Neu hier?", "p": "Eine kurze Tour zeigt dir, wie die Seite funktioniert. Mit deiner Sportart ist sie beim nächsten Besuch gleich richtig eingestellt.", "ps": "Kurze Tour gefällig? Oder gleich deine Sportart wählen, wir merken sie uns.", "tour": "Tour starten", "pick": "Sportart wählen", "x": "schliessen"},
     "fr": {"t": "Nouveau ici ?", "p": "Une courte visite te montre comment fonctionne la page. Avec ton sport, elle sera directement bien réglée à ta prochaine visite.", "ps": "Une courte visite ? Ou choisis directement ton sport, nous le retenons.", "tour": "Lancer la visite", "pick": "Choisir le sport", "x": "fermer"},
     "it": {"t": "Nuovo qui?", "p": "Un breve tour ti mostra come funziona la pagina. Con il tuo sport sarà già impostata correttamente alla prossima visita.", "ps": "Un breve tour? Oppure scegli subito il tuo sport, lo memorizziamo.", "tour": "Avvia il tour", "pick": "Scegli lo sport", "x": "chiudi"},
     "en": {"t": "New here?", "p": "A short tour shows you how the page works. With your sport chosen, it will be set up right on your next visit.", "ps": "Fancy a short tour? Or choose your sport right away, we'll remember it.", "tour": "Start tour", "pick": "Choose sport", "x": "close"},
    }[lang]
    guide_tpl = ('<script type="application/json" id="tour-data">'
                 + json.dumps(_tour, ensure_ascii=False).replace("</", "<\\/") + '</script>')
    guide_btn = ('<button class="lang-ic-btn gd-btn" type="button" '
                 'aria-label="'+esc(TOUR["t"])+'" title="'+esc(TOUR["t"])+'">'
                 '<svg viewBox="0 0 24 24" aria-hidden="true"><circle cx="12" cy="12" r="9"/><path d="M9.6 9.3a2.5 2.5 0 1 1 3.6 2.3c-.8.4-1.2 1-1.2 1.9v.5"/><path d="M12 17h.01"/></svg></button>')
    return ('<section id="home">'
            '<div class="home-hero">'
            +aw_cta
            +fb+
            '<div class="hero-top-r">'
            '<div class="top-row">'
            + sportpick +
            '<select class="homesport sr-only" tabindex="-1" aria-hidden="true">'
            + "".join('<option value="'+x["id"]+'">'+esc(tr(x["name"], lang))+'</option>' for x in SPORTS)
            + '</select>'
            '<div class="mr-row">'+guide_btn+
            '<div class="lang-ic"><button class="lang-ic-btn" type="button" aria-expanded="false" aria-label="'+esc({"de":"Sprache","fr":"Langue","it":"Lingua","en":"Language"}[lang])+'">'
            '<svg viewBox="0 0 24 24" aria-hidden="true"><circle cx="12" cy="12" r="9"/><path d="M3 12h18"/><path d="M12 3a15 15 0 0 1 0 18a15 15 0 0 1 0-18"/></svg></button>'
            '<div class="lang-ic-menu" hidden>'+lang_switch(lang)+'</div></div></div>'
            '</div>'
            +(('<div class="news-box" data-open="tpl-news" data-t="'+esc(news_label)+'" role="button" tabindex="0">'
              '<div class="nb-head">'+esc(news_label)+nbadge+'</div>'
              '<ul class="nb-list">'
              + "".join(
                  '<li'+((' data-sports="'+" ".join(it["sports"])+'"') if it.get("sports") else '')+'><div class="nb-item"><span class="nb-t">'+esc(tr(it["title"], lang))+'</span>'
                  # Teaser: erster Satz des News-Texts
                  + (('<span class="nb-teaser">'+esc(tr((it.get("body") or [""])[0], lang))+'</span>') if (it.get("body") or [""])[0] else '')
                  # Direktlink (oeffnet extern, ohne News-Overlay-Umweg)
                  + (('<a class="nb-lnk" href="'+esc(it.get("url_lang", {}).get(lang) or it["url"])+'"'
                      + ((" data-urls='"+json.dumps(it["urls"], ensure_ascii=False).replace("'","&#39;")+"'") if it.get("urls") else '')
                      + ' target="_blank" rel="noopener">'
                      + esc({"de":"Mehr lesen","fr":"En savoir plus","it":"Leggi di più","en":"Read more"}.get(lang,"Mehr lesen"))+' →</a>') if it.get("url") else '')
                  + '</div></li>'
                  for it in NEWS)
              + '</ul>'
              '<span class="nb-more">'+esc({"de":"Alle News ansehen","fr":"Voir toutes les actualités","it":"Vedi tutte le notizie","en":"See all news"}[lang])+' →</span>'
              '</div>') if NEWS else
             ('<button class="news-btn" type="button" data-open="tpl-news" data-t="'+esc(news_label)+'">'+esc(news_label)+'</button>'))
            +'</div>'
            # FTEM-Schriftzug entfernt (Knoepfe + Berg tragen die Farben); h1 bleibt fuer SEO unsichtbar
            '<div class="hero-head"><h1 class="sr-only">FTEM – '+esc({"de":"Athlet:innen-Weg Schneesport","fr":"Chemin des athlètes sports de neige","it":"Percorso dell’atleta sport sulla neve","en":"Athlete pathway snow sports"}[lang])+'</h1>'
            '<a class="hero-logo-lnk" href="https://www.swiss-ski.ch/" target="_blank" rel="noopener" aria-label="swiss-ski.ch">'
            '<img class="hero-logo" src="'+asset_v('assets/swiss-ski-logo.svg')+'" alt="Swiss-Ski"></a></div>'
            +pyr+footbar+
            '</div>'
            +pres_web+
            '<template id="tpl-news">'+news_html(lang)+'</template>'
            '<template id="tpl-app">'+install_hint(lang)+'</template>'
            '<template id="tpl-info">'+ftem_info+fi_html+'</template>'
            +guide_tpl+
            '<template id="tpl-missions"><div class="mlist">'+mission_items+'</div></template>'
            +ph_tpls+
            '</section>')


CSS = r"""
:root{--red:#d52b1e;--ink:#1d2630;--mut:#697080;--line:#e4e8ec;--bg:#eef1f4;--card:#fff;
--phf:#f4faf8;--pht:#fcf8ee;--phe:#fdf5ef;--phm:#fcefef;
--mg:linear-gradient(rgba(0,0,0,0),rgba(0,0,0,0));
--found:#1f8fa6;--found-t:#0d5e6e;--found-bg:#ecf6f8;
--talent:#e2a900;--talent-t:#8a6a00;--talent-bg:#fdf7e4;
--elite:#e8772e;--elite-t:#a8511a;--elite-bg:#fdefe5;
--mast:#d52b1e;--mast-t:#9c1d14;--mast-bg:#fce9e7;
--acc:#4a5563;--acc-line:#c6ced6;--acc-bg:#eef1f4;--acc-bg2:#e2e6ea;
--colw:200px;--lblw:146px;--top:54px}
*{box-sizing:border-box}
html{scroll-behavior:smooth;background:var(--bg);scrollbar-gutter:stable}
html.h #home{display:none}
html.noanim .grid-sports .card{animation:none}
[hidden]{display:none!important}
body{margin:0;font-family:'Inter',-apple-system,BlinkMacSystemFont,'Segoe UI',Roboto,Helvetica,Arial,sans-serif;color:var(--ink);background:var(--bg);line-height:1.45;font-size:13px;-webkit-text-size-adjust:100%}
.langsw{display:flex;gap:2px;background:var(--bg);border:1px solid var(--line);border-radius:8px;padding:2px}
.langsw a{font-size:11.5px;font-weight:800;color:var(--mut);text-decoration:none;padding:4px 9px;border-radius:6px;letter-spacing:.03em}
.langsw a.active{background:#3f4650;color:#fff}
.langsw a:hover:not(.active){background:#fff;color:var(--ink)}
/* Startseite - Neon-Konstellation */
#home .home-hero{position:relative;padding-top:env(safe-area-inset-top,0px);min-height:100vh;min-height:100svh;overflow:hidden;color:var(--ink);display:flex;flex-direction:column;
  background:linear-gradient(180deg,rgba(255,255,255,.40),rgba(255,255,255,.08) 34%,rgba(255,255,255,0) 55%,rgba(255,255,255,.55) 88%,rgba(255,255,255,.72)),url("assets/hero.jpg") center 32%/cover no-repeat}
#home .hero-top{position:absolute;top:16px;left:18px;z-index:7;display:flex;flex-direction:column;align-items:flex-start;gap:8px}
#home .hero-top .lsrow{display:flex;align-items:stretch;gap:8px}
#home .hero-top .lsrow .themebtn{width:33px;height:auto;align-self:stretch}
.fb-btn{background:var(--red);color:#fff;border:none;border-radius:8px;padding:6px 15px;font-size:11.5px;font-weight:800;letter-spacing:.04em;cursor:pointer;box-shadow:0 2px 10px rgba(0,0,0,.3);transition:filter .15s}
.fb-btn:hover{filter:brightness(1.12)}
/* Feedback-Karte links im Hero (statt Hamburger-Menue) */
.fb-wrap{position:absolute;left:18px;top:170px;z-index:8}
.fb-card{font:inherit;display:flex;align-items:center;gap:11px;background:rgba(255,255,255,.94);border:1px solid rgba(29,38,48,.10);border-radius:16px;padding:11px 15px;cursor:pointer;box-shadow:0 8px 26px rgba(29,38,48,.14);backdrop-filter:blur(6px);text-align:left;transition:transform .15s,border-color .15s}
.fb-card:hover{transform:translateY(-1px);border-color:rgba(213,43,30,.45)}
.fbc-ic{flex:none;width:34px;height:34px;border-radius:10px;background:rgba(213,43,30,.09);color:var(--red);display:flex;align-items:center;justify-content:center}
.fbc-ic svg{width:18px;height:18px;fill:none;stroke:currentColor;stroke-width:1.9;stroke-linecap:round;stroke-linejoin:round}
.fbc-tx{display:flex;flex-direction:column;gap:1px}
.fbc-short{display:none}
.fbc-tx b{font-size:13px;font-weight:800;color:var(--ink)}
.fbc-tx small{font-size:10.5px;font-weight:600;color:var(--mut)}
.fbc-ar{flex:none;color:var(--red);font-weight:800;font-size:15px;margin-left:4px}
.fb-wrap .fb-panel{position:absolute;top:calc(100% + 8px);left:0;z-index:20}
@media(max-width:760px){
  .fb-wrap{left:14px;top:calc(66px + env(safe-area-inset-top,0px))}
  .fb-card{padding:6px 12px 6px 8px;border-radius:999px;gap:6px}
  .fbc-ic{width:22px;height:22px;background:none}
  .fbc-ic svg{width:15px;height:15px}
  .fbc-full,.fbc-tx small,.fbc-ar{display:none}
  .fbc-short{display:inline;font-size:11px}
  .fb-wrap .fb-panel{width:min(270px,calc(100vw - 28px))}
}
.fb-panel{display:flex;flex-direction:column;gap:8px;width:270px;background:rgba(255,255,255,.97);backdrop-filter:blur(8px);border:1px solid rgba(29,38,48,.10);border-radius:14px;padding:11px;box-shadow:0 16px 40px rgba(29,38,48,.20)}
.fb-text{width:100%;min-height:84px;resize:vertical;border-radius:7px;border:1px solid var(--line);background:#fff;color:var(--ink);padding:8px;font:inherit;font-size:12.5px;line-height:1.4}
.fb-text::placeholder{color:#98a1ad}
.fb-text:focus{outline:none;border-color:var(--red)}
.fb-anon{display:flex;align-items:center;gap:7px;font-size:12px;font-weight:600;color:#39424e;cursor:pointer;user-select:none}
.fb-anon input{width:15px;height:15px;accent-color:var(--red);cursor:pointer}
.fb-id{display:flex;flex-direction:column;gap:6px}
.fb-id.hide{display:none}
.fb-name,.fb-verband,.fb-email{width:100%;border-radius:7px;border:1px solid var(--line);background:#fff;color:var(--ink);padding:7px 8px;font:inherit;font-size:12.5px}
.fb-name::placeholder,.fb-verband::placeholder,.fb-email::placeholder{color:#98a1ad}
.fb-name:focus,.fb-verband:focus,.fb-email:focus{outline:none;border-color:var(--red)}
.fb-send{align-self:flex-end;background:var(--red);color:#fff;border:none;border-radius:7px;padding:7px 16px;font-weight:800;font-size:12px;cursor:pointer;transition:filter .15s}
.fb-send:hover{filter:brightness(1.12)}
.fb-send:disabled{opacity:.6;cursor:default}
.fb-msg{font-size:11.5px;font-weight:600;line-height:1.35}
.fb-msg.ok{color:#1f8f4d}
.fb-msg.bad{color:var(--red)}
#home .home-hero .langsw{background:none;border-color:transparent}
#home .home-hero .langsw a{color:#39424e}
#home .home-hero .langsw a.active{background:#243b53;color:#fff}
#home .home-hero .langsw a:hover:not(.active){background:#f2f4f6;color:var(--ink)}
#home .hero-head{position:relative;z-index:6;text-align:left;padding:20px 0 0 28px;pointer-events:none}
#home .hero-head h1{font-size:clamp(56px,10vw,118px);margin:0;font-weight:800;letter-spacing:1px;text-shadow:0 3px 26px rgba(0,0,0,.6)}
#home .hero-head h1 b{color:#fff;font-weight:800}
#home .hero-head h1 .fF{color:#57cce4;text-shadow:0 0 12px rgba(87,204,228,.9),0 0 26px rgba(87,204,228,.6),0 2px 24px rgba(0,0,0,.5)}
#home .hero-head h1 .fT{color:#ffd45c;text-shadow:0 0 12px rgba(255,212,92,.9),0 0 26px rgba(255,212,92,.6),0 2px 24px rgba(0,0,0,.5)}
#home .hero-head h1 .fE{color:#ff9b57;text-shadow:0 0 12px rgba(255,155,87,.9),0 0 26px rgba(255,155,87,.6),0 2px 24px rgba(0,0,0,.5)}
#home .hero-head h1 .fM{color:#ff6d60;text-shadow:0 0 12px rgba(255,109,96,.95),0 0 26px rgba(255,109,96,.65),0 2px 24px rgba(0,0,0,.5)}
@keyframes ftemglow{0%,100%{filter:brightness(1)}50%{filter:brightness(1.28)}}
#home .hero-logo-lnk{pointer-events:auto;display:inline-block;cursor:pointer}
#home .hero-logo{display:block;margin:6px 0 0 4px;width:clamp(104px,15vw,168px);height:auto;filter:drop-shadow(0 1px 6px rgba(255,255,255,.65));transition:transform .15s}
#home .hero-logo-lnk:hover .hero-logo{transform:translateY(-1px)}
.constellation{position:absolute;inset:0;z-index:3;will-change:transform;transition:transform .3s ease-out}
.clines{position:absolute;inset:0;width:100%;height:100%;pointer-events:none}
.clines .cl{fill:none;stroke:rgba(255,255,255,.30);stroke-width:1.3;stroke-linecap:round;stroke-dasharray:5 9;animation:flow 24s linear infinite}
.clines .cl2{stroke:rgba(255,255,255,.55);stroke-width:1.4;stroke-linecap:round}
@keyframes flow{to{stroke-dashoffset:-160}}
.node{position:absolute;transform:translate(-50%,-50%);text-decoration:none;padding:12px;line-height:0;
  animation:nodeIn .6s ease both;animation-delay:var(--d,0ms)}
@keyframes nodeIn{from{opacity:0;transform:translate(-50%,-50%) scale(.3)}to{opacity:1;transform:translate(-50%,-50%) scale(1)}}
.node .dot{display:block;width:13px;height:13px;border-radius:50%;position:relative;transition:transform .22s ease;
  background:conic-gradient(from 0deg,#57cce4,#ffd45c,#ff9b57,#ff6d60,#57cce4);
  box-shadow:0 0 0 1.5px rgba(255,255,255,.7),0 0 11px 3px rgba(255,255,255,.4),0 0 24px 8px rgba(255,150,80,.42);
  animation:spin 7s linear infinite}
.node .dot::after{content:"";position:absolute;inset:-4px;border-radius:50%;animation:twk 3.2s ease-in-out infinite;pointer-events:none}
@keyframes spin{to{transform:rotate(360deg)}}
@keyframes twk{0%,100%{box-shadow:0 0 6px 1px rgba(255,255,255,.22);opacity:.7}50%{box-shadow:0 0 16px 5px rgba(255,190,120,.5);opacity:1}}
.node{cursor:pointer}
.node:hover,.node:focus-visible{z-index:9;outline:none}
/* Klick-Popup: Athlet:innen-Weg oder Mission Swiss-Ski */
.npop{position:absolute;top:calc(100% + 6px);left:50%;transform:translate(-50%,8px);display:flex;flex-direction:column;gap:6px;width:176px;background:rgba(15,21,32,.95);backdrop-filter:blur(8px);border:1px solid rgba(255,255,255,.25);border-radius:12px;padding:10px;opacity:0;pointer-events:none;transition:opacity .18s,transform .18s;z-index:14}
.node.up .npop{top:auto;bottom:calc(100% + 6px);transform:translate(-50%,-8px)}
.node.open{z-index:13}
.node.open .npop{opacity:1;pointer-events:auto;transform:translate(-50%,0)}
.node.edge-l .npop{left:0;right:auto;transform:translateY(8px)}
.node.edge-l.up .npop{transform:translateY(-8px)}
.node.edge-l.open .npop{transform:translateY(0)}
.node.edge-r .npop{left:auto;right:0;transform:translateY(8px)}
.node.edge-r.up .npop{transform:translateY(-8px)}
.node.edge-r.open .npop{transform:translateY(0)}
.node.open .nhover,.node.open .nlabel{opacity:0!important}
.npop a{display:block;text-align:center;background:rgba(255,255,255,.10);color:#fff;text-decoration:none;font-size:12.5px;font-weight:700;border:1px solid rgba(255,255,255,.22);border-radius:8px;padding:8px 10px;line-height:1.25}
.npop a:hover{background:var(--red);border-color:var(--red)}
/* Mission-Iframe-Overlay */
.mmodal{position:fixed;inset:0;z-index:300;background:rgba(8,12,20,.78);display:flex;align-items:center;justify-content:center;padding:18px}
.mm-box{width:min(1240px,96vw);height:min(880px,92vh);background:#fff;border-radius:14px;overflow:hidden;display:flex;flex-direction:column;box-shadow:0 24px 70px rgba(0,0,0,.45)}
.mm-bar{display:flex;align-items:center;gap:10px;padding:calc(8px + env(safe-area-inset-top,0px)) 12px 8px;background:rgba(255,255,255,.95);color:var(--ink);border-bottom:1px solid var(--line)}
.mm-bar .mm-ext{color:var(--ink);border-color:rgba(29,38,48,.25)}
.mm-bar .mm-ext:hover{background:#f2f4f6}
.mm-bar .mm-x{color:#98a1ad}
.mm-bar .mm-x:hover{color:var(--red)}
[data-theme="dark"] .mm-bar{background:#1d2630;color:#fff;border-bottom-color:transparent}
[data-theme="dark"] .mm-bar .mm-ext{color:#fff;border-color:rgba(255,255,255,.4)}
[data-theme="dark"] .mm-bar .mm-x{color:rgba(255,255,255,.8)}
.mm-frame{opacity:0;transition:opacity .3s ease;background:#fff}
.mm-frame.ld{opacity:1}
.mm-t{font-weight:800;font-size:13px;flex:1;overflow:hidden;text-overflow:ellipsis;white-space:nowrap}
.mm-ext{color:#fff;text-decoration:none;font-weight:700;font-size:12px;padding:4px 10px;border:1px solid rgba(255,255,255,.4);border-radius:16px;white-space:nowrap}
.mm-ext:hover{background:rgba(255,255,255,.15)}
.mm-x{background:none;border:none;color:#fff;font-size:17px;cursor:pointer;padding:2px 8px;line-height:1}
.mm-x:hover{color:var(--talent)}
.mm-frame{flex:1;border:0;width:100%;background:#fff}
@media(max-width:700px){.mmodal{padding:0}.mm-box{width:100vw;height:100vh;border-radius:0}}
.node:hover .dot,.node:focus-visible .dot{transform:scale(1.45)}
.node .nlabel{position:absolute;top:calc(100% + 5px);left:50%;transform:translateX(-50%);
  font-size:13.5px;font-weight:700;color:#fff;text-align:center;line-height:1.25;letter-spacing:.02em;
  text-shadow:0 1px 8px rgba(0,0,0,.92),0 0 4px rgba(0,0,0,.7);pointer-events:none;transition:opacity .18s}
.node.up .nlabel{top:auto;bottom:calc(100% + 5px)}
.node:hover .nlabel,.node:focus-visible .nlabel{opacity:0}
.node .nhover{position:absolute;top:calc(100% - 2px);left:50%;transform:translate(-50%,-8px);
  display:flex;flex-direction:column;align-items:center;gap:5px;width:124px;
  opacity:0;pointer-events:none;transition:opacity .22s,transform .22s}
.node.up .nhover{top:auto;bottom:calc(100% - 2px);transform:translate(-50%,8px)}
.node:hover .nhover,.node:focus-visible .nhover{opacity:1;transform:translate(-50%,0)}
.node .nicon{width:74px;height:74px;object-fit:contain;border-radius:16px;filter:drop-shadow(0 3px 12px rgba(0,0,0,.55))}
.node .nhover .nname{font-size:12.5px;font-weight:800;color:#fff;text-align:center;line-height:1.2;text-shadow:0 1px 8px rgba(0,0,0,.92)}
.scrolldown{position:absolute;bottom:14px;left:50%;transform:translateX(-50%);z-index:8;color:rgba(255,255,255,.85);font-size:24px;line-height:1;background:none;border:none;cursor:pointer;padding:6px 14px;animation:bob 1.8s ease-in-out infinite}
.scrolldown:hover{color:#fff}
@keyframes bob{0%,100%{transform:translateX(-50%) translateY(0)}50%{transform:translateX(-50%) translateY(6px)}}
@media(prefers-reduced-motion:reduce){
*,*::before,*::after{animation-duration:.001ms!important;animation-iteration-count:1!important;transition-duration:.001ms!important;scroll-behavior:auto!important}
.node .dot{animation:none!important}.node .dot::after{animation:none!important}.clines .cl,.clines .cl2{animation:none!important}.scrolldown{animation:none!important}
}
.home-info{max-width:980px;margin:0 auto;padding:42px 24px 30px}
.ctext{display:contents}
/* FTEM-Zonen in der echten Bergsilhouette (SVG); Labels im SVG = immer exakt auf der Zone */
.heromt{position:absolute;inset:0;width:100%;height:100%;z-index:1;pointer-events:none}
/* 3D-FTEM-Knoepfe (Wiedererkennung zur alten Landingpage) */
.fbtns{position:absolute;inset:0;z-index:6;pointer-events:none}
.fbtnw{pointer-events:auto;position:absolute;transform:translateX(-50%);background:none;border:none;padding:0;cursor:pointer;text-align:center;font:inherit}
/* Helle Karten (Feedback Wala): weisse abgerundete Knoepfe, Buchstabe in der
   FTEM-Phasenfarbe, farbiger Schimmer; Position/Groesse unveraendert */
.fb3d{display:flex;flex-direction:column;align-items:center;justify-content:center;gap:3px;margin:0 auto;border-radius:20%;font-weight:800;line-height:1;letter-spacing:1px;padding:10px 8px 9px;
  background:rgba(255,255,255,.93);border:1.5px solid currentColor;
  backdrop-filter:blur(4px);-webkit-backdrop-filter:blur(4px);
  box-shadow:0 12px 34px -6px color-mix(in srgb,currentColor 55%,transparent),0 2px 8px rgba(29,38,48,.10),inset 0 1px 0 rgba(255,255,255,.85);
  transition:transform .28s cubic-bezier(.2,.8,.3,1.15),box-shadow .28s ease,border-color .28s ease}
.fb-f{color:var(--found)}
.fb-t{color:var(--talent)}
.fb-e{color:var(--elite)}
.fb-m{color:var(--mast)}
/* Hover/Fokus: kraeftigerer farbiger Schimmer am aktiven Knopf */
.fbtns.hv-f .w-f .fb3d{box-shadow:0 0 0 3px rgba(31,143,166,.30),0 16px 40px -6px rgba(31,143,166,.65),0 2px 8px rgba(29,38,48,.10)}
.fbtns.hv-t .w-t .fb3d{box-shadow:0 0 0 3px rgba(226,169,0,.30),0 16px 40px -6px rgba(226,169,0,.65),0 2px 8px rgba(29,38,48,.10)}
.fbtns.hv-e .w-e .fb3d{box-shadow:0 0 0 3px rgba(232,119,46,.30),0 16px 40px -6px rgba(232,119,46,.65),0 2px 8px rgba(29,38,48,.10)}
.fbtns.hv-m .w-m .fb3d{box-shadow:0 0 0 3px rgba(213,43,30,.30),0 16px 40px -6px rgba(213,43,30,.65),0 2px 8px rgba(29,38,48,.10)}
.w-f{left:26%;top:68%}.w-t{left:38.5%;top:52%}.w-e{left:51%;top:37%}.w-m{left:63.5%;top:24%}
.fb3d .fl{font-style:normal;display:block}
.w-f .fb3d{width:146px}.w-f .fl{font-size:58px}
.w-t .fb3d{width:146px}.w-t .fl{font-size:58px}
.w-e .fb3d{width:102px}.w-e .fl{font-size:38px}
.w-m .fb3d{width:80px}.w-m .fl{font-size:28px}
.fbl{display:block;font-size:14.5px;font-weight:800;color:var(--ink);letter-spacing:.02em;line-height:1.25}
.fbl small{display:block;font-size:12px;font-weight:700;color:var(--mut)}
.w-e .fbl{font-size:12.5px}.w-e .fbl small{font-size:10.5px}
.w-m .fbl{font-size:11px}.w-m .fbl small{font-size:9.5px}
/* Hover/Fokus: nur der eigene Knopf waechst (die anderen bleiben ruhig) */
.fbtns.hv-f .w-f .fb3d,.fbtns.hv-t .w-t .fb3d,.fbtns.hv-e .w-e .fb3d,.fbtns.hv-m .w-m .fb3d{transform:scale(1.12)}
.fbtnw:focus-visible .fb3d{outline:3px solid rgba(31,143,166,.85);outline-offset:3px}
@media(max-width:760px){
  /* etwas hoeher, damit der F-Knopf nicht mit dem Athlet:innen-Weg-Knopf kollidiert */
  /* deutlich entzerrt: keine Ueberlappungen mehr */
  .w-f{left:15%;top:53%}.w-t{left:44%;top:46%}.w-e{left:67%;top:38%}.w-m{left:87%;top:31%}
  .w-f .fb3d{width:94px}.w-f .fl{font-size:33px}
  .w-t .fb3d{width:94px}.w-t .fl{font-size:33px}
  .w-e .fb3d{width:68px}.w-e .fl{font-size:23px}
  .w-m .fb3d{width:57px}.w-m .fl{font-size:18px}
  .fbl{font-size:9.5px}.fbl small{font-size:8px}
  .w-e .fbl{font-size:9px}.w-m .fbl{font-size:8.5px}
}
/* Breite, flache Fenster: Titel+Logo kompakter, damit sie den Gipfel nicht ueberlappen */
@media(min-aspect-ratio:19/10){
  #home .hero-logo{width:clamp(78px,8.5vw,116px);margin-top:4px}
}
.spmodal{position:fixed;inset:0;z-index:115;background:rgba(8,12,20,.68);backdrop-filter:blur(3px);display:flex;align-items:center;justify-content:center;padding:18px}
.sp-box{width:min(760px,94vw);max-height:90vh;overflow:auto;background:var(--bg);border-radius:14px;box-shadow:0 24px 70px rgba(0,0,0,.45)}
.sp-bar{display:flex;align-items:center;justify-content:space-between;padding:10px 15px;background:#1d2630;color:#fff;font-weight:800;font-size:13px;letter-spacing:.06em}
.sp-x{background:none;border:none;color:#fff;font-size:17px;cursor:pointer;line-height:1}
.sp-x:hover{color:var(--talent)}
.sp-grid{display:grid;grid-template-columns:repeat(auto-fill,minmax(200px,1fr));gap:10px;padding:14px}
.sp-grid a{display:flex;align-items:center;gap:10px;background:#fff;border:1px solid var(--line);border-radius:10px;padding:9px 12px;text-decoration:none;color:var(--ink)}
.sp-grid a:hover{border-color:var(--red)}
.sp-grid a b{font-size:13px}
.sp-grid img,.sp-grid .spcode{width:34px;height:34px;border-radius:50%;object-fit:cover;flex:none}
.sp-grid .spcode{display:flex;align-items:center;justify-content:center;background:var(--red);color:#fff;font-size:10px;font-weight:800}
.adminlink{text-align:center;margin-top:26px}
.adminlink a{display:inline-flex;opacity:.42;text-decoration:none;transition:opacity .16s,transform .16s}
.adminlink a:hover{opacity:1;transform:translateY(-1px)}
/* Fusszeile Startseite: Schloss unsichtbar, aber klickbar (Admins kennen die
   Stelle); per Tastatur-Fokus sichtbar (Zugaenglichkeit). */
.bb-tools .adminlink a{opacity:0}
.bb-tools .adminlink a:hover{opacity:0;transform:none}
.bb-tools .adminlink a:focus-visible{opacity:1}
.adminlink svg{width:22px;height:22px}
/* Meeting-Paket: Hero-Buttons, Overlays, Titel-Dropdown, Steady, Mobile-Header */
.homesport{font:inherit;font-size:13.5px;font-weight:700;color:#fff;background:rgba(15,21,32,.55);border:1px solid rgba(255,255,255,.42);border-radius:9px;padding:9px 14px;backdrop-filter:blur(6px);width:100%;cursor:pointer;text-shadow:0 1px 4px rgba(0,0,0,.4)}
.homesport{color-scheme:dark}
.homesport option{color:#1d2630;background:#fff}
.hero-top-r{position:absolute;top:calc(16px + env(safe-area-inset-top,0px));right:18px;z-index:7}
@media(display-mode:standalone){
  #home .home-hero::before{content:"";position:absolute;top:0;left:0;right:0;height:calc(env(safe-area-inset-top,0px) + 10px);background:linear-gradient(rgba(20,26,34,.5),rgba(20,26,34,0));z-index:6;pointer-events:none}
}
.news-btn{background:var(--red);color:#fff;border:none;border-radius:8px;padding:6px 15px;font-size:11.5px;font-weight:800;letter-spacing:.04em;cursor:pointer}
.news-btn:hover{filter:brightness(1.12)}
.hero-top-r{display:flex;flex-direction:column;align-items:stretch;gap:8px;width:265px}
.info-btn{font:inherit;background:rgba(15,21,32,.55);border:1px solid rgba(255,255,255,.42);color:#fff;font-weight:800;font-size:11.5px;border-radius:8px;padding:6px 13px;cursor:pointer;backdrop-filter:blur(6px);text-shadow:0 1px 4px rgba(0,0,0,.4)}
.info-btn:hover{background:var(--red);border-color:var(--red)}
.hero-cta{display:flex;gap:10px;justify-content:center;margin-top:14px;pointer-events:auto}
.hcta{font:inherit;background:rgba(255,255,255,.14);border:1px solid rgba(255,255,255,.32);color:#fff;font-weight:800;font-size:13px;border-radius:20px;padding:8px 17px;cursor:pointer;backdrop-filter:blur(6px);text-decoration:none}
.hcta:hover{background:var(--red);border-color:var(--red)}
.hcta-sec{background:rgba(255,255,255,.07)}
.imodal{position:fixed;inset:0;z-index:290;background:rgba(8,12,20,.68);backdrop-filter:blur(3px);display:flex;align-items:center;justify-content:center;padding:18px}
.im-box{width:min(900px,94vw);max-height:92vh;max-height:92svh;background:var(--bg);border-radius:14px;overflow:hidden;display:flex;flex-direction:column;box-shadow:0 24px 70px rgba(0,0,0,.45)}
.imodal.wide{background:rgba(8,12,20,.35)}
.imodal.wide .im-box{width:fit-content;min-width:min(640px,94vw);max-width:min(1300px,96vw);
  background:rgba(240,244,248,.58);backdrop-filter:blur(16px) saturate(1.15);-webkit-backdrop-filter:blur(16px) saturate(1.15);
  border:1.5px solid rgba(255,255,255,.55)}
.imodal.wide .im-body .ph-sum.ph-wide{max-width:none}
.imodal.wide .ps-theme{background:rgba(255,255,255,.6)}
.imodal.wide .ps-cols{grid-template-columns:repeat(var(--nc,1),minmax(220px,258px))}
[data-theme="dark"] .imodal.wide .im-box{background:rgba(20,30,44,.66);border-color:rgba(255,255,255,.18)}
[data-theme="dark"] .imodal.wide .ps-theme{background:rgba(23,34,49,.72)}
/* Stufen-Popup: standardmaessig nur so hoch wie noetig; waechst beim Ausklappen */
.imodal.wide .im-box.grown{height:92vh;height:92svh}
.im-bar{display:flex;align-items:center;gap:10px;padding:calc(9px + env(safe-area-inset-top,0px)) 14px 9px;background:rgba(255,255,255,.95);color:var(--ink);border-bottom:1px solid var(--line)}
.im-t{font-weight:800;font-size:13px;flex:1}
.im-x{background:none;border:none;color:#98a1ad;font-size:17px;cursor:pointer;padding:2px 8px;line-height:1}
.ft-hint{position:fixed;z-index:2147482500;width:min(300px,calc(100vw - 24px));background:#fff;color:#1d2630;border-radius:14px;box-shadow:0 12px 32px rgba(0,0,0,.22);padding:12px 14px 14px;font-size:13px;line-height:1.45;animation:fthIn .35s ease}
.ft-hint:before{content:"";position:absolute;width:14px;height:14px;background:inherit;transform:rotate(45deg);left:var(--ax,40px);margin-left:-7px}
.ft-hint.below:before{top:-7px}.ft-hint.above:before{bottom:-7px}
.ft-hint b{display:block;font-size:14px;margin:0 22px 2px 0}
.ft-hint .fh-act{display:flex;gap:8px;margin-top:10px;flex-wrap:wrap}
.ft-hint .fh-act button{font:inherit;font-size:12.5px;font-weight:700;border-radius:999px;padding:6px 12px;cursor:pointer;border:1px solid #d5dbe2;background:#fff;color:#1d2630}
.ft-hint .fh-act button.pri{background:#d52b1e;border-color:#d52b1e;color:#fff}
.ft-hint .fh-x{position:absolute;top:6px;right:8px;border:0;background:none;color:#98a1ad;font-size:17px;line-height:1;padding:2px 6px;cursor:pointer}
.ft-hint .fh-bar{position:absolute;left:14px;right:14px;bottom:6px;height:2px;border-radius:2px;background:#eef1f4;overflow:hidden}
.ft-hint .fh-bar i{display:block;height:100%;width:100%;background:#d52b1e;transform-origin:left;animation:fthBar linear forwards;animation-duration:var(--dur,6s)}
.ft-hint.paused .fh-bar i{animation-play-state:paused}
.ft-hint .fh-s{display:none}
@media (max-width:560px){.ft-hint .fh-l{display:none}.ft-hint .fh-s{display:inline}}
@keyframes fthIn{from{opacity:0;transform:translateY(-6px)}to{opacity:1;transform:none}}
@keyframes fthBar{from{transform:scaleX(1)}to{transform:scaleX(0)}}
.gd-btn.fh-pulse{box-shadow:0 0 0 3px rgba(213,43,30,.35),0 4px 14px rgba(29,38,48,.10)}
[data-theme="dark"] .ft-hint{background:#1d2633;color:#e6ebf1}
[data-theme="dark"] .ft-hint .fh-act button{background:#1d2633;color:#e6ebf1;border-color:#3a4554}
[data-theme="dark"] .ft-hint .fh-act button.pri{background:#d52b1e;border-color:#d52b1e;color:#fff}
[data-theme="dark"] .ft-hint .fh-bar{background:#3a4554}
.tour-dim{position:fixed;left:0;top:0;z-index:2147483000;width:100%;height:100%;pointer-events:auto;overflow:visible}
.tour-ring{position:fixed;z-index:2147483001;border:2px solid #fff;border-radius:14px;box-shadow:0 0 0 4px rgba(213,43,30,.85);pointer-events:none;transition:all .25s ease}
.tour-ring.sub{box-shadow:0 0 0 3px rgba(213,43,30,.55);border-style:dashed}
.spsel-bg{position:fixed;inset:0;z-index:2147482000;background:rgba(15,22,32,.38);backdrop-filter:blur(2px);-webkit-backdrop-filter:blur(2px);display:flex;align-items:center;justify-content:center;padding:16px}
.spsel{width:min(720px,100%);max-height:calc(100vh - 32px);overflow:auto;background:#fff;color:#1d2630;border-radius:18px;box-shadow:0 24px 60px rgba(0,0,0,.28);padding:22px 22px 16px}
.spsel h2{margin:0;font-size:20px;font-weight:800}
.spsel .sub{margin:4px 0 16px;font-size:13.5px;color:#5f6b78}
.spsel .tiles{display:grid;grid-template-columns:repeat(4,1fr);gap:8px}
.spsel .tile{display:flex;flex-direction:column;align-items:center;justify-content:center;gap:6px;padding:12px 6px;border:1px solid #e3e8ee;border-radius:12px;background:#f7f9fb;cursor:pointer;font:inherit;font-size:12.5px;font-weight:700;color:#1d2630;text-align:center;min-height:86px;line-height:1.25}
.spsel .tile img{width:34px;height:34px;object-fit:contain}
.spsel .tile:hover,.spsel .tile:focus-visible{border-color:#d52b1e;background:#fff;box-shadow:0 6px 18px rgba(213,43,30,.18);outline:none}
.spsel .foot{display:flex;justify-content:space-between;align-items:center;gap:10px;margin-top:16px;font-size:12px;color:#8a93a0}
.spsel .later{font:inherit;font-size:13px;font-weight:600;color:#5f6b78;background:none;border:0;cursor:pointer;padding:6px 4px}
[data-theme="dark"] .spsel{background:#1d2633;color:#e6ebf1}
[data-theme="dark"] .spsel .sub,[data-theme="dark"] .spsel .later{color:#aeb8c6}
[data-theme="dark"] .spsel .tile{background:#253041;border-color:#3a4554;color:#e6ebf1}
[data-theme="dark"] .spsel .tile img{filter:invert(1) brightness(1.4)}
[data-theme="dark"] .spsel .tile:hover{background:#2c394d}
@media (max-width:560px){.spsel .tiles{grid-template-columns:repeat(3,1fr);gap:6px}.spsel{padding:16px 14px 10px}.spsel h2{font-size:18px}.spsel .sub{font-size:12.5px;margin-bottom:10px}.spsel .tile{min-height:64px;padding:8px 4px;font-size:11px;gap:4px}.spsel .tile img{width:26px;height:26px}.spsel .foot{margin-top:10px}}
.tour-tip{position:fixed;z-index:2147483002;width:min(340px,calc(100vw - 24px));background:#fff;color:#1d2630;border-radius:14px;box-shadow:0 14px 40px rgba(0,0,0,.28);padding:14px 16px 12px;font-size:13.5px;line-height:1.5;transition:top .25s ease,left .25s ease}
.tour-tip:before{content:"";position:absolute;width:14px;height:14px;background:inherit;transform:rotate(45deg);left:var(--ax,30px);margin-left:-7px}
.tour-tip.below:before{top:-7px}.tour-tip.above:before{bottom:-7px}.tour-tip.noarrow:before{display:none}
.tour-tip .tt-step{font-size:11px;font-weight:800;letter-spacing:.04em;color:#d52b1e;text-transform:uppercase}
.tour-tip h3{margin:2px 0 4px;font-size:15.5px}
.tour-tip p{margin:0}
.tour-tip .tt-act{display:flex;align-items:center;gap:8px;margin-top:12px}
.tour-tip .tt-dots{display:flex;gap:5px;margin-right:auto}
.tour-tip .tt-dots i{width:7px;height:7px;border-radius:9px;background:#d5dbe2}
.tour-tip .tt-dots i.on{background:#d52b1e}
.tour-tip button{font:inherit;font-size:13px;font-weight:700;border-radius:999px;padding:7px 14px;cursor:pointer;border:1px solid #d5dbe2;background:#fff;color:#1d2630}
.tour-tip button.tt-go{background:#d52b1e;border-color:#d52b1e;color:#fff}
.tour-tip button.tt-skip{border:0;background:none;color:#697080;font-weight:600;padding:7px 6px}
@media (max-width:480px){.tour-tip{font-size:12.5px;line-height:1.42;padding:11px 13px 10px}.tour-tip h3{font-size:14.5px}.tour-tip .tt-act{margin-top:9px}.tour-tip button{padding:6px 12px;font-size:12.5px}}
[data-theme="dark"] .tour-tip{background:#1d2633;color:#e6ebf1}
[data-theme="dark"] .tour-tip button{background:#1d2633;color:#e6ebf1;border-color:#3a4554}
[data-theme="dark"] .tour-tip button.tt-go{background:#d52b1e;border-color:#d52b1e;color:#fff}
[data-theme="dark"] .tour-tip .tt-dots i{background:#3a4554}
[data-theme="dark"] .tour-tip .tt-dots i.on{background:#d52b1e}
.gd-btn svg{width:20px;height:20px;fill:none;stroke:currentColor;stroke-width:1.8;stroke-linecap:round;stroke-linejoin:round}
.im-x:hover{color:var(--red)}
[data-theme="dark"] .im-bar{background:#1d2630;color:#fff;border-bottom-color:transparent}
[data-theme="dark"] .im-x{color:rgba(255,255,255,.75)}
[data-theme="dark"] .im-x:hover{color:var(--talent)}
.im-body{padding:16px;overflow:auto;position:relative}
.im-body .news-h{display:none}
.im-body .ftem-info{margin-top:0}
.mlist{display:grid;grid-template-columns:repeat(auto-fill,minmax(210px,1fr));gap:10px}
.mlist .mission-item{display:block;text-align:center;background:var(--card);border:1px solid var(--line);border-radius:10px;padding:13px 10px;font-weight:800;font-size:13px;color:var(--ink);text-decoration:none}
.mlist .mission-item:hover{border-color:var(--red);color:var(--red)}
header.top .sportsel2{font:inherit;font-size:15px;font-weight:800;color:var(--ink);max-width:280px;padding:6px 10px;border:1px solid var(--line);border-radius:9px;background:var(--card)}
.steady{position:fixed;right:18px;bottom:74px;z-index:95;display:flex;align-items:center;gap:11px;background:var(--red);color:#fff;border:none;border-radius:36px;padding:16px 27px;font:inherit;font-size:16.5px;font-weight:800;letter-spacing:.01em;cursor:pointer;box-shadow:0 12px 32px rgba(0,0,0,.36),0 0 0 5px rgba(213,43,30,.16);animation:steadybob 3s ease-in-out infinite}
.steady:hover{filter:brightness(1.12);transform:translateY(-1px)}
@media(max-width:760px){.steady{padding:13px 21px;font-size:14.5px;bottom:66px}}
@keyframes steadybob{0%,100%{transform:translateY(0)}50%{transform:translateY(-6px)}}
body.pres .steady{display:none}
/* Versteckter Praesentationsmodus (Symbol unten wie Admin-Schloss, Passwort FTEMP) */
.preslink{text-align:center;margin-top:26px}
.presopen{background:none;border:none;font:inherit;font-size:20px;line-height:1;color:var(--mut);opacity:.42;cursor:pointer;transition:opacity .16s,transform .16s;padding:4px 8px}
.presopen:hover{opacity:1;transform:translateY(-1px)}
.presask{display:inline-flex;gap:6px;margin-left:8px;vertical-align:middle}
.presask input{font:inherit;font-size:12.5px;width:120px;padding:5px 9px;border:1px solid var(--line);border-radius:8px}
.presask input.bad{border-color:var(--red);animation:pshake .3s}
@keyframes pshake{0%,100%{transform:translateX(0)}25%{transform:translateX(-5px)}75%{transform:translateX(5px)}}
.presask .presgo{font:inherit;font-size:12.5px;font-weight:700;padding:5px 12px;border:1px solid var(--line);border-radius:8px;background:#fff;cursor:pointer}
.presask .presgo:hover{background:var(--bg)}
a.news-btn{text-decoration:none;display:inline-block;text-align:center}
/* News-Badge + News-Overlay-Metadaten */
.nbadge{display:inline-block;background:var(--red);color:#fff;border-radius:9px;padding:0 6px;margin-left:7px;font-size:10px;font-weight:800;line-height:15px;vertical-align:1px}
/* News-Box: Knopf + Teaser-Titel in einem Feld */
/* News-Box (Vorschlag 5B): breiter, groessere Schrift, CTA-Balken im FTEM-Verlauf */
.news-box{width:100%;align-self:flex-end;background:rgba(255,255,255,.94);backdrop-filter:blur(6px);border:1px solid rgba(29,38,48,.10);border-radius:14px;overflow:hidden;cursor:pointer;text-align:left;transition:border-color .15s;box-shadow:0 14px 40px rgba(29,38,48,.16)}
.news-box:hover{border-color:rgba(213,43,30,.45)}
/* Ueberschrift «News» rot, damit klar ist, dass die Box klickbar ist (Feedback) */
.news-box .nb-head{color:var(--red);font-weight:800;font-size:13.5px;letter-spacing:.03em;padding:11px 14px 3px}
/* News-Eintraege als helle Pill-Knoepfe (Feedback Bjoern) */
/* News-Eintraege mit Teaser + "Mehr lesen" (Bjoern-Mock) */
.news-box .nb-list{list-style:none;margin:2px 0 4px;padding:0 14px;color:#39424e}
.news-box .nb-list li{position:relative;padding:8px 0 8px 15px;font-size:12px}
.news-box .nb-list li+li{border-top:1px solid #eef0f3}
.news-box .nb-list li::before{content:'';position:absolute;left:2px;top:14px;width:5px;height:5px;border-radius:50%;background:var(--red)}
.news-box .nb-item{display:flex;flex-direction:column;gap:2px}
.news-box .nb-t{font-weight:800;color:var(--ink);line-height:1.3}
.news-box .nb-teaser{font-size:11px;font-weight:500;color:#5b6472;line-height:1.4;display:-webkit-box;-webkit-line-clamp:2;-webkit-box-orient:vertical;overflow:hidden}
.news-box .nb-lnk{align-self:flex-end;font-size:11px;font-weight:800;color:var(--red);text-decoration:none;letter-spacing:.01em;margin-top:2px}
.news-box .nb-lnk:hover{text-decoration:underline}
.news-box .nb-more{display:block;text-align:center;font-weight:800;font-size:12px;color:var(--red);margin:6px 14px 13px;padding:8px 14px;border:1px solid rgba(29,38,48,.14);border-radius:999px;background:#fff;box-shadow:0 2px 8px rgba(29,38,48,.06);letter-spacing:.02em;transition:background .15s,border-color .15s}
.news-box:hover .nb-more{background:#fdf3f2;border-color:rgba(213,43,30,.5)}
@media(max-width:760px),(max-width:1100px) and (orientation:portrait){
  /* Mobil + Tablet hochkant: News-Box im freien Bereich rechts unten im Panorama
     (JS setzt die exakte Hoehe knapp ueber der Fusszeile; svh ist der Startwert).
     Hochkant-Tablets brauchen das auch - sonst ueberdeckt die Box die M-Kachel. */
  .news-box{width:100%;align-self:stretch;position:absolute;right:0;top:52vh;top:52svh}
  .news-box .nb-list li:nth-child(n+3){display:none}
  .news-box .nb-more{display:none}
  .news-box .nb-teaser{display:none}
  .news-box .nb-list li{padding:6px 0 6px 15px}
  .news-box .nb-item{flex-direction:row;align-items:baseline;gap:8px}
  .news-box .nb-t{flex:1;min-width:0;white-space:nowrap;overflow:hidden;text-overflow:ellipsis;font-size:11.5px}
  .news-box .nb-lnk{align-self:auto;flex:none}
}
/* Sehr kleine Handys: nur die neueste Meldung zeigen, damit die News-Box
   zwischen Talent-Kachel und Fusszeile Platz findet. */
@media(max-width:760px) and (max-height:700px){
  .news-box .nb-list li:nth-child(n+2){display:none}
}
/* Feedback unten rechts */
/* Hamburger-Menue oben rechts */
.menu-btn,.lang-ic-btn{width:40px;height:40px;padding:0;display:inline-flex;align-items:center;justify-content:center;background:rgba(255,255,255,.92);color:var(--ink);border:1px solid rgba(29,38,48,.12);border-radius:999px;cursor:pointer;backdrop-filter:blur(6px);flex:none;box-shadow:0 4px 14px rgba(29,38,48,.10)}
.menu-btn svg,.lang-ic-btn svg{width:20px;height:20px;fill:none;stroke:currentColor;stroke-width:2;stroke-linecap:round;stroke-linejoin:round}
.menu-btn:hover,.lang-ic-btn:hover{background:#fff;border-color:rgba(29,38,48,.28)}
.lang-ic{position:relative}
.lang-ic-menu{position:absolute;top:calc(100% + 6px);left:0;z-index:9;background:rgba(255,255,255,.97);backdrop-filter:blur(8px);border:1px solid rgba(29,38,48,.10);border-radius:12px;padding:5px;box-shadow:0 12px 30px rgba(29,38,48,.20)}
.lang-ic-menu[hidden]{display:none}
.lang-ic-menu .langsw{background:none;border:none;padding:0;flex-direction:column;gap:2px}
.lang-ic-menu .langsw a{padding:6px 18px;text-align:center;border-radius:6px}
.menu-panel{position:relative;display:flex;flex-direction:column;gap:6px;width:100%;background:rgba(255,255,255,.97);backdrop-filter:blur(8px);border:1px solid rgba(29,38,48,.08);border-radius:16px;padding:30px 9px 9px;box-shadow:0 18px 50px rgba(29,38,48,.20);color:var(--ink)}
.mp-x{position:absolute;top:4px;right:7px;background:none;border:none;color:#98a1ad;font-size:18px;line-height:1;cursor:pointer;padding:3px 7px}
.mp-x:hover{color:var(--ink)}
.mp-item{font:inherit;display:block;width:100%;text-align:left;background:#fff;border:1px solid var(--line);color:var(--ink);font-weight:700;font-size:12.5px;border-radius:10px;padding:9px 12px;cursor:pointer;transition:border-color .12s,color .12s,background .12s}
.mp-item:hover{border-color:var(--red);color:var(--red);background:#fdf5f4}
.mp-app{display:none}
@media(max-width:760px){.mp-app{display:block}}
.menu-panel .fb-btn{width:100%;text-align:left;border-radius:10px;padding:9px 12px;font-size:12.5px;box-shadow:none;background:#fff;border:1px solid var(--line);color:var(--ink);letter-spacing:0}
.menu-panel .fb-btn:hover{filter:none;border-color:var(--red);color:var(--red);background:#fdf5f4}
.menu-panel .fb-panel{width:100%;background:rgba(255,255,255,.97);border:1px solid rgba(29,38,48,.10);box-shadow:0 16px 40px rgba(29,38,48,.18)}
.menu-panel .fb-text{background:#fff;border:1px solid var(--line);color:var(--ink)}
.menu-panel .fb-text::placeholder{color:#98a1ad}
.menu-panel .fb-x{color:#98a1ad}
.menu-panel .fb-x:hover{color:var(--ink)}
.mp-admin{display:flex;align-items:center;justify-content:center;gap:14px;margin:0;padding:0;border:none}
.mp-admin .presopen{display:inline-flex;padding:2px;opacity:.42}
.mp-admin .presopen:hover{opacity:1}
.mp-admin .presopen svg{width:20px;height:20px;display:block}
.mp-admin .presask{margin-left:0}
.mp-admin .presask input{width:104px}
@media(max-width:760px){
  .hero-top-r{width:232px}
  .hero-top-r .langsw a{padding:4px 7px}
  .homesport{font-size:12.5px;padding:7px 10px}
  /* Sportwahl kompakt: nur Piktogramm + Pfeil */
  .top-row{justify-content:flex-end}
  .hero-top-r .top-row .sportpick{flex:none}
  .top-row .sp-btn{width:auto;padding:9px 11px}
  .sp-btn .sp-lbl{display:none}
  .sportpick .sp-list{left:auto;right:0;min-width:230px}
  /* Admin & Praesentation nur am Laptop */
  .bb-tools .mp-admin{display:none}
  .imodal{align-items:flex-start;padding:0}
  .im-box{width:100vw;max-height:100vh;max-height:100svh;border-radius:0}
  .imodal.wide .im-box{width:100vw;height:100vh;height:100svh}
  /* Stufen-Popup: Spalten seitlich wischbar (statt verkleinert/abgeschnitten) */
  .imodal.wide .ps-secbody{overflow-x:auto;-webkit-overflow-scrolling:touch;overscroll-behavior-x:contain}
  .imodal.wide .ps-cols{grid-template-columns:repeat(var(--nc,1),minmax(210px,230px));width:max-content}
  /* iOS zoomt bei Eingabefeldern unter 16px automatisch hinein - verhindern */
  .fb-panel .fb-text{font-size:16px}
  .im-bar{padding:10px 14px;padding-top:max(10px,env(safe-area-inset-top))}
  .im-x{font-size:22px;padding:8px 12px;margin:-6px -8px -6px 0}
}
.news-upd{font-size:11px;color:var(--mut);font-weight:600;margin:-2px 0 10px}
.news-meta{display:flex;align-items:center;gap:7px;margin-bottom:4px}
.news-date{font-size:10.5px;font-weight:700;color:var(--mut);background:var(--acc-bg);border-radius:5px;padding:2px 7px}
.news-new{font-size:9.5px;font-weight:800;letter-spacing:.06em;color:#fff;background:var(--red);border-radius:5px;padding:2px 6px}
/* Feedback-Panel: Schliessen-Knopf */
.fb-panel{position:relative}
.fb-x{position:absolute;top:4px;right:6px;z-index:2;background:none;border:none;color:#98a1ad;font-size:17px;line-height:1;cursor:pointer;padding:3px 6px}
.fb-x:hover{color:var(--ink)}
.fb-panel .fb-text{margin-top:14px}
/* "Athlet:innen Weg"-Knopf oben Mitte */
.aw-cta{position:absolute;top:16px;left:50%;transform:translateX(-50%);z-index:7;display:flex;align-items:center;gap:10px}
/* Info-Knopf rechts in der Fusszeile (Teil der bb-tools) */
.aw-btn{font:inherit;display:flex;align-items:center;gap:9px;background:var(--red);border:none;color:#fff;font-weight:800;font-size:13.5px;border-radius:24px;padding:10px 21px;cursor:pointer;box-shadow:0 8px 24px rgba(213,43,30,.35);letter-spacing:.02em;transition:transform .15s,filter .15s}
.aw-btn:hover{filter:brightness(1.1);transform:translateY(-1px)}
/* "Was ist FTEM?"-Info-Knopf (ohne Beschriftung) neben dem Athlet:innen-Weg */
.aw-info{width:32px;height:32px;border-radius:50%;background:#fff;border:1.5px solid rgba(213,43,30,.55);color:var(--red);font-weight:800;font-size:14.5px;font-family:Georgia,'Times New Roman',serif;font-style:italic;cursor:pointer;box-shadow:0 2px 8px rgba(29,38,48,.12);display:flex;align-items:center;justify-content:center;line-height:1;transition:border-color .15s,background .15s}
.aw-info:hover{border-color:var(--red);background:#fdf3f2}
.top-row{display:flex;gap:8px;align-items:stretch;width:100%}
.top-row .sportpick{flex:1;min-width:0}
.sr-only{position:absolute!important;width:1px;height:1px;padding:0;margin:-1px;overflow:hidden;clip:rect(0 0 0 0);white-space:nowrap;border:0}
.sportpick{position:relative}
.sp-btn{display:flex;align-items:center;gap:9px;width:100%;font:inherit;font-size:13.5px;font-weight:700;color:var(--ink);background:rgba(255,255,255,.92);border:1px solid rgba(29,38,48,.12);border-radius:999px;padding:9px 14px;backdrop-filter:blur(6px);cursor:pointer;box-shadow:0 4px 14px rgba(29,38,48,.10)}
.sp-btn:hover{background:#fff;border-color:rgba(29,38,48,.28)}
.sp-cur-ic{display:flex;flex:none}
.sp-ic{width:19px;height:19px;flex:none;object-fit:contain}
[data-theme="dark"] .sp-opt .sp-ic{filter:invert(1) brightness(1.4)}
.sp-lbl{flex:1;min-width:0;text-align:left;overflow:hidden;text-overflow:ellipsis;white-space:nowrap}
.sp-chev{width:15px;height:15px;flex:none;fill:none;stroke:currentColor;stroke-width:2.2;stroke-linecap:round;stroke-linejoin:round;opacity:.85}
.sp-list{position:absolute;top:calc(100% + 6px);left:0;right:0;z-index:10;list-style:none;margin:0;padding:5px;max-height:58vh;overflow:auto;background:#fff;border:1px solid rgba(0,0,0,.1);border-radius:11px;box-shadow:0 16px 42px rgba(0,0,0,.32)}
.sp-list[hidden]{display:none}
.sp-opt{display:flex;align-items:center;gap:10px;padding:8px 10px;border-radius:8px;color:#1d2630;font-size:13px;font-weight:600;cursor:pointer}
.sp-opt .sp-ic{width:20px;height:20px;color:#586474}
.sp-opt:hover,.sp-opt[aria-selected="true"]{background:var(--acc-bg,#eef2f6);color:var(--red)}
.sp-opt:hover .sp-ic,.sp-opt[aria-selected="true"] .sp-ic{color:var(--red)}
[data-theme="dark"] .sp-list{background:#1c2740;border-color:rgba(255,255,255,.14)}
[data-theme="dark"] .sp-opt{color:#e7edf5}
[data-theme="dark"] .sp-opt .sp-ic{color:#aeb8c6}
header.top select,.sportsel2,select.jump,.pd-sportsel,.abar select{-webkit-appearance:none;appearance:none;background-image:url("data:image/svg+xml,%3Csvg xmlns='http://www.w3.org/2000/svg' viewBox='0 0 24 24' fill='none' stroke='%235b6672' stroke-width='2.2' stroke-linecap='round' stroke-linejoin='round'%3E%3Cpath d='M6 9l6 6 6-6'/%3E%3C/svg%3E");background-repeat:no-repeat;background-position:right 13px center;background-size:13px;padding-right:34px}
[data-theme="dark"] header.top select,[data-theme="dark"] .sportsel2,[data-theme="dark"] select.jump,[data-theme="dark"] .pd-sportsel{background-image:url("data:image/svg+xml,%3Csvg xmlns='http://www.w3.org/2000/svg' viewBox='0 0 24 24' fill='none' stroke='%23c2ccd8' stroke-width='2.2' stroke-linecap='round' stroke-linejoin='round'%3E%3Cpath d='M6 9l6 6 6-6'/%3E%3C/svg%3E")}
.mr-row{display:flex;gap:8px;align-items:center;justify-content:flex-end;flex:none}
/* ---- Filter (ersetzt "Zu Thema springen...") ---- */
.fltbtn{font:inherit;position:relative;display:inline-flex;align-items:center;gap:7px;font-size:13px;font-weight:700;color:var(--ink);background:var(--card);border:1px solid var(--line);border-radius:9px;padding:7px 14px;cursor:pointer;transition:border-color .15s,color .15s}
.fltbtn svg{width:15px;height:15px;fill:none;stroke:currentColor;stroke-width:2;stroke-linecap:round;stroke-linejoin:round}
.fltbtn:hover{border-color:var(--red);color:var(--red)}
.fltbtn .fltn{position:absolute;top:-7px;right:-7px;background:var(--red);color:#fff;font-size:10px;font-weight:800;border-radius:99px;min-width:17px;height:17px;display:inline-flex;align-items:center;justify-content:center;padding:0 4px}
.fmodal{position:fixed;inset:0;background:rgba(20,26,34,.55);display:none;align-items:flex-start;justify-content:center;padding:56px 14px;z-index:70;overflow:auto}
.fmodal.on{display:flex}
.fbox{width:min(560px,96vw);background:var(--card);border-radius:16px;box-shadow:0 30px 80px rgba(0,0,0,.35);overflow:hidden}
.fbar{display:flex;align-items:center;gap:9px;padding:12px 18px;border-bottom:1px solid var(--line)}
.fbar b{font-size:14px}
.fbar svg{width:15px;height:15px;fill:none;stroke:var(--red);stroke-width:2;stroke-linecap:round}
.fbar .fx{margin-left:auto;border:none;background:none;font-size:20px;color:#98a1ad;cursor:pointer;padding:2px 8px}
.fbar .fx:hover{color:var(--ink)}
.fsec{padding:13px 18px 4px}
.fsec .ft{font-size:10.5px;letter-spacing:.06em;text-transform:uppercase;font-weight:800;color:#8a93a0;margin-bottom:8px}
.fchips{display:flex;flex-wrap:wrap;gap:7px}
.fchip{font:inherit;font-size:12px;font-weight:800;border:1.5px solid var(--line);background:var(--card);border-radius:9px;padding:6px 0;width:44px;text-align:center;cursor:pointer;color:var(--mut)}
.fchip.pf{border-color:rgba(31,143,166,.45);color:var(--found-t,#1f8fa6)}
.fchip.pt{border-color:rgba(226,169,0,.5);color:#8a6d00}
.fchip.pe{border-color:rgba(232,119,46,.5);color:var(--elite-t,#e8772e)}
.fchip.pm{border-color:rgba(213,43,30,.45);color:var(--mast-t,#d52b1e)}
[data-theme="dark"] .fchip.pt{color:#f0c657}
.fchip.sel.pf{background:var(--found);color:#fff;border-color:var(--found)}
.fchip.sel.pt{background:var(--talent);color:#3b2e00;border-color:var(--talent)}
.fchip.sel.pe{background:var(--elite);color:#fff;border-color:var(--elite)}
.fchip.sel.pm{background:var(--mast);color:#fff;border-color:var(--mast)}
.fthemes{display:grid;grid-template-columns:1fr 1fr;gap:6px;max-height:min(44vh,330px);overflow:auto;padding-right:4px}
.fthx{display:flex;align-items:center;gap:8px;font-size:12.5px;border:1px solid var(--line);border-radius:9px;padding:7px 10px;cursor:pointer;min-width:0}
.fthx:hover{border-color:#c3ccd6}
.fthx input{accent-color:var(--red);flex:none}
.fthx span{overflow:hidden;text-overflow:ellipsis;white-space:nowrap}
.ffoot{display:flex;gap:10px;align-items:center;padding:13px 18px;border-top:1px solid var(--line);background:var(--bg)}
.freset{font:inherit;font-size:12.5px;font-weight:700;border:none;background:none;color:#8a93a0;cursor:pointer}
.freset:hover{color:var(--ink)}
.fapply{font:inherit;margin-left:auto;font-size:13px;font-weight:800;background:var(--red);color:#fff;border:none;border-radius:9px;padding:9px 22px;cursor:pointer}
.fapply:hover{filter:brightness(1.08)}
.fltinfo{display:flex;align-items:center;gap:8px;flex-wrap:wrap;background:#fdf5f4;border:1px solid rgba(213,43,30,.35);border-radius:10px;padding:8px 13px;font-size:12.5px;margin:10px 0 2px}
.fltinfo b{flex:none}
.flt-tag{background:var(--card);border:1px solid var(--line);border-radius:999px;padding:2px 10px;font-weight:700;font-size:11.5px}
.flt-clear{margin-left:auto;font:inherit;border:none;background:none;color:var(--red);font-weight:800;font-size:12px;cursor:pointer;white-space:nowrap}
[data-theme="dark"] .fltinfo{background:rgba(213,43,30,.14);border-color:rgba(240,126,114,.4)}
[data-theme="dark"] .fthx:hover{border-color:rgba(255,255,255,.3)}
@media(max-width:760px){
  .fltbtn .flt-word{display:none}
  .fltbtn{padding:7px 10px}
  .fthemes{grid-template-columns:1fr}
}
@media(max-width:760px),(max-width:1100px) and (orientation:portrait){.aw-cta{top:calc(118px + env(safe-area-inset-top,0px));left:50%;transform:translateX(-50%)}.aw-btn{font-size:13px;padding:9px 18px}}
/* schlanke Fusszeile mit Mission Swiss-Ski */
.bottombar{position:absolute;left:0;right:0;bottom:0;z-index:8;display:flex;align-items:center;gap:14px;padding:8px 18px;background:rgba(255,255,255,.82);backdrop-filter:blur(10px);border-top:1px solid rgba(29,38,48,.08)}
/* Mission Sportart links in der Fusszeile (Bjoern-Mock, Farben wie gehabt) */
.bb-mission{font:inherit;flex:none;display:flex;align-items:center;background:#fff;border:1px solid rgba(29,38,48,.14);border-radius:999px;padding:7px 16px;cursor:pointer;box-shadow:0 2px 8px rgba(29,38,48,.06);transition:border-color .15s,transform .15s}
.bb-mission b{font-size:12.5px;font-weight:700;color:var(--ink);letter-spacing:.03em;white-space:nowrap}
.bb-mission b .bb-msport{font-weight:800}
.bb-mission:hover{border-color:var(--red);transform:translateY(-1px)}
.bb-mission:hover b{color:var(--red)}
.bb-div{flex:none;width:1px;height:30px;background:rgba(29,38,48,.14)}
.bb-intro{flex:none;color:#55606d;font-size:12px;font-weight:800;letter-spacing:.03em;line-height:1.3}
.bb-links{display:flex;align-items:center;flex:1;gap:10px;flex-wrap:wrap}
.bb-app{display:none}
.bb-tools{flex:none;display:flex;align-items:center;gap:10px;margin-left:auto}
.bb-tools .bb-ftem{color:var(--red);border-color:rgba(213,43,30,.45)}
.bb-tools .bb-ftem:hover{background:#fdf3f2;color:var(--red)}
.bb-tools .presask input{width:96px}
.bb-item{font:inherit;flex:none;white-space:nowrap;background:#fff;border:1px solid rgba(29,38,48,.14);border-radius:999px;color:var(--ink);font-weight:700;font-size:12.5px;padding:7px 16px;cursor:pointer;text-decoration:none;letter-spacing:.03em;box-shadow:0 2px 8px rgba(29,38,48,.06);transition:background .15s,border-color .15s,color .15s,transform .15s}
.bb-item b{color:var(--red);font-weight:800;margin-left:4px}
.bb-item:hover{border-color:var(--red);color:var(--red);transform:translateY(-1px)}
/* Fusszeile mobil + Tablet hochkant: sauberes 2-Spalten-Raster (NACH den Grundregeln,
   damit es gewinnt). Zeile 1: Titel · Zeile 2/3: die 4 Grundlagen · Zeile 4: Mission + FTEM */
@media(max-width:760px),(max-width:1100px) and (orientation:portrait){
  .bottombar{display:grid;grid-template-columns:1fr 1fr;gap:6px;padding:10px 12px calc(10px + env(safe-area-inset-bottom))}
  .bb-div{display:none}
  .bb-intro{order:0;grid-column:1/-1;text-align:center;font-size:9.5px;line-height:1.25}
  .bb-links{display:contents}
  .bb-links .bb-item{order:1}
  .bb-item{width:100%;text-align:center;font-size:10.5px;padding:7px 8px;letter-spacing:0;white-space:nowrap;overflow:hidden;text-overflow:ellipsis;box-sizing:border-box}
  .bb-mission{order:2;width:100%;justify-content:center;text-align:center;padding:7px 8px;box-sizing:border-box;min-width:0}
  .bb-mission b{font-size:10.5px;overflow:hidden;text-overflow:ellipsis}
  .bb-tools{order:3;margin-left:0;gap:0;display:flex;min-width:0}
  .bb-tools .bb-ftem{flex:1 1 auto}
  .bb-app{display:block;order:4;grid-column:1/-1;width:auto;text-align:center}
}
.aw-btn:hover{background:var(--red);border-color:var(--red)}
.aw-btn .aw-ar{display:inline-flex;width:20px;height:20px;border-radius:50%;background:rgba(255,255,255,.25);align-items:center;justify-content:center;font-size:13px}
/* Stufen-Summary-Overlay */
.ph-sum{max-width:560px;margin:0 auto}
.ph-sum .ps-head{display:flex;align-items:center;gap:13px;margin-bottom:11px}
.ph-sum .ps-badge{flex:none;width:46px;height:46px;border-radius:12px;display:flex;align-items:center;justify-content:center;font-size:24px;font-weight:800;color:#fff;background:var(--psc,#4a5563)}
.ps-f{--psc:var(--found)}.ps-t{--psc:var(--talent)}.ps-e{--psc:var(--elite)}.ps-m{--psc:var(--mast)}
/* Stufenleiste im Stufen-Popup: dezente Karten (Variante 1) - neutraler Rand,
   Stufe im abgedunkelten Phasenton, aktive Kachel mit feinem Farbring */
.ps-stb{display:flex;gap:7px;flex-wrap:wrap;margin:0 0 14px}
/* Beim Scrollen im aufgeklappten Popup bleibt die ganze Kopfzeile
   (Titel, Beschreibung und Stufenleiste zusammen) oben fixiert */
.imodal.wide .im-body{padding-top:0}
.imodal.wide .ph-sum .ps-head{padding-top:14px}
.imodal.wide .ps-fix.has-stb{position:sticky;top:0;z-index:6;margin:0 -16px 14px;padding:0 16px 10px;
  background:rgba(240,244,248,.93);backdrop-filter:blur(10px);-webkit-backdrop-filter:blur(10px);
  border-bottom:1px solid rgba(29,38,48,.08)}
.imodal.wide .ps-fix.has-stb .ps-stb{margin:0}
.imodal.wide .ps-fix.has-stb .ps-desc{margin-bottom:12px}
[data-theme="dark"] .imodal.wide .ps-fix.has-stb{background:rgba(20,30,44,.93);border-bottom-color:rgba(255,255,255,.08)}
.ps-sb{font:inherit;display:flex;flex-direction:column;align-items:center;justify-content:center;gap:1px;min-width:50px;
  color:var(--psx,#4a5563);background:var(--card);border:1.5px solid var(--line);border-radius:11px;
  padding:6px 12px 5px;cursor:pointer;line-height:1.15;box-shadow:0 1px 3px rgba(29,38,48,.06);
  transition:border-color .15s,background .15s,box-shadow .15s}
.ps-sb b{font-weight:600;font-size:12.5px;letter-spacing:.2px}
.ps-sb small{font-size:9px;font-weight:500;color:var(--mut)}
.ps-sb:hover{border-color:#cdd5dd}
.ps-sb.on{border-color:var(--psc,#4a5563);background:var(--psbg,#f4f6f8);box-shadow:0 2px 8px color-mix(in srgb,var(--psc,#4a5563) 18%,transparent)}
.ps-f .ps-sb{--psx:#15707f;--psbg:#eff7f9}
.ps-t .ps-sb{--psx:#a37c00;--psbg:#fdfaf0}
.ps-e .ps-sb{--psx:#b05015;--psbg:#fdf4ee}
.ps-m .ps-sb{--psx:#b3160b;--psbg:#fdf1f0}
[data-theme="dark"] .ps-sb{background:#172231;border-color:rgba(255,255,255,.14);box-shadow:none}
[data-theme="dark"] .ps-sb:hover{border-color:rgba(255,255,255,.3)}
[data-theme="dark"] .ps-f .ps-sb{--psx:#7fd6e8;--psbg:#152731}
[data-theme="dark"] .ps-t .ps-sb{--psx:#f0cf72;--psbg:#25220f}
[data-theme="dark"] .ps-e .ps-sb{--psx:#f0a877;--psbg:#271c12}
[data-theme="dark"] .ps-m .ps-sb{--psx:#f09287;--psbg:#271413}
.ps-t .ps-badge{color:#3b2e00}
.ph-sum .ps-name{font-size:17px;font-weight:800}
.ph-sum .ps-rng{font-size:12px;font-weight:700;color:var(--mut)}
.ph-sum .ps-desc{font-size:13.5px;line-height:1.6;margin:0 0 15px}
.ph-sum.ph-wide{max-width:840px}
.ph-sum .ps-theme{border-left-color:#4a5563;margin-bottom:6px}
.ph-sum .ps-theme>summary{padding:8px 12px}
.ph-sum .ps-secbody{padding:4px 10px 10px}
.ph-sum .ps-desc{margin-bottom:14px}
.ph-sum .ps-cols{display:grid;grid-template-columns:repeat(auto-fit,minmax(160px,1fr));gap:8px}
.ph-sum .ps-col{background:rgba(255,255,255,.88);border:1px solid rgba(255,255,255,.75);border-radius:9px;padding:0;font-size:11.5px;line-height:1.5;min-width:0;overflow:hidden}
.ph-sum .ps-col .cwrap{font-size:11.5px;line-height:1.5;color:#33404d;overflow-wrap:anywhere;padding:8px 11px 10px}
[data-theme="dark"] .ph-sum .ps-col{background:rgba(23,34,49,.85);border-color:rgba(255,255,255,.12)}
[data-theme="dark"] .ph-sum .ps-col .cwrap{color:#c2ccd8}
.ps-f .ps-col{--zc:#0d5e6e;--zbg:#e1f0f3}
.ps-t .ps-col{--zc:#8a6a00;--zbg:#f7edcf}
.ps-e .ps-col{--zc:#a8511a;--zbg:#f8e2d3}
.ps-m .ps-col{--zc:#9c1d14;--zbg:#f6dcd8}
.ph-sum .ps-st{display:flex;flex-direction:column;align-items:center;justify-content:center;gap:1px;
  background:var(--psc,#4a5563);color:#fff;font-weight:800;font-size:13.5px;text-align:center;padding:6px 6px}
.ph-sum .ps-st i{font-style:normal;color:rgba(255,255,255,.92);font-weight:600;font-size:9px;margin-left:0}
.ps-t .ps-st{color:#3b2e00}.ps-t .ps-st i{color:rgba(59,46,0,.85)}
.ph-sum .ps-desc{white-space:pre-line}
.ph-sum .ps-sec+.aw-go,.ph-sum .ps-sec:last-of-type{margin-bottom:14px}
.ph-sum .aw-go{font:inherit;font-size:13px;font-weight:800;color:#fff;background:var(--red);border:none;border-radius:9px;padding:10px 18px;cursor:pointer}
.ph-sum .aw-go:hover{filter:brightness(1.12)}
.fi-links{margin-top:16px}
/* Zebra im Darkmode: leicht aufhellen statt abdunkeln */
[data-theme="dark"] .grid .r:nth-child(odd):not(.head) .cell,[data-theme="dark"] .grid .r:nth-child(odd):not(.head) .rl{background-image:linear-gradient(rgba(255,255,255,.045),rgba(255,255,255,.045)),var(--mg)}
/* Themen ohne Stufen-Kacheln (nohead): leeres Beschriftungsfeld ausblenden */
.theme.nohd .rl.nolbl{display:none}
/* nohd: eine Spalte in Containerbreite statt 10-Spalten-Raster */
.theme.nohd .grid{min-width:0}
.theme.nohd .r{display:block}
.theme.nohd .c.cell{width:auto;background:var(--card)!important;background-image:none!important}
@media(max-width:760px){
  .aw-btn{font-size:12px;padding:8px 16px}
}
/* Praesentations-Deck (Vollbild-Folien) */
.presdeck{position:fixed;inset:0;z-index:200;background:var(--bg);display:flex;flex-direction:column}
.pd-top{display:flex;align-items:center;gap:14px;padding:9px 16px;background:#1d2630;color:#fff;flex:none}
.pd-name{font-weight:800;font-size:15px;flex:1;min-width:0;white-space:nowrap;overflow:hidden;text-overflow:ellipsis}
.pd-sportsel{font:inherit;font-size:13px;font-weight:700;padding:6px 10px;border-radius:8px;border:none;background:#2a3644;color:#fff;cursor:pointer}
.pd-count{font-size:12.5px;font-weight:700;opacity:.75}
.pd-x{background:none;border:none;color:#fff;font-size:22px;cursor:pointer;padding:2px 8px;line-height:1}
.pd-x:hover{color:var(--talent)}
.pd-body{flex:1;overflow:auto;padding:34px 7vw 70px}
.pd-body.pd-hasifr{padding:0;overflow:hidden}
.pd-ifr{display:block;width:100%;height:100%;border:0;background:#fff}
.pd-body .ftem-info{max-width:1100px;margin:0 auto}
.pd-body .ftem-info h2{font-size:26px}
.pd-body .ftem-info .lead{font-size:16px;line-height:1.65}
.pd-body .fwd-h{font-size:14px}
.pd-body .fwd p{font-size:13px;line-height:1.55}
.pd-body .ph-sum,.pd-body .ph-sum.ph-wide{max-width:1200px;margin:0 auto}
.pd-body .ph-sum .ps-name{font-size:26px}
.pd-body .ph-sum .ps-rng{font-size:14px}
.pd-body .ph-sum .ps-badge{width:56px;height:56px;font-size:29px}
.pd-body .ph-sum .ps-desc{font-size:16.5px;line-height:1.6}
.pd-body .ph-sum .ps-col .cwrap{font-size:12.5px}
.pd-body .ph-sum .tt{font-size:15px}
.pd-body .aw-go{display:none}
.pd-body .fi-links{display:flex;justify-content:center;gap:14px;flex-wrap:wrap;margin-top:22px}
.pd-body .fi-links .mission-item{flex:0 0 auto;min-width:210px;padding:15px 22px;font-size:13.5px}
.pd-web{max-width:1050px;margin:0 auto}
.pd-web h2{font-size:26px;margin:0 0 6px}
.pd-web .lead{color:var(--mut);font-size:16px;margin:0 0 22px}
.pd-web .lead b{color:var(--ink)}
.pd-feats{display:grid;grid-template-columns:1fr;gap:12px;max-width:640px}
.pd-feats .fwd{padding:13px 15px}
.pdw{font:inherit;text-align:left;width:100%;cursor:pointer;appearance:none;-webkit-appearance:none;transition:transform .14s,box-shadow .14s}
.pdw:hover{transform:translateY(-2px);box-shadow:0 8px 20px rgba(0,0,0,.10)}
.pd-awslide{max-width:900px;margin:16vh auto 0;text-align:center}
.pd-awslide h2{font-size:32px;margin:0 0 12px}
.pd-awslide p{font-size:15px;color:var(--mut)}
.pd-prev,.pd-next{position:fixed;top:50%;transform:translateY(-50%);z-index:201;width:46px;height:46px;border-radius:50%;border:1px solid var(--line);background:var(--card);color:var(--ink);font-size:26px;line-height:1;cursor:pointer;box-shadow:0 4px 14px rgba(0,0,0,.18)}
.presdeck[hidden]~.pd-prev{display:none}
.pd-prev{left:12px}.pd-next{right:12px}
.pd-prev:hover,.pd-next:hover{background:var(--acc-bg)}
body.deckon{overflow:hidden}
@media(max-width:760px){.pd-body{padding:22px 16px 60px}.pd-prev,.pd-next{width:38px;height:38px;font-size:21px;bottom:12px;top:auto;transform:none}}
body.pres{--colw:290px;--lblw:200px}
body.pres .ht-c,body.pres .chatbtn,body.pres .jump,body.pres .pdf,body.pres .hdiv,body.pres .preslink{display:none!important}
body.pres section.sport summary .tt{font-size:19px}
body.pres section.sport details.theme>summary{padding:10px 16px}
body.pres section.sport .cell .cwrap{font-size:15px;max-height:none}
body.pres section.sport .cell::after{display:none}
body.pres section.sport .more{display:none}
body.pres section.sport .rl{font-size:14px}
body.pres section.sport .c.hd .st{font-size:16px}
body.pres section.sport .c.hd .stf{font-size:11px}
body.pres section.sport h2.grp{font-size:15px}
/* App-Installations-Hinweis */
.appinstall{max-width:600px;margin:26px auto 0;display:flex;gap:15px;align-items:center;background:var(--card);border:1px solid var(--line);border-radius:16px;padding:15px 17px}
.ai-note{display:block;margin-top:7px;font-size:10.5px;color:var(--mut);line-height:1.45}
/* App-Update-Hinweis (nur installierte App): fixe Leiste am unteren Rand */
.updbar{position:fixed;left:12px;right:12px;bottom:calc(14px + env(safe-area-inset-bottom,0px));z-index:340;display:flex;align-items:flex-start;gap:10px;background:#0f1622;color:#fff;border:1px solid rgba(255,255,255,.2);border-radius:12px;padding:11px 13px;box-shadow:0 10px 30px rgba(0,0,0,.38);font-size:12.5px;line-height:1.45}
.updbar .updtxt b{display:block;font-size:13px;margin-bottom:2px}
.updbar .updtxt span{color:rgba(255,255,255,.82)}
.updbar .updx{flex:none;background:none;border:none;color:#fff;opacity:.75;font-size:15px;cursor:pointer;padding:2px 6px;margin:-2px -6px 0 0}
.updbar .updx:hover{opacity:1}
.appinstall .ai-icon{width:60px;height:60px;border-radius:14px;flex:none;box-shadow:0 5px 14px rgba(0,0,0,.16)}
.appinstall .ai-h{font-weight:800;font-size:14.5px;color:var(--ink);margin-bottom:4px}
.appinstall .ai-txt p{margin:0;font-size:12.5px;line-height:1.6;color:var(--mut)}
.appinstall .ai-txt b{color:var(--ink);font-weight:700}
.appinstall .ai-i{display:inline-block;transform:translateY(-1px);font-weight:800;color:var(--red)}
@media(max-width:520px){.appinstall{align-items:flex-start;padding:13px 14px;gap:12px}.appinstall .ai-icon{width:52px;height:52px}}
/* Newsbox */
.news{margin:0 0 8px}
.news-h{margin:0 0 12px;font-size:17px;font-weight:800;color:var(--ink)}
.news-grid{display:grid;grid-template-columns:repeat(auto-fit,minmax(260px,1fr));gap:12px}
.news-card{background:var(--card);border:1px solid var(--line);border-left:4px solid var(--red);border-radius:14px;padding:15px 17px;display:flex;flex-direction:column;transition:box-shadow .16s,transform .16s}
.news-card:hover{box-shadow:0 8px 20px rgba(0,0,0,.07);transform:translateY(-2px)}
.news-card h3{margin:0 0 8px;font-size:14.5px;font-weight:800;color:var(--ink);line-height:1.3}
.news-body{color:var(--mut);font-size:13px;line-height:1.55}
.news-body p{margin:0 0 8px}
.news-body ul{margin:6px 0 8px;padding-left:18px}
.news-body li{margin:2px 0}
.news-link{align-self:flex-start;margin-top:auto;background:var(--red);color:#fff;text-decoration:none;font-weight:800;font-size:12px;border-radius:20px;padding:6px 15px;transition:filter .15s}
.news-link:hover{filter:brightness(1.12)}
@media(max-width:640px){.node .nicon{width:58px;height:58px}.node .nhover{width:96px}.node .nlabel{font-size:12px}#home .hero-head{padding-top:14px;padding-left:16px}#home .hero-head h1{font-size:42px}#home .hero-logo{width:80px;margin:-4px 0 0 4px}}
@media(max-width:480px){.node{padding:9px}.node .nlabel{font-size:10.5px;max-width:70px}.node .nhover{width:84px}.node .nicon{width:48px;height:48px}.node .dot{width:11px;height:11px}}
@media(max-width:350px){.node .nlabel{font-size:9.5px;max-width:60px}.node .dot{width:10px;height:10px}}
/* "Was ist FTEM?" */
.ftem-info{margin-top:46px;text-align:left;background:var(--card);border:1px solid var(--line);border-radius:16px;padding:26px 26px 22px}
.ftem-info h2{margin:0 0 8px;font-size:17px;font-weight:800}
.ftem-info .lead{color:var(--mut);font-size:13px;line-height:1.6;margin:0 0 18px}
.ftem-info .lead b{color:var(--ink)}
/* Was ist FTEM? – aufsteigender Weg (Entwicklungsstufen F1–M) */
.fweg-wrap{margin:12px 0 8px}
.fweg{width:100%;height:auto;display:block}
.fweg-line{fill:none;stroke:#c3ccd6;stroke-width:2.5;stroke-linecap:round;stroke-dasharray:2 11;animation:fwflow 9s linear infinite}
@keyframes fwflow{to{stroke-dashoffset:-130}}
.fweg .wn circle{filter:drop-shadow(0 2px 5px rgba(0,0,0,.2))}
.fweg .wn-t{fill:#fff;font-size:13px;font-weight:800;font-family:Arial,sans-serif;text-anchor:middle;dominant-baseline:central}
.fweg .fmt1{fill:#e4e9ef}.fweg .fmt2{fill:#eef1f5}
.fweg .gcable{stroke:#8a94a0;stroke-width:1.4}
.gondel{offset-rotate:0deg;offset-distance:0%;animation:gondelup 8s ease-in-out infinite}
@keyframes gondelup{0%{offset-distance:0%}86%,100%{offset-distance:100%}}
[data-theme="dark"] .fweg .fmt1{fill:rgba(255,255,255,.06)}
[data-theme="dark"] .fweg .fmt2{fill:rgba(255,255,255,.035)}
.fweg .wl{font-size:13px;font-weight:800;font-family:'Inter',Arial,sans-serif;letter-spacing:.02em}
.fweg .we{fill:var(--mut);font-size:11px;font-weight:700;font-family:'Inter',Arial,sans-serif}
.fweg-desc{display:grid;grid-template-columns:repeat(4,1fr);gap:10px;margin-top:6px}
.fwd{background:var(--card);border:1px solid var(--line);border-top:3px solid;border-radius:10px;padding:9px 11px}
.fwd-f{border-top-color:var(--found)}.fwd-t{border-top-color:var(--talent)}.fwd-e{border-top-color:var(--elite)}.fwd-m{border-top-color:var(--mast)}
.fwd-h{font-size:12px;color:var(--ink)}.fwd-h b{font-weight:800}
.fwd p{margin:4px 0 0;font-size:11px;color:var(--mut);line-height:1.45}
[data-theme="dark"] .fweg-line{stroke:rgba(255,255,255,.28)}
@media(max-width:640px){.fweg-desc{grid-template-columns:1fr 1fr}}
.phases{display:grid;grid-template-columns:repeat(auto-fit,minmax(200px,1fr));gap:12px}
.phase{border:1px solid var(--line);border-radius:12px;border-top:4px solid;padding:13px 14px 11px;transition:transform .16s,box-shadow .16s}
.phase:hover{transform:translateY(-3px);box-shadow:0 8px 18px rgba(0,0,0,.08)}
.phase .pl{font-size:22px;font-weight:900;margin-right:7px}
.phase .pn{font-weight:800;font-size:13.5px}
.phase .pr{float:right;font-size:10.5px;font-weight:700;color:var(--mut);background:var(--bg);border-radius:20px;padding:2px 8px;margin-top:4px}
.phase p{margin:7px 0 0;font-size:12px;color:var(--mut);line-height:1.5}
.p-f{border-top-color:var(--found)}.p-f .pl{color:var(--found)}
.p-t{border-top-color:var(--talent)}.p-t .pl{color:var(--talent)}
.p-e{border-top-color:var(--elite)}.p-e .pl{color:var(--elite)}
.p-m{border-top-color:var(--mast)}.p-m .pl{color:var(--mast)}
/* Sport-Ansicht */
/* Athlet:innen-Weg: Bergfoto dezent im Hintergrund (Vorschlag 2, abgeschwaecht) */
section.sport{background:linear-gradient(rgba(238,241,244,.94),rgba(238,241,244,.94)),url("assets/hero.jpg") center 30%/cover fixed no-repeat}
/* Alle Themenzeilen einheitlich weiss (kein Zebra mehr) */
section.sport details.theme{background:rgba(255,255,255,.97);backdrop-filter:blur(2px)}
section.sport .rl,section.sport .r.head .rl.corner{background:var(--card)}
[data-theme="dark"] section.sport{background:linear-gradient(rgba(13,20,32,.95),rgba(13,20,32,.95)),url("assets/hero.jpg") center 30%/cover fixed no-repeat}
[data-theme="dark"] section.sport details.theme{background:rgba(23,34,49,.90)}
[data-theme="dark"] section.sport .rl,[data-theme="dark"] section.sport .r.head .rl.corner{background:var(--card)}
header.top{position:sticky;top:0;z-index:60;background:rgba(255,255,255,.96);backdrop-filter:blur(8px);border-bottom:1px solid var(--line);padding:10px 18px;display:flex;flex-wrap:nowrap;gap:10px 14px;align-items:center;height:var(--top)}
header.top .back{flex:none;width:33px;height:33px;display:inline-flex;align-items:center;justify-content:center;color:var(--ink);text-decoration:none;background:var(--bg);border:1px solid var(--line);border-radius:10px;padding:0}
header.top .back svg{width:19px;height:19px;fill:none;stroke:currentColor;stroke-width:2.2;stroke-linecap:round;stroke-linejoin:round}
header.top .back:hover{background:#fff;border-color:var(--acc);color:var(--acc)}
header.top .sicon{width:34px;height:34px;border-radius:50%;object-fit:cover;flex:none}
header.top h1{font-size:16px;margin:0;font-weight:800;color:var(--ink);white-space:nowrap;letter-spacing:.2px;flex:0 1 auto;min-width:0;overflow:hidden;text-overflow:ellipsis}
header.top h1 b{color:var(--ink);font-weight:700}
h1 .fF{color:var(--found)}h1 .fT{color:var(--talent)}h1 .fE{color:var(--elite)}h1 .fM{color:var(--mast)}
h1 .fF,h1 .fT,h1 .fE,h1 .fM{font-weight:900}
h1 .sk{color:var(--ink)}
.ht-l{flex:1 1 0;min-width:0;display:flex;align-items:center;gap:10px}
.ht-c{flex:0 0 auto;position:relative;display:flex;align-items:center}
.ht-r{flex:1 1 0;display:flex;align-items:center;gap:8px;justify-content:flex-end}
header.top input,header.top select,header.top button{font:inherit;font-size:13px;height:33px;padding:0 11px;border:1px solid var(--line);border-radius:9px;background:#fff;color:var(--ink)}
header.top .langsw{height:33px;align-items:stretch;box-sizing:border-box;padding:3px}
header.top .langsw a{display:flex;align-items:center}
header.top button{cursor:pointer;font-weight:600}
header.top button:hover{background:var(--bg)}
.ht-c .qbox{position:relative;display:flex;align-items:center;width:280px;max-width:100%}
.ht-c .qbox .qic{position:absolute;left:10px;width:15px;height:15px;fill:none;stroke:var(--mut);stroke-width:2;stroke-linecap:round;pointer-events:none}
.ht-c input.q{width:100%;height:33px;padding:0 58px 0 30px}
.ht-c input.q::-webkit-search-cancel-button{-webkit-appearance:none;display:none}
.ht-c .hits{position:absolute;right:30px;top:50%;transform:translateY(-50%);font-size:11.5px;color:var(--mut);font-weight:700;white-space:nowrap;max-width:58px;overflow:hidden;text-overflow:ellipsis;pointer-events:none}
.ht-c .qx{position:absolute;right:6px;top:50%;transform:translateY(-50%);width:22px;height:22px;padding:0;border:none;background:none;color:var(--mut);font-size:17px;line-height:1;cursor:pointer;display:inline-flex;align-items:center;justify-content:center;border-radius:50%}
.ht-c .qx:hover{color:var(--ink);background:var(--acc-bg)}
.ht-r select{width:170px}
.ht-r .toggleall{width:33px;height:33px;padding:0;display:inline-flex;align-items:center;justify-content:center;color:var(--acc)}
.ht-r .toggleall svg{width:18px;height:18px;fill:none;stroke:currentColor;stroke-width:2;stroke-linecap:round;stroke-linejoin:round;transition:transform .2s}
.ht-r .toggleall.allopen svg{transform:rotate(180deg)}
.ht-r .toggleall:hover{border-color:var(--acc);color:var(--red)}
.ht-r .pdf{width:33px;height:33px;padding:0;display:inline-flex;align-items:center;justify-content:center;color:var(--acc)}
.ht-r .pdf svg{width:17px;height:17px;fill:none;stroke:currentColor;stroke-width:1.8;stroke-linecap:round;stroke-linejoin:round}
.ht-r .pdf:hover{border-color:var(--acc);color:var(--red)}
.ht-r .chatbtn{width:33px;height:33px;padding:0;display:inline-flex;align-items:center;justify-content:center;color:var(--red);border-color:var(--red)}
.ht-r .chatbtn svg{width:19px;height:19px;fill:none;stroke:currentColor;stroke-width:1.8;stroke-linecap:round;stroke-linejoin:round}
.ht-r .chatbtn svg path:last-child{fill:currentColor;stroke:none}
.ht-r .chatbtn:hover{background:var(--red);color:#fff}
.ht-r .hdiv{width:1px;height:22px;background:var(--line);flex:none;margin:0 3px}
@media print{
  @page{size:A4 landscape;margin:0}
  :root{--colw:84px;--lblw:80px}
  html,body{background:#fff}
  #home,header.top,footer,.scrolldown,.adminlink,.news,.more,.hits,.fb-btn,.fb-panel,.stagebar,.printpick,.lks,.dlc{display:none!important}
  section.sport{display:block!important}
  section.sport[hidden]{display:none!important}
  .wrap{padding:8mm;max-width:none}
  h2.grp{margin:12px 0 6px;break-after:avoid}
  details.theme{break-inside:avoid;box-shadow:none!important;border:1px solid #bbb;margin-bottom:8px;transform:none!important}
  details.theme .scroller{overflow:visible!important;padding:0}
  .grid{min-width:0;gap:4px}
  .r{gap:3px;break-inside:avoid}
  .rl{position:static!important;box-shadow:none!important;font-size:8.5px;padding:5px 6px}
  .c.hd .st{font-size:9px}.c.hd .stf{display:none}
  .cell{break-inside:avoid;overflow:visible!important}
  .cell .cwrap{max-height:none!important;-webkit-line-clamp:unset!important;display:block!important;font-size:8.5px;line-height:1.35}
  *{-webkit-print-color-adjust:exact;print-color-adjust:exact}
}
mark.cur{background:#f0a500;color:#1d2630;box-shadow:0 0 0 2px #f0a500}
.wrap{max-width:1500px;margin:0 auto;padding:6px 18px 40px}
.intro{background:var(--card);border:1px solid var(--line);border-radius:14px;padding:14px 18px;margin-bottom:8px;font-size:13px;color:var(--mut)}
.intro b{color:var(--ink)}
.placeholder{background:var(--card);border:1px solid var(--line);border-radius:14px;padding:64px 24px;margin-top:24px;text-align:center;color:var(--mut)}
.placeholder .big{font-size:20px;font-weight:800;color:var(--ink);margin-bottom:10px}
.placeholder code{background:var(--bg);border-radius:6px;padding:2px 6px;font-size:12px}
.legend{display:flex;flex-wrap:wrap;gap:7px;margin-top:11px}
.legend span{font-size:11.5px;padding:4px 11px;border-radius:30px;font-weight:700}
.lg-f{background:var(--found-bg);color:var(--found-t)}.lg-t{background:var(--talent-bg);color:var(--talent-t)}.lg-e{background:var(--elite-bg);color:var(--elite-t)}.lg-m{background:var(--mast-bg);color:var(--mast-t)}
.hint{font-size:12px;color:var(--mut);margin:14px 2px 2px;display:flex;align-items:center;gap:6px}
h2.grp{font-size:13px;letter-spacing:.1em;text-transform:uppercase;color:var(--gc,var(--ink));margin:10px 0 5px;font-weight:800;display:flex;align-items:center;gap:8px}
h2.grp:first-child{margin-top:0}
.wrap>h2.grp:first-child{margin-top:6px}
h2.grp::before{content:'';width:9px;height:9px;border-radius:2px;background:var(--gc,var(--mut));flex:none}
h2.grp::after{content:'';flex:1;height:1px;background:var(--line)}
details.theme{background:var(--card);border:1px solid var(--line);border-left:4px solid var(--acc-line);border-radius:9px;margin-bottom:3px;scroll-margin-top:66px;overflow:hidden;transition:box-shadow .16s}
details.theme:hover{box-shadow:0 5px 16px rgba(0,0,0,.08)}
details.theme[open]{box-shadow:0 6px 18px rgba(0,0,0,.06)}
details.theme>summary{cursor:pointer;padding:4px 12px;list-style:none;display:flex;align-items:center;gap:9px}
details.theme>summary:hover{background:#fafbfc}
details.theme>summary::-webkit-details-marker{display:none}
summary .ticon{flex:none;width:24px;height:24px;border-radius:7px;display:flex;align-items:center;justify-content:center}
summary .ticon svg{width:15px;height:15px;fill:none;stroke:currentColor;stroke-width:2;stroke-linecap:round;stroke-linejoin:round}
summary .tt{font-size:12.5px;font-weight:700;flex:1;min-width:0}
summary .tchev{flex:none;width:8px;height:8px;border-right:2px solid var(--mut);border-bottom:2px solid var(--mut);transform:rotate(-45deg);transition:transform .18s;margin-right:3px}
details[open]>summary .tchev{transform:rotate(45deg)}
summary .tni{flex:none;color:#1f8fa6;font-size:13px;font-weight:700;line-height:1}
details.theme[open]>summary .tni{display:none}
.tnote{margin:2px 12px 10px;background:#f4f8fa;border:1px solid #d7e7ec;border-left:4px solid #1f8fa6;border-radius:8px;font-size:12.5px;line-height:1.5;color:#33404d}
.tnote>summary{list-style:none;cursor:pointer;display:flex;align-items:center;gap:7px;padding:6px 11px;font-weight:700;font-size:10.5px;letter-spacing:.06em;text-transform:uppercase;color:#1f8fa6}
.tnote>summary::-webkit-details-marker{display:none}
.tnote .tn-i{font-size:13px;letter-spacing:0}
.tnote .tn-c{width:6px;height:6px;border-right:2px solid currentColor;border-bottom:2px solid currentColor;transform:rotate(-45deg);transition:transform .18s;margin-left:2px}
.tnote[open] .tn-c{transform:rotate(45deg)}
.tnote .tn-tx{padding:0 12px 9px 31px}
[data-theme="dark"] .tnote{background:#152731;border-color:rgba(127,214,232,.25);color:#c2ccd8}
[data-theme="dark"] .tnote>summary,[data-theme="dark"] summary .tni{color:#7fd6e8}
.scroller{overflow-x:auto;overflow-y:hidden;padding:0 12px 13px;-webkit-overflow-scrolling:touch;overscroll-behavior-x:contain}
.grid{min-width:max-content;display:flex;flex-direction:column;gap:6px}
.r{display:grid;grid-template-columns:var(--lblw) repeat(10,var(--colw));gap:6px;align-items:stretch}
.rl{position:sticky;left:0;z-index:5;align-self:stretch;background:var(--card);font-weight:700;font-size:11.5px;color:var(--ink);display:flex;align-items:flex-start;padding:9px 10px;border-radius:8px;border:1px solid var(--line);box-shadow:0 0 0 7px var(--card),-14px 0 0 7px var(--card),9px 0 9px -6px rgba(0,0,0,.2);min-width:0;overflow:hidden;overflow-wrap:anywhere;word-break:break-word;hyphens:auto}
.rl.rlm{flex-direction:column;gap:4px}
.rlsub{font-weight:500;font-size:10px;line-height:1.35;color:var(--mut)}
.rl.nolbl{background:var(--card);border:1px dashed #e9ecef}
/* Geschlechtsspezifische Hinweise: Kasten mit Icon (dezenter Rahmen im Seiten-Gelb) */
.gsdbox{display:flex;gap:9px;align-items:flex-start;margin:8px 0 4px;background:#fffdf4;border:1.5px solid #e2a900;border-radius:10px;padding:7px 10px 7px 8px;box-shadow:0 1px 5px rgba(29,38,48,.07)}
.gsdbox .gsd-ic{width:26px;height:26px;border-radius:50%;flex:none;margin-top:1px}
.gsdbox .gsd-tx{min-width:0;line-height:1.5}
.gsdbox .gsd-cap{display:block;font-size:9px;letter-spacing:.06em;text-transform:uppercase;color:#8a6d00;margin-bottom:1px;font-weight:800}
.gsdinl{display:inline;background:#fffdf4;border:1px solid rgba(226,169,0,.6);border-radius:999px;padding:0 7px 1px 2px;font-weight:700;white-space:nowrap;box-decoration-break:clone;-webkit-box-decoration-break:clone}
.gsdinl .gsd-ici{width:15px;height:15px;border-radius:50%;vertical-align:-3px;margin-right:3px}
[data-theme="dark"] .gsdbox{background:rgba(226,169,0,.10);border-color:rgba(240,198,87,.55)}
[data-theme="dark"] .gsdbox .gsd-cap{color:#f2c85f}
[data-theme="dark"] .gsdinl{background:rgba(226,169,0,.12);border-color:rgba(240,198,87,.5)}
@media(max-width:760px){
  .gsdbox{gap:7px;padding:6px 8px}
  .gsdbox .gsd-ic{width:21px;height:21px}
  .gsdinl{white-space:normal}
}

.r.head{position:relative;z-index:2}
.fhead{position:fixed;z-index:55;overflow:hidden;background:var(--card);padding:6px 0;box-shadow:0 6px 10px -6px rgba(0,0,0,.25)}
.fhead[hidden]{display:none}
.fhead .fh-in{will-change:transform}
.fhead .r.head{display:grid;grid-template-columns:var(--lblw) repeat(10,var(--colw));gap:6px}
.fhead .rl.corner{background:var(--card);z-index:2}
body.pres .fhead{display:none}
.r.head .rl.corner{position:sticky;left:0;z-index:6;background:var(--card);border:none}
.c.hd{border-radius:8px;padding:6px 6px;text-align:center;display:flex;flex-direction:column;gap:0;justify-content:center}
.c.hd .st{font-size:13.5px;font-weight:800}
.c.hd .stf{font-size:9px;font-weight:600;opacity:.92}
.c.hd[data-idx]{cursor:pointer;transition:box-shadow .12s}
.c.hd[data-idx]:hover{box-shadow:inset 0 0 0 2px rgba(255,255,255,.7)}
.c.hd.active{box-shadow:inset 0 0 0 3px rgba(0,0,0,.45)}
/* dezente Phasen-Toenung je Spalte - Orientierung F1-M beim Scrollen */
.cell.ph-foundation{background:#f4faf8;--zc:#0d5e6e;--zbg:#e1f0f3}.cell.ph-talent{background:#fcf8ee;--zc:#8a6a00;--zbg:#f7edcf}.cell.ph-elite{background:#fdf5ef;--zc:#a8511a;--zbg:#f8e2d3}.cell.ph-mastery{background:#fcefef;--zc:#9c1d14;--zbg:#f6dcd8}.cell.ph-multi{background-color:#f7f8fa;background-image:var(--mg);--zc:#5a6472;--zbg:#eceff3}
.cell.hl-foundation{background:#d6edf1;box-shadow:inset 0 0 0 2px var(--found)}
.cell.hl-talent{background:#faeab4;box-shadow:inset 0 0 0 2px var(--talent)}
.cell.hl-elite{background:#fbdcc6;box-shadow:inset 0 0 0 2px var(--elite)}
.cell.hl-mastery{background:#f8d2cb;box-shadow:inset 0 0 0 2px var(--mast)}
/* Sticky Stufen-Leiste (F1..M) - Inhalt einfaerben wie Spaltenkoepfe */
.stagebar{position:sticky;bottom:0;z-index:12;display:flex;gap:5px;justify-content:center;
  padding:7px 12px;padding-bottom:calc(7px + env(safe-area-inset-bottom));
  background:rgba(247,249,251,.92);backdrop-filter:blur(9px);-webkit-backdrop-filter:blur(9px);border-top:1px solid var(--line)}
.stagebar .sb{flex:1 1 0;min-width:0;max-width:58px;font:inherit;font-size:11.5px;font-weight:800;letter-spacing:.02em;
  color:var(--ink);background:#fff;border:1px solid var(--line);border-bottom:2.5px solid var(--phc,#b6c0cc);
  border-radius:7px;padding:6px 2px;cursor:pointer;text-align:center;transition:background .12s,color .12s,transform .08s}
.stagebar .sb:hover{background:var(--acc-bg)}
.stagebar .sb:active{transform:translateY(1px)}
.sb.ph-foundation{--phc:var(--found)}.sb.ph-talent{--phc:var(--talent)}.sb.ph-elite{--phc:var(--elite)}.sb.ph-mastery{--phc:var(--mast)}
.stagebar .sb.active{background:var(--phc);color:#fff;border-color:var(--phc)}
.stagebar .sb.ph-talent.active{color:#3b2e00}
/* Phasenfarben NUR fuer die Stufen-Koepfe - Inhaltszellen behalten dunkle Schrift */
.c.hd.ph-foundation{background:var(--found);color:#fff}.c.hd.ph-talent{background:var(--talent);color:#3b2e00}.c.hd.ph-elite{background:var(--elite);color:#fff}.c.hd.ph-mastery{background:var(--mast);color:#fff}
.cell{color:var(--ink)}
.cell{background:#fff;border:1px solid var(--line);border-radius:8px;position:relative;overflow:hidden;align-self:stretch}
/* Zebra: jede zweite Inhaltszeile dezent abgedunkelt (Bjoern-Feedback) */
.grid .r:nth-child(odd):not(.head) .cell,.grid .r:nth-child(odd):not(.head) .rl{background-image:linear-gradient(rgba(29,38,48,.035),rgba(29,38,48,.035)),var(--mg)}
.cell .cwrap{padding:9px 11px;font-size:11.5px;line-height:1.5;color:#33404d;max-height:212px;overflow:hidden;transition:max-height .25s ease}
.cell.clamped .cwrap,.cell.expanded .cwrap{padding-bottom:34px}
.cell.expanded .cwrap{max-height:4000px}
.cell::after{content:'';position:absolute;left:0;right:0;bottom:0;height:32px;background:linear-gradient(180deg,transparent,#fff);pointer-events:none;opacity:0;transition:opacity .2s}
.cell.clamped::after{opacity:1}
.cell.expanded::after{opacity:0}
/* farbige Zellen-Oberkanten entfernt (nur noch dezente Grundlinie) */
.cwrap p{margin:0 0 5px;line-height:1.5}.cwrap p:last-child{margin-bottom:0}
.cwrap .bh,.cwrap .sh,.cwrap .bi{font-weight:700;color:var(--acc);font-size:9px;text-transform:uppercase;letter-spacing:.055em;margin:12px 0 4px;line-height:1.3}
.cwrap .bh:first-child,.cwrap .sh:first-child,.cwrap .bi:first-child{margin-top:0}
.cwrap .bh:not(:first-child),.cwrap .sh:not(:first-child),.cwrap .bi:not(:first-child){border-top:1px solid #e3e8ee;padding-top:10px}
/* Expliziter Trennstrich ("---" im Admin) */
.cwrap .chr{border:none;border-top:1px solid #e3e8ee;height:0;margin:9px 0 8px}
[data-theme="dark"] .cwrap .chr{border-top-color:rgba(255,255,255,.10)}
/* Off-Snow / On-Snow Zonen */
.cwrap .zone{margin-top:11px}.cwrap .zone:first-child{margin-top:0}
.cwrap .zone+.zone{border-top:1px solid #e3e8ee;padding-top:10px}
.cwrap .zlab{display:inline-block;font-weight:700;font-size:9px;text-transform:uppercase;letter-spacing:.06em;color:var(--zc,#5a6472);background:var(--zbg,#eceff3);border-radius:5px;padding:2px 7px;margin:0 0 5px}
.cwrap .zsub{margin:0 0 4px;line-height:1.5}.cwrap .zsub:last-child{margin-bottom:0}
.cwrap .zk{font-weight:700;color:var(--ink)}.cwrap .zk::after{content:"·";margin:0 5px 0 4px;color:#b6c0cc;font-weight:400}
.cwrap .zsub-l .zk{display:block;margin:0 0 2px}.cwrap .zsub-l .zk::after{content:none}.cwrap .zsub-l ul{margin-top:2px}
.cwrap .lbl{font-weight:700;color:var(--acc)}
.cwrap ul{margin:3px 0 6px;padding-left:15px}
.cwrap ul.bl li{margin-bottom:3px;line-height:1.45}
.cwrap ul.bl li::first-letter{text-transform:uppercase}
.cwrap ul.sc{list-style:none;padding-left:0}
.cwrap ul.sc li{margin-bottom:5px;padding-left:0;line-height:1.45}
.cwrap ul.sc .badge{display:inline-block;background:var(--ink);color:#fff;font-size:9.5px;font-weight:700;border-radius:4px;padding:1px 5px;margin-right:4px}
.cwrap ul.sc .badge.lt{background:#2f6690}
.cwrap .empty{color:#c2c8d0;text-align:center;font-size:14px}
.lks{margin-top:7px;display:flex;flex-direction:column;gap:4px}
/* Link-Knoepfe mitten in der Zelle (aus "[Text](URL)"-Zeilen) */
.ctext .lks{margin:7px 0}
/* Links im Fliesstext (Admin-Syntax "[Text](https://…)" oder nackte URL) */
a.txtlnk{color:var(--red);font-weight:600;text-decoration:underline;text-underline-offset:2px;text-decoration-thickness:1px;overflow-wrap:anywhere}
a.txtlnk:hover{text-decoration-thickness:2px}
.lks a{font-size:11px;color:#39424e;text-decoration:none;font-weight:700;background:var(--acc-bg);padding:5px 8px;border-radius:6px;display:flex;align-items:center;gap:5px}
.lks a::before{content:'📄'}
.lks a:hover{background:var(--acc-bg2)}
/* Download-Karten (seg.dl): ein-/ausklappbar, Standard eingeklappt */
.dlc{border:1px solid var(--line);border-radius:11px;background:var(--card);margin-top:10px;max-width:760px;overflow:hidden}
.dlc summary{list-style:none;cursor:pointer;display:flex;align-items:center;gap:9px;flex-wrap:wrap;padding:10px 13px;user-select:none}
.dlc summary::-webkit-details-marker{display:none}
.dlc summary:hover{background:var(--acc-bg)}
.dlc[open] summary{border-bottom:1px solid var(--line)}
.dlpdf{flex:0 0 auto;width:27px;height:27px;border-radius:7px;background:var(--red);color:#fff;display:flex;align-items:center;justify-content:center;font-size:8.5px;font-weight:800;letter-spacing:.3px}
.dlt{font-size:12.5px;font-weight:800;color:var(--ink)}
.dlchips{display:flex;gap:4px}
.dlchips span{font-size:9.5px;font-weight:700;line-height:1;padding:3px 7px;border-radius:999px}
.dlchips .dch-f{background:#ecf6f8;color:#0d5e6e}
.dlchips .dch-t{background:#fdf7e4;color:#8a6a00}
.dlchips .dch-e{background:#fdeef0;color:#8f1d2c}
.dlchips .dch-m{background:#f1edfa;color:#4c3a86}
.dlchev{margin-left:auto;flex:0 0 auto;width:8px;height:8px;border-right:2px solid #8a94a3;border-bottom:2px solid #8a94a3;transform:rotate(45deg);transition:transform .2s}
.dlc[open] .dlchev{transform:rotate(225deg);margin-top:5px}
.dlbody{padding:10px 13px 13px}
.dldesc{margin:0 0 11px;font-size:11.5px;line-height:1.55;color:#55606d}
.dlrow{display:flex;gap:9px;flex-wrap:wrap}
.dlbtn{flex:1 1 240px;display:flex;gap:9px;align-items:flex-start;text-decoration:none;color:inherit;border:1px solid var(--line);border-radius:9px;padding:9px 11px;background:var(--acc-bg);transition:background .15s}
.dlbtn:hover{background:var(--acc-bg2)}
.dlbtn .dic{flex:0 0 auto;width:32px;height:32px;border-radius:8px;background:var(--red);color:#fff;display:flex;align-items:center;justify-content:center;font-size:8.5px;font-weight:800}
.dlbtn b{display:block;font-size:12px;margin-bottom:2px;color:var(--ink)}
.dlbtn small{display:block;font-size:10.5px;line-height:1.45;color:#55606d;font-weight:400}
.dlnote{margin-top:9px;font-size:11px;line-height:1.5;color:#55606d;background:var(--acc-bg);border-radius:8px;padding:7px 10px}
/* nohd-Zellen (Trainer-Bereich): keine Hoehenbegrenzung, damit aufgeklappte
   Download-Karten nicht abgeschnitten werden */
.theme.nohd .cell .cwrap{max-height:none}
[data-theme="dark"] .dlc{background:#141c2b;border-color:#2a3650}
[data-theme="dark"] .dlc summary:hover{background:#1c2740}
[data-theme="dark"] .dlc[open] summary{border-color:#2a3650}
[data-theme="dark"] .dlt{color:var(--ink)}
[data-theme="dark"] .dldesc,[data-theme="dark"] .dlbtn small,[data-theme="dark"] .dlnote{color:#c2ccd8}
[data-theme="dark"] .dlbtn{background:#1c2740;border-color:#2a3650}
[data-theme="dark"] .dlbtn:hover{background:#2a3a55}
[data-theme="dark"] .dlnote{background:#1c2740}
[data-theme="dark"] .dlchips .dch-f{background:#12303a;color:#8fd4e2}
[data-theme="dark"] .dlchips .dch-t{background:#3b2f10;color:#ecd38a}
.more{position:absolute;bottom:6px;right:8px;z-index:3;font:inherit;font-size:10.5px;font-weight:700;color:var(--acc);background:#fff;border:1px solid var(--line);border-radius:20px;padding:2px 9px;cursor:pointer;box-shadow:0 1px 4px rgba(0,0,0,.08)}
.more:hover{background:var(--acc-bg)}
/* Stufen-Druck-Dialog */
.printpick{position:fixed;inset:0;z-index:60;background:rgba(15,22,34,.5);display:flex;align-items:center;justify-content:center;padding:20px}
.printpick[hidden]{display:none}
.pp-card{position:relative;background:#fff;border-radius:14px;padding:18px 18px 16px;max-width:344px;width:100%;box-shadow:0 14px 44px rgba(0,0,0,.32)}
.pp-h{font-size:14px;font-weight:800;color:var(--ink);margin:0 0 13px;padding-right:26px}
.pp-grid{display:grid;grid-template-columns:repeat(5,1fr);gap:6px;margin-bottom:12px}
.pp-b{font:inherit;font-size:12.5px;font-weight:800;color:var(--ink);background:#fff;border:1px solid var(--line);border-bottom:2.5px solid var(--phc,#b6c0cc);border-radius:7px;padding:9px 0;cursor:pointer;transition:background .12s,transform .06s}
.pp-b:hover{background:var(--acc-bg)}.pp-b:active{transform:translateY(1px)}
.pp-b.ph-foundation{--phc:var(--found)}.pp-b.ph-talent{--phc:var(--talent)}.pp-b.ph-elite{--phc:var(--elite)}.pp-b.ph-mastery{--phc:var(--mast)}
.pp-all{width:100%;font:inherit;font-size:12px;font-weight:700;color:var(--acc);background:var(--acc-bg);border:none;border-radius:8px;padding:10px;cursor:pointer}
.pp-all:hover{background:var(--acc-bg2)}
.pp-x{position:absolute;top:9px;right:12px;background:none;border:none;font-size:22px;line-height:1;color:var(--mut);cursor:pointer;padding:2px 6px}
.pp-x:hover{color:var(--ink)}
/* KI-Assistent Chat-Panel */
.chatpanel{position:fixed;inset:0;z-index:310;background:rgba(15,22,34,.42);display:flex;justify-content:flex-end}
.chatpanel[hidden]{display:none}
.cp-card{width:min(430px,100%);height:100%;max-height:100%;background:var(--card);display:flex;flex-direction:column;box-shadow:-10px 0 40px rgba(0,0,0,.28);animation:cpIn .25s ease}
@keyframes cpIn{from{transform:translateX(34px);opacity:.5}to{transform:none;opacity:1}}
.cp-head{flex:none;display:flex;align-items:center;gap:10px;padding:13px 16px;padding-top:calc(13px + env(safe-area-inset-top,0px));border-bottom:1px solid var(--line)}
.cp-head .cp-ic{width:28px;height:28px;flex:none;border-radius:8px;background:var(--red);color:#fff;display:flex;align-items:center;justify-content:center}
.cp-head .cp-ic svg{width:16px;height:16px;fill:none;stroke:currentColor;stroke-width:1.9;stroke-linecap:round;stroke-linejoin:round}
.cp-head .cp-ic svg path:last-child{fill:currentColor;stroke:none}
.cp-t{font-weight:800;font-size:14.5px;color:var(--ink);flex:1}
.cp-x{flex:none;background:none;border:none;font-size:26px;line-height:1;color:var(--mut);cursor:pointer;padding:6px 10px;margin:-6px -8px -6px 0;min-width:44px;min-height:44px}
.cp-x:hover{color:var(--ink)}
.cp-msgs{flex:1;min-height:0;overflow-y:auto;-webkit-overflow-scrolling:touch;overscroll-behavior:contain;padding:14px 16px;display:flex;flex-direction:column;gap:10px}
.cp-msg{max-width:90%;font-size:13px;line-height:1.5;padding:9px 12px;border-radius:13px;white-space:pre-wrap;overflow-wrap:anywhere}
.cp-msg.u{align-self:flex-end;background:#3f4650;color:#fff;border-bottom-right-radius:4px}
.cp-msg.a{align-self:flex-start;background:var(--bg);color:var(--ink);border-bottom-left-radius:4px}
.cp-msg.a a{color:var(--red);font-weight:600}
.cp-msg.think{color:var(--mut);font-style:italic}
.cp-form{flex:none;display:flex;gap:8px;padding:10px 14px;border-top:1px solid var(--line)}
.cp-in{flex:1;min-width:0;height:40px;padding:0 12px;border:1px solid var(--line);border-radius:9px;font:inherit;font-size:16px;background:var(--card);color:var(--ink)}
.cp-in:focus{outline:none;border-color:var(--red);box-shadow:0 0 0 2px rgba(213,43,30,.14)}
.cp-send{width:40px;height:40px;flex:none;background:var(--red);color:#fff;border:none;border-radius:9px;cursor:pointer;font-size:18px;display:flex;align-items:center;justify-content:center}
.cp-send:hover{filter:brightness(1.08)}
.cp-send:disabled{opacity:.5;cursor:default}
.cp-note{flex:none;font-size:10px;color:var(--mut);padding:2px 16px calc(10px + env(safe-area-inset-bottom,0px));text-align:center;line-height:1.4}
.cp-chips{display:flex;flex-wrap:wrap;gap:7px;margin:2px 0 2px;align-self:flex-start;max-width:96%}
.cp-chip{font:inherit;font-size:12px;font-weight:600;color:var(--red);background:var(--acc-bg);border:1px solid var(--line);border-radius:16px;padding:6px 12px;cursor:pointer;text-align:left;line-height:1.3;transition:background .12s,color .12s,border-color .12s}
.cp-chip:hover{background:var(--red);color:#fff;border-color:var(--red)}
@media(max-width:520px){.cp-card{width:100%}}
mark{background:#ffe08a;border-radius:2px;padding:0 1px}
/* Lange Woerter (z. B. Belastungsverträglichkeit) trennen statt abschneiden */
body{overflow-wrap:break-word}
.cwrap,.cwrap li,.rl,.ps-col,.im-body p,.im-body li,.fwd p,.phase p,.news-body,.mlist .mission-item,summary .tt{hyphens:auto;-webkit-hyphens:auto}
.hidden{display:none!important}
footer{text-align:center;color:var(--mut);font-size:12px;padding:24px}
footer a{color:var(--red)}
/* ---------- Responsive: Tablet ---------- */
@media(max-width:1180px){
header.top{flex-wrap:wrap;height:auto;padding:calc(8px + env(safe-area-inset-top,0px)) 14px 8px;gap:8px 10px}
.ht-l{flex:1 1 100%}
.ht-c{flex:1 1 auto;order:3}
.ht-c .qbox{width:100%;min-width:160px}
.ht-r{flex:1 1 auto;order:2;flex-wrap:wrap}
details.theme{scroll-margin-top:118px}
}
/* ---------- Responsive: Handy ---------- */
@media(max-width:760px){
:root{--colw:158px;--lblw:68px}
header.top{gap:6px 8px}
header.top .back{width:34px;height:34px;padding:0}
header.top .sicon{width:28px;height:28px}
/* Header genau 2 Zeilen: 1) Zurueck+Icon+Sportart+Sprachen  2) Suche+Springen+Chat */
.ht-r{display:contents}
.ht-l{order:1;flex:1 1 auto;min-width:0}
/* Sportartenauswahl nur ueber das Symbol: unsichtbares Select liegt ueber dem Icon */
header.top .sicon+.sportsel2{flex:none;width:44px;height:34px;min-width:0;max-width:none;margin-left:-44px;padding:0;opacity:0;position:relative;z-index:2}
.ht-l::after{content:"";flex:none;width:7px;height:7px;border-right:2px solid #98a1ad;border-bottom:2px solid #98a1ad;transform:rotate(45deg);margin:-2px 0 0 -14px;pointer-events:none}
.ht-r .langsw a{padding:4px 6px;font-size:10.5px}
.ht-r .langsw{order:2;flex:none}
.ht-r .themebtn{order:2;flex:none}
.ht-c{flex:1 1 44%;order:3;min-width:0}
.ht-c .qbox{width:100%}
.ht-c input.q{font-size:16px;padding:0 56px 0 30px}
.ht-r .fltbtn{order:4;font-size:12px}
.ht-r .chatbtn{order:5;flex:none}
.ht-r .pdf,.ht-r .hdiv{display:none}
.ht-r .toggleall{order:4;width:31px;height:31px}
.wrap{padding:10px 10px 60px}
.scroller{padding:0 8px 10px;will-change:scroll-position}
.grid{transform:translateZ(0)}
.rl{font-size:9px;padding:5px 5px;line-height:1.25;font-weight:600}
.rl{box-shadow:0 0 0 6px var(--card),-12px 0 0 6px var(--card),7px 0 8px -5px rgba(0,0,0,.22)}
.cell .cwrap{font-size:11px}
.stagebar{gap:3px;padding:5px 8px;padding-bottom:calc(5px + env(safe-area-inset-bottom));transition:opacity .22s,transform .22s}
/* Beim Scrollen tritt die F1-M-Leiste zurueck und gibt den Inhalt frei */
body.is-scrolling .stagebar{opacity:0;transform:translateY(8px);pointer-events:none}
.stagebar .sb{font-size:10.5px;padding:6px 1px;border-bottom-width:2px;max-width:none}
summary .tt{font-size:13px}
details.theme{scroll-margin-top:170px}
.home-info{padding:28px 14px 20px}
.ftem-info{padding:18px 14px 14px}
.phases{grid-template-columns:1fr}
footer{padding:16px;font-size:11px}
}
/* ---------- Responsive: sehr grosse Screens ---------- */
@media(min-width:1800px){
.wrap{max-width:1720px}
}
/* ---------- Dark Mode (data-theme, automatisch + manuell umschaltbar) ---------- */
[data-theme="dark"]{--ink:#e7edf4;--mut:#98a4b3;--line:rgba(255,255,255,.11);--bg:#0d1420;--card:#172231;
 --found-t:#59c6dd;--talent-t:#f0c657;--elite-t:#f0975e;--mast-t:#f07e72;
 --found-bg:rgba(31,143,166,.16);--talent-bg:rgba(226,169,0,.15);--elite-bg:rgba(232,119,46,.15);--mast-bg:rgba(213,43,30,.16);
 --acc:#9aa6b4;--acc-line:rgba(255,255,255,.16);--acc-bg:#212d40;--acc-bg2:#2a3850}
[data-theme="dark"] header.top{background:rgba(16,24,38,.94)}
[data-theme="dark"] header.top input,[data-theme="dark"] header.top select,[data-theme="dark"] header.top button{background:#1c2740;color:var(--ink)}
[data-theme="dark"] header.top .back:hover{background:#243247;color:var(--ink)}
[data-theme="dark"] .langsw a:hover:not(.active){background:#243247;color:var(--ink)}
[data-theme="dark"] .ht-c .qx{background:none}
[data-theme="dark"] .ht-c .qx:hover{background:#243247}
[data-theme="dark"] .cell{background:#172231}
[data-theme="dark"] .cell.ph-foundation{background:#152731;--zc:#7fd6e8;--zbg:rgba(31,143,166,.14)}
[data-theme="dark"] .cell.ph-talent{background:#25220f;--zc:#f0cf72;--zbg:rgba(226,169,0,.18)}
[data-theme="dark"] .cell.ph-elite{background:#271c12;--zc:#f0a877;--zbg:rgba(232,119,46,.18)}
[data-theme="dark"] .cell.ph-mastery{background:#271413;--zc:#f09287;--zbg:rgba(213,43,30,.14)}
[data-theme="dark"] .cell.ph-multi{background-color:#1a2434;background-image:var(--mg);--zc:#aeb8c6;--zbg:rgba(255,255,255,.08)}
[data-theme="dark"]{--phf:#152731;--pht:#25220f;--phe:#271c12;--phm:#271413}
[data-theme="dark"] .cell.hl-foundation{background:rgba(31,143,166,.22)}
[data-theme="dark"] .cell.hl-talent{background:rgba(226,169,0,.14)}
[data-theme="dark"] .cell.hl-elite{background:rgba(232,119,46,.14)}
[data-theme="dark"] .cell.hl-mastery{background:rgba(213,43,30,.22)}
[data-theme="dark"] .cell::after{background:linear-gradient(180deg,rgba(23,34,49,0),#172231)}
[data-theme="dark"] .cwrap{color:#c2ccd8}
[data-theme="dark"] .cwrap .bh:not(:first-child),[data-theme="dark"] .cwrap .sh:not(:first-child),[data-theme="dark"] .cwrap .bi:not(:first-child){border-top-color:rgba(255,255,255,.10)}
[data-theme="dark"] .cwrap .zone+.zone{border-top-color:rgba(255,255,255,.10)}
[data-theme="dark"] .cwrap .zk::after{color:#5a6472}
[data-theme="dark"] .cwrap ul.sc .badge{background:#33425c;color:#e7edf4}
[data-theme="dark"] .cwrap ul.sc .badge.lt{background:#2b5d86}
[data-theme="dark"] .cwrap .empty{color:#4a5568}
[data-theme="dark"] .more{background:#1c2740;color:var(--ink);border-color:rgba(255,255,255,.14)}
[data-theme="dark"] .lks a{background:#1c2740;color:#d6dee8}
[data-theme="dark"] .lks a:hover{background:#2a3a55;color:#fff}
[data-theme="dark"] .more:hover{background:#243247}
[data-theme="dark"] details.theme>summary:hover{background:#1c2740}
[data-theme="dark"] details.theme:hover{box-shadow:0 5px 16px rgba(0,0,0,.4)}
[data-theme="dark"] .stagebar{background:rgba(13,19,30,.92);border-top-color:rgba(255,255,255,.10)}
[data-theme="dark"] .stagebar .sb{background:#1c2740;color:var(--ink);border-color:rgba(255,255,255,.14)}
[data-theme="dark"] .stagebar .sb:hover{background:#243247}
[data-theme="dark"] .stagebar .sb.ph-foundation:not(.active){color:#6fd0e6;background:rgba(31,143,166,.15);border-color:rgba(89,198,221,.4)}
[data-theme="dark"] .stagebar .sb.ph-talent:not(.active){color:#f2c85f;background:rgba(226,169,0,.14);border-color:rgba(240,198,87,.4)}
[data-theme="dark"] .stagebar .sb.ph-elite:not(.active){color:#f2a06a;background:rgba(232,119,46,.14);border-color:rgba(240,151,94,.42)}
[data-theme="dark"] .stagebar .sb.ph-mastery:not(.active){color:#f28578;background:rgba(213,43,30,.15);border-color:rgba(240,126,114,.42)}
[data-theme="dark"] .stagebar .sb.active{background:var(--phc);color:#fff;border-color:var(--phc)}
[data-theme="dark"] .stagebar .sb.ph-talent.active{color:#3b2e00}
[data-theme="dark"] mark{color:#1d2630}
[data-theme="dark"] .pp-card{background:#172231}
[data-theme="dark"] .pp-h{color:var(--ink)}
[data-theme="dark"] .pp-b{background:#1c2740;color:var(--ink);border-color:rgba(255,255,255,.14)}
[data-theme="dark"] .pp-b:hover{background:#243247}
[data-theme="dark"] .pp-all{background:#212d40;color:var(--found-t)}
[data-theme="dark"] .pp-x{color:var(--mut)}
[data-theme="dark"] .abar{background:rgba(16,24,38,.96)}
[data-theme="dark"] .cedit{background:#141d2c;color:#e7edf4;border-color:rgba(255,255,255,.16)}
[data-theme="dark"] .cedit.changed{background:#2a1a18;border-color:var(--red)}
[data-theme="dark"] .glostab{background:#172231;border-color:rgba(255,255,255,.10)}
[data-theme="dark"] .glostab th{background:#1c2740;color:#9fb0d6}
[data-theme="dark"] .glostab td{border-top-color:rgba(255,255,255,.08)}
[data-theme="dark"] .glostab tr:hover td{background:#1c2740}
[data-theme="dark"] .glosadd{background:#172231;border-color:rgba(255,255,255,.10)}
/* Landingpage bleibt IMMER im hellen Look (Entscheid Michael/Bjoern): Im
   Dunkelmodus werden hier nur die Farbvariablen zurueckgepinnt, damit die
   Schrift auf den weissen Boxen dunkel und lesbar bleibt. Sportarten-Seiten
   und Popups behalten ihren Dunkelmodus. */
[data-theme="dark"] #home{--ink:#1d2630;--mut:#697080;--line:#e4e8ec;--card:#fff;--acc-bg:#eef2f6;--acc-line:rgba(29,38,48,.18)}
[data-theme="dark"] #home .sp-list{background:#fff;border-color:rgba(0,0,0,.1)}
[data-theme="dark"] #home .sp-opt{color:#1d2630}
[data-theme="dark"] #home .sp-opt .sp-ic{filter:none}
[data-theme="dark"] #home .sp-opt:hover,[data-theme="dark"] #home .sp-opt[aria-selected="true"]{background:#eef2f6;color:var(--red)}
/* diskreter Theme-Umschalter */
.themebtn{background:none;border:1px solid var(--line);border-radius:9px;width:33px;height:33px;padding:0;display:inline-flex;align-items:center;justify-content:center;cursor:pointer;color:var(--mut);transition:color .15s,border-color .15s,background .15s}
.themebtn:hover{color:var(--ink);border-color:var(--acc-line)}
.themebtn svg{width:16px;height:16px;fill:none;stroke:currentColor;stroke-width:2;stroke-linecap:round;stroke-linejoin:round}
.themebtn .ic-sun{display:none}
[data-theme="dark"] .themebtn .ic-sun{display:inline}
[data-theme="dark"] .themebtn .ic-moon{display:none}
#home .hero-top .themebtn{color:rgba(255,255,255,.82);border-color:rgba(255,255,255,.28)}
#home .hero-top .themebtn:hover{color:#fff;border-color:rgba(255,255,255,.5);background:rgba(255,255,255,.1)}
"""

RENDER_JS = r"""
// ---- Spalten-Layout (Admin: Zellen trennen/verbinden) ----
// Override "lay|<rid>" = JSON [[von,bis,schluessel,quelle],...] fuer eine Zeile
// (rid = data-rid der Zeile). Schluessel = data-k der Zelle; bestehende Zellen
// behalten ihren Schluessel (Index der Zelle im Generator), so bleiben alle
// Text-Overrides gueltig. Neue Teile ("s5-ab12") werden aus der Quellzelle
// geklont; ihr Text kommt als normales Override "<rid>|<schluessel>".
const LAY_PHR=[['foundation',0,2,'--phf'],['talent',3,6,'--pht'],['elite',7,8,'--phe'],['mastery',9,9,'--phm']];
function layPhase(i){for(var k=0;k<LAY_PHR.length;k++){if(i>=LAY_PHR[k][1]&&i<=LAY_PHR[k][2])return LAY_PHR[k][0];}return 'mastery';}
function layStyle(cell,a,b){
  var phs={},n=0;for(var i=a;i<=b;i++){var p=layPhase(i);if(!phs[p]){phs[p]=1;n++;}}
  Array.prototype.slice.call(cell.classList).forEach(function(c){if(c.indexOf('ph-')===0)cell.classList.remove(c);});
  var grad='';
  if(n>1){
    cell.classList.add('ph-multi');var w=b-a+1,st=[];
    LAY_PHR.forEach(function(p){if(p[2]<a||p[1]>b)return;
      var cen=((Math.max(p[1],a)+Math.min(p[2],b))/2-a+0.5)/w*100;st.push('var('+p[3]+') '+Math.round(cen)+'%');});
    grad='--mg:linear-gradient(90deg,'+st.join(',')+');';
  }else cell.classList.add('ph-'+layPhase(a));
  cell.setAttribute('style',grad+'grid-column: span '+(b-a+1));
  cell.dataset.from=a;cell.dataset.to=b;
}
function layCells(row){return Array.prototype.filter.call(row.children,function(c){return c.classList.contains('cell')&&c.dataset.k!=null;});}
function layOf(row){return layCells(row).map(function(c){var e=[+c.dataset.from,+c.dataset.to,c.dataset.k];if(c.dataset.src)e.push(c.dataset.src);return e;});}
function layParse(t){try{var a=JSON.parse(t);return Array.isArray(a)&&a.length?a:null;}catch(_){return null;}}
// Wendet ein Layout auf eine Zeile an. mk(quellzelle,schluessel) liefert die neue
// Zelle fuer Teile ohne bestehende Zelle. Passt das Layout nicht zur Zeile
// (Luecken, Ueberlappung, anderer Stufenbereich), bleibt die Zeile unveraendert.
function layApply(row,lay,mk){
  var cells=layCells(row);
  if(!cells.length||!lay)return false;
  var lo=Math.min.apply(null,cells.map(function(c){return +c.dataset.from;}));
  var hi=Math.max.apply(null,cells.map(function(c){return +c.dataset.to;}));
  var by={},seen={},exp=lo;
  cells.forEach(function(c){by[c.dataset.k]=c;});
  for(var i=0;i<lay.length;i++){
    var e=lay[i];
    if(!Array.isArray(e)||e.length<3||+e[0]!==exp||+e[1]<+e[0]||typeof e[2]!=='string'||!e[2]||seen[e[2]])return false;
    seen[e[2]]=1;exp=+e[1]+1;
  }
  if(exp!==hi+1)return false;
  var out=lay.map(function(e){
    var a=+e[0],b=+e[1],c=by[e[2]];
    if(!c){
      var src=by[e[3]]||cells.filter(function(x){return a>=+x.dataset.from&&a<=+x.dataset.to;})[0]||cells[0];
      c=mk(src,e[2]);c.dataset.k=e[2];
    }
    if(e[3])c.dataset.src=e[3];else delete c.dataset.src;
    layStyle(c,a,b);return c;
  });
  cells.forEach(function(c){if(out.indexOf(c)<0)c.remove();});
  out.forEach(function(c){row.appendChild(c);});
  return true;
}
// ---- Gemeinsamer Zellen-Renderer (Live-Seiten, Overrides UND Admin-Vorschau) ----
function _esc(s){return s.replace(/[&<>]/g,c=>({'&':'&amp;','<':'&lt;','>':'&gt;'}[c]));}
const SC_RE=/^((?:SC|ST|LT|TB)(?:\s?\d+[a-z]?)?(?:\s+[A-Za-zÀ-ÿ]{2,14})?)\s*[:.\)]\s*([\s\S]*)$/;
function _badge(l){l=l.trim();return '<span class="badge'+(/^LT(\b|\s?\d)/.test(l)?' lt':'')+'">'+_esc(l)+'</span>';}
const SNOW_RE=/^(on|off)[\s-]?snow:?$/i;
// ---- 1:1-Port von render_block / render_cell aus build.py ----
// WICHTIG: Aenderungen an der Zellen-Formatierung immer in BEIDEN Versionen
// machen (Python = Seiten-Build, JS = Admin-Vorschau + Admin-Korrekturen),
// sonst sieht derselbe Text je nach Herkunft verschieden aus.
const _UP=/^\p{Lu}/u, _AL=/\p{L}/u;
const LABELVAL_RE=/^([^:\n]{2,44}):[ \t ]+(\S[\s\S]*)$/;
function _titleLabel(lab){
  lab=(lab||'').trim();
  if(lab.length<2||lab.length>44)return false;
  if(!_UP.test(lab))return false;
  if(/[.!?]$/.test(lab)||lab.indexOf('. ')>=0)return false;
  return true;
}
function _headln(s){
  s=(s||'').trim();
  if(s.length<2||s.length>50)return false;
  if(/[.,;!?:]$/.test(s))return false;
  if(s.indexOf(',')>=0||s.indexOf(':')>=0)return false;
  if(!_UP.test(s))return false;
  return s.split(/\s+/).length<=6;
}
const _BUL=/^([•·‣]|[-–]\s)/;
function _isBul(l){return _BUL.test((l||'').trim());}
function _unbul(l){return (l||'').trim().replace(/^[•·‣\-–]+\s*/,'').trim();}
const _ABBR=["z.B.","z. B.","u.a.","u. a.","d.h.","d. h.","u.v.m.","o.ä.","u.ä.","ca.","bzw.",
  "inkl.","exkl.","max.","min.","Nr.","sek.","Sek.","Min.","Std.","etc.","usw.",
  "evtl.","ggf.","vs.","engl.","env.","p.ex.","p. ex.","c.-à-d.","ecc.","Bsp.","versch.","bspw.","mind.","insb.","sog.","vgl.","spez.","allg.","resp.","e.g.","i.e.","p.es.","p. es.","cfr."];
function _splitSent(text){
  let t=text;
  _ABBR.forEach(a=>{t=t.split(a).join(a.replace(/\./g,'\u0000'));});
  t=t.replace(/(\d)\.(\d)/g,'$1\u0000$2');
  t=t.replace(/\b(\d{1,2})\.(?=\s[A-ZÄÖÜ])/g,'$1\u0000');
  // ohne Lookbehind (aeltere Safari-Versionen kennen ihn nicht -> ganzes Skript waere kaputt)
  const parts=t.replace(/([.!?])\s+(?=[«"„(\[A-ZÄÖÜ0-9])/g,'$1\u0001').split('\u0001').map(p=>p.trim()).filter(Boolean);
  return parts.map(p=>{p=p.replace(/\u0000/g,'.').trim();if(p.endsWith('.')&&!p.endsWith('..'))p=p.slice(0,-1);return p;});
}
const _CONN=new Set(["um","damit","sodass","wobei","weil","da","wenn","falls","aber","sondern",
  "denn","dabei","während","bis","obwohl","indem","ohne","statt","anstatt","jedoch",
  "allerdings","sowie","respektive","resp","bzw","evtl","ggf","wodurch","womit",
  "welche","welcher","welches","was","also","dann","je","und","oder",
  "für","mit","im","in","auf","bei","von","zur","zum","nach","über","unter",
  "durch","gegen","an","am","aus","vor","als"]);
function _splitCommas(s){
  const parts=[];let depth=0,cur='';const n=s.length;
  for(let i=0;i<n;i++){const ch=s[i];
    if('([{'.indexOf(ch)>=0)depth++;else if(')]}'.indexOf(ch)>=0)depth=Math.max(0,depth-1);
    if(ch===','&&depth===0){
      const prevc=i>0?s[i-1]:'';
      if(/\d/.test(prevc)&&i+1<n&&/\d/.test(s[i+1])){cur+=ch;continue;}
      let j=i+1;while(j<n&&s[j]===' ')j++;
      let w='';while(j<n&&_AL.test(s[j])){w+=s[j];j++;}
      if(_CONN.has(w.toLowerCase())){cur+=ch;continue;}
      parts.push(cur);cur='';
    }else cur+=ch;
  }
  parts.push(cur);
  return parts.map(p=>p.trim()).filter(Boolean);
}
function _sentBullets(text){
  if(text.indexOf('\n')>=0||text.indexOf('•')>=0)return null;
  const items=[];
  _splitSent(text).forEach(s=>{const p=_splitCommas(s);if(p.length>=2)items.push(...p);else items.push(s);});
  return items.length>=2?items:null;
}
function _bulletsHtml(text){const it=_sentBullets(text);return it?'<ul class="bl">'+it.map(s=>'<li>'+_esc(s)+'</li>').join('')+'</ul>':null;}
function _bodyHtml(txt){
  txt=(txt||'').trim();if(!txt)return '';
  return _bulletsHtml(txt)||('<p>'+_esc(txt).replace(/\n/g,'<br>')+'</p>');
}
function _zoneBody(text){
  const lines=text.split('\n');
  if(lines.some(_isBul)){
    const items=lines.filter(_isBul).map(_unbul);
    const intro=lines.filter(l=>l.trim()&&!_isBul(l)).map(l=>l.trim()).join(' ');
    return [(intro?_esc(intro)+' ':'')+'<ul class="bl">'+items.filter(Boolean).map(i=>'<li>'+_esc(i)+'</li>').join('')+'</ul>',true];
  }
  const bl=_bulletsHtml(text);if(bl)return [bl,true];
  return [_esc(text).replace(/\n/g,'<br>'),false];
}
const ZONE_RE=/^(.{1,20}?)\s+(Off-Snow|On-Snow)\s*[:.]\s*([\s\S]*)$/;
function _zoneGroups(blocks){
  const parsed=[];
  for(const b0 of blocks){const b=b0.trim();if(!b)continue;
    const nl=b.indexOf('\n');const h0=nl<0?b:b.slice(0,nl),tail=nl<0?'':b.slice(nl+1);
    const m=h0.trim().match(ZONE_RE);if(!m)return null;
    const rest=m[3].trim();
    parsed.push([m[2],m[1].trim(),[rest,tail.trim()?tail:''].filter(Boolean).join('\n').trim()]);
  }
  if(parsed.length<2)return null;
  const order=[],buckets={};
  parsed.forEach(([z,l,t])=>{if(!buckets[z]){buckets[z]=[];order.push(z);}buckets[z].push([l,t]);});
  let out='';
  order.forEach(z=>{out+='<div class="zone"><span class="zlab">'+_esc(z)+'</span>';
    buckets[z].forEach(([l,t])=>{const [body,isList]=_zoneBody(t);
      out+=isList?'<div class="zsub zsub-l"><span class="zk">'+_esc(l)+'</span>'+body+'</div>'
                 :'<div class="zsub"><span class="zk">'+_esc(l)+'</span> '+body+'</div>';});
    out+='</div>';});
  return out;
}
function _snowZone(first,rest){
  const lab=/^on/i.test(first.trim())?'On-Snow':'Off-Snow';
  const items=[],other=[];
  (rest||'').split('\n').forEach(l=>{const ls=l.trim();if(!ls)return;
    if('-–•'.indexOf(ls[0])>=0)items.push(ls.replace(/^[-–•]+/,'').trim());
    else if(items.length)items[items.length-1]+=' '+ls;
    else other.push(ls);});
  let body='';
  if(other.length)body+='<p>'+_esc(other.join(' '))+'</p>';
  if(items.length)body+='<ul class="bl">'+items.filter(Boolean).map(i=>'<li>'+_esc(i)+'</li>').join('')+'</ul>';
  if(!body&&(rest||'').trim())body=_bodyHtml(rest);
  return '<div class="zone"><span class="zlab">'+lab+'</span>'+body+'</div>';
}
function structBlock(block){
  const b=(block||'').trim();
  if(!b)return '';
  if(b[0]==='*')return '<p>'+_esc(b).replace(/\n/g,'<br>')+'</p>';
  if(/^-{3,}$/.test(b))return '<hr class="chr">';
  const nl=b.indexOf('\n');const l0=(nl<0?b:b.slice(0,nl)).trim(),l1=nl<0?'':b.slice(nl+1);
  if(SNOW_RE.test(l0)&&l0!==l0.toUpperCase())return _snowZone(l0,l1);
  const mz=l0.match(/^\(\((.{1,28})\)\)$/);
  if(mz){const zb=_zoneBody(l1);return '<div class="zone"><span class="zlab">'+_esc(mz[1].trim())+'</span>'+zb[0]+'</div>';}
  const lines=b.split('\n');
  const nonempty=lines.map(l=>l.trim()).filter(Boolean);
  const bg=nonempty.map(l=>l.match(/^\[\[(.{1,28})\]\]\s*([\s\S]*)$/)||l.match(SC_RE));
  if(nonempty.length&&bg.filter(Boolean).length>=Math.max(1,nonempty.length-1)){
    return '<ul class="sc">'+nonempty.map((l,i)=>{const m=bg[i];return m?'<li>'+_badge(m[1])+' '+_esc(m[2].trim())+'</li>':'<li>'+_esc(l)+'</li>';}).join('')+'</ul>';
  }
  if(lines.some(_isBul)){
    const intro=[],items=[];
    lines.forEach(l=>{const ls=l.trim();if(_isBul(ls))items.push(_unbul(ls));else if(ls){if(!items.length)intro.push(ls);else items.push(ls);}});
    let out='';
    if(intro.length)out+='<p class="bi">'+_esc(intro[0])+'</p>';
    if(intro.length>1)out+='<p>'+_esc(intro.slice(1).join(' '))+'</p>';
    return out+'<ul class="bl">'+items.filter(Boolean).map(i=>'<li>'+_esc(i)+'</li>').join('')+'</ul>';
  }
  const ne=nonempty;
  // Fall A: mehrere "Label: Wert"-Zeilen -> je Titel + Wert
  const ms=ne.map(l=>l.match(LABELVAL_RE));
  if(ne.length>=2&&ms.every(Boolean)&&ms.every(m=>_titleLabel(m[1]))){
    return ms.map(m=>'<p class="bh">'+_esc(m[1].trim())+'</p>'+(m[2].trim()?'<p>'+_esc(m[2].trim())+'</p>':'')).join('');
  }
  const first=lines[0].trim();
  // Fall B: erste Zeile "Label: Wert" -> Titel + Rest
  const mf=first.match(LABELVAL_RE);
  if(mf&&_titleLabel(mf[1])){
    return '<p class="bh">'+_esc(mf[1].trim())+'</p>'+_bodyHtml([mf[2].trim()].concat(lines.slice(1)).join('\n').trim());
  }
  // Fall C: erste Zeile endet mit ":" -> Titelzeile + Rest
  const fc=first.replace(/^["«»'„“”]+/,'');
  if(first.endsWith(':')&&first.length>=2&&first.length<=60&&_UP.test(fc)){
    const head=first.slice(0,-1).trim();
    if(head)return '<p class="bh">'+_esc(head)+'</p>'+_bodyHtml(lines.slice(1).join('\n'));
  }
  // Fall D: kurze Titelzeile + Rest (ausser die Folgezeile sieht selbst wie ein Titel aus)
  if(lines.length>=2&&_headln(first)&&!_headln(lines[1].trim())){
    return '<p class="bh">'+_esc(first)+'</p>'+_bodyHtml(lines.slice(1).join('\n'));
  }
  // Fall E: einzelne kurze Titel-Phrase
  if(ne.length===1&&_headln(ne[0]))return '<p class="bh">'+_esc(ne[0])+'</p>';
  return _bodyHtml(b);
}
function _cleanWs(s){
  s=s.replace(/\t/g,' ');
  return s.split('\n').map(l=>l.replace(/ {2,}/g,' ').replace(/\s+$/,'')).join('\n').replace(/\n{3,}/g,'\n\n').trim();
}
function linkifyHtml(h){
  // Links im Fliesstext: "[Text](https://…)" und nackte http(s)-Adressen werden
  // klickbar. Laeuft auf bereits ESCAPETEM HTML; Platzhalter verhindern, dass
  // ein Link doppelt verarbeitet wird. Nur http/https, keine Anfuehrungszeichen
  // in der URL (kein Ausbruch aus dem href-Attribut moeglich).
  var keep=[];
  h=h.replace(/\[([^\[\]]+)\]\((https?:\/\/[^\s<>"')]+)\)/g,function(_,t,u){
    keep.push('<a class="txtlnk" href="'+u+'" target="_blank" rel="noopener">'+t+'</a>');
    return ''+(keep.length-1)+'';
  });
  h=h.replace(/(^|[\s>(])(https?:\/\/[^\s<>"']+)/g,function(_,pre,u){
    var tail='';var m=u.match(/[.,;:!?)]+$/);if(m){tail=m[0];u=u.slice(0,u.length-tail.length);}
    if(!u.replace(/^https?:\/\//,''))return _;
    keep.push('<a class="txtlnk" href="'+u+'" target="_blank" rel="noopener">'+u.replace(/^https?:\/\//,'')+'</a>');
    return pre+''+(keep.length-1)+''+tail;
  });
  return h.replace(/(\d+)/g,function(_,i){return keep[+i];});
}
// Eigenstaendige "[Text](URL)"-Zeile -> Link-Knopf GENAU an dieser Stelle
const LNKLINE=/^\[([^\]]{1,140})\]\((https?:\/\/[^\s)]+)\)$/;
function hasLinkLines(v){return String(v||'').split('\n').some(l=>LNKLINE.test(l.trim()));}
function lksHtml(lines){
  const seen={};let b='';
  lines.forEach(l=>{const m=l.trim().match(LNKLINE);
    if(!m||seen[m[2]])return;seen[m[2]]=1;
    b+='<a href="'+_esc(m[2])+'" target="_blank" rel="noopener">'+_esc(m[1].trim())+'</a>';});
  return b?'<div class="lks">'+b+'</div>':'';
}
function structCell(txt){
  txt=_cleanWs(txt||'');
  if(!txt)return '<div class="empty">–</div>';
  const blocks=txt.split(/\n\s*\n/);
  let inner=_zoneGroups(blocks);
  if(inner===null){
    const parts=[];
    blocks.forEach(bl=>{
      const tbuf=[],lbuf=[];
      const flushT=()=>{if(tbuf.length){const p=structBlock(tbuf.join('\n'));if(p)parts.push(p);tbuf.length=0;}};
      const flushL=()=>{if(lbuf.length){const p=lksHtml(lbuf);if(p)parts.push(p);lbuf.length=0;}};
      bl.split('\n').forEach(ln=>{
        if(LNKLINE.test(ln.trim())){flushT();lbuf.push(ln);}
        else{flushL();tbuf.push(ln);}
      });
      flushT();flushL();
    });
    inner=parts.join('');
  }
  return gsdWrap(linkifyHtml(inner))||'<div class="empty">–</div>';
}
// Geschlechtsspezifische Hinweise markieren - Gegenstueck zu gsd_wrap() im
// Generator, damit im Admin gespeicherte Korrekturen dieselbe Optik behalten.
const GSD_ICON="__GSD_ICON__", GSD_CAP="__GSD_CAP__";
const GSD_KW=/M[äa]dchen|Jungen|Knaben|filles|gar[cç]ons|ragazz[ei]|girls|boys|Adoleszenz|adolescence|adolescenza/i;
function gsdWrap(h){
  if(h.indexOf('pportunity')<0&&!GSD_KW.test(h))return h;
  var hold=[];
  h=h.replace(/<p>(\*(?:(?!<\/p>)[\s\S])*)<\/p>/g,function(all,body){
    if(!GSD_KW.test(body))return all;
    var lines=body.split('<br>').map(function(l){return l.trim().replace(/^\*\s*/,'');});
    hold.push('<div class="gsdbox"><img class="gsd-ic" src="'+GSD_ICON+'" alt="" loading="lazy">'
      +'<span class="gsd-tx"><b class="gsd-cap">'+GSD_CAP+'</b>'+lines.join('<br>')+'</span></div>');
    return '\x02'+(hold.length-1)+'\x02';
  });
  h=h.replace(/(^|[^\w])[Ww]indow of [Oo]pportunity(?!s)/g,function(all,pre){
    return pre+'<span class="gsdinl"><img class="gsd-ici" src="'+GSD_ICON+'" alt="">'+all.slice(pre.length)+'</span>';
  });
  return h.replace(/\x02(\d+)\x02/g,function(_,i){return hold[+i];});
}

"""

JS = r"""
function toggleTheme(){var r=document.documentElement;var d=r.getAttribute('data-theme')==='dark'?'light':'dark';r.setAttribute('data-theme',d);try{localStorage.setItem('ftem-theme',d);}catch(e){}}
const SPORT_IDS = __SPORT_IDS__;
const SPORT_MISSIONS = __SPORT_MISSIONS__;
const SPORT_NAMES = __SPORT_NAMES__;
const I18N = __I18N__;
const PAGELANG="__PAGELANG__";
const sections = [...document.querySelectorAll('section.sport')];
const home = document.getElementById('home');

// ---- Live-Overrides aus dem Admin-Bereich (Supabase) ----
const SUPA_URL="__SUPA_URL__", SUPA_KEY="__SUPA_KEY__";
// Alle Zeilen holen: Supabase liefert pro Abruf hoechstens 1000 Zeilen,
// darum seitenweise (Range) und stabil sortiert nachladen.
function ovAll(q){
  var out=[];
  function page(o){
    return fetch(SUPA_URL+'/rest/v1/ftem_overrides?select=cid,txt'+q+'&order=cid',
        {headers:{apikey:SUPA_KEY,Authorization:'Bearer '+SUPA_KEY,Range:o+'-'+(o+999)}})
      .then(function(r){if(!r.ok)throw 0;return r.json();})
      .then(function(rows){rows=rows||[];out=out.concat(rows);return rows.length<1000?out:page(o+1000);});
  }
  return page(0);
}
function loadOverrides(){
  if(!SUPA_URL||!SUPA_KEY)return Promise.resolve({});
  // Lastarm & ausfallsicher: nur die fuer die Seite relevanten Zeilen laden
  // (ohne Zaehler chatq|, Pruef-Referenzen rev| und Glossar gloss| - die braucht
  // nur der Admin-Bereich). Ergebnis 1 Min. im sessionStorage zwischenspeichern;
  // ist Supabase langsam oder nicht erreichbar, wird der letzte bekannte Stand
  // verwendet (egal wie alt) - die Seite selbst laeuft auch ganz ohne Korrekturen.
  const CK='ftem-ovr', TTL=60*1000;   // 1 Min.: Admin-Aenderungen erscheinen rasch
  let cached=null;
  try{cached=JSON.parse(sessionStorage.getItem(CK)||'null');}catch(_){}
  if(cached&&cached.t&&(Date.now()-cached.t)<TTL&&cached.m)return Promise.resolve(cached.m);
  return ovAll('&cid=not.like.chatq%7C*&cid=not.like.rev%7C*&cid=not.like.gloss%7C*')
    .then(rows=>{const m={};(rows||[]).forEach(x=>m[x.cid]=x.txt);
      try{sessionStorage.setItem(CK,JSON.stringify({t:Date.now(),m:m}));}catch(_){}
      return m;})
    .catch(()=>((cached&&cached.m)||{}));
}
function _fnv36(s){let h=0x811c9dc5;for(let i=0;i<s.length;i++){h^=s.charCodeAt(i);h=Math.imul(h,0x01000193)>>>0;}return h.toString(36);}
// ---- Startseite: "Wie viel trainieren?" automatisch aus "Trainingsstunden" ----
// data-auto: {st:[Stufen], idx:[Spaltenindizes], rows:[{l:Zeile, c:[{a,b,cid,v,bh}]}]}
// Texte = Admin-Override (Sprache zuerst, sonst geaenderter DE-Text) oder Basistext.
var _AUTO_DROP=/^(soll-?wert|referenzwerte?|valeur cible|valeurs de référence|valore (?:target|obiettivo)|valori di riferimento|target value|reference values?|-|–)$/i;
function autoWV(map){
  map=map||{};
  function pick(c){
    var l=map[c.cid+'|'+PAGELANG];if(l!=null&&PAGELANG!=='de')return l;
    var g=map[c.cid];if(g!=null&&_fnv36(g)!==c.bh)return g;
    return c.v;
  }
  function lines(t){var out=[];String(t||'').split('\n').forEach(function(l){l=l.replace(/^[•\-]\s*/,'').trim();
    if(!l||_AUTO_DROP.test(l))return;
    if(out.length&&/:$/.test(out[out.length-1]))out[out.length-1]+=' '+l;
    else if(out.length&&/^\(.*\)$/.test(l))out[out.length-1]+=' '+l;
    else out.push(l);});return out;}
  function run(root){root.querySelectorAll('[data-auto]').forEach(function(el){
    var D;try{D=JSON.parse(el.getAttribute('data-auto'));}catch(_){return;}
    var parts=[];
    D.rows.forEach(function(r){
      var per=D.idx.map(function(i,n){var c=r.c.filter(function(x){return x.a<=i&&i<=x.b;})[0];return {st:D.st[n],v:c?lines(pick(c)):[]};});
      if(per.every(function(p){return !p.v.length;}))return;
      var key=function(p){return p.v.join('\n');},out=[];
      if(per.every(function(p){return key(p)===key(per[0]);}))out=per[0].v.map(function(x){return '• '+x;});
      else{var grp=[];per.forEach(function(p){if(grp.length&&key(grp[grp.length-1].p)===key(p))grp[grp.length-1].s.push(p.st);else grp.push({s:[p.st],p:p});});
        grp.forEach(function(g){if(!g.p.v.length)return;out.push('• '+g.s[0]+(g.s.length>1?'–'+g.s[g.s.length-1]:'')+': '+g.p.v.join(', '));});}
      parts.push(r.l.toUpperCase()+'\n'+out.join('\n'));
    });
    el.innerHTML=structCell(parts.join('\n\n'));
  });}
  run(document);
  document.querySelectorAll('template').forEach(function(t){run(t.content);});
}
function applyOverrides(map){
  // Klartext-Ziele (Titel, Einleitungen, News): nur Text ersetzen, <b>/<i> erlaubt
  function plain(v){return _esc(v).replace(/&lt;(\/?)(b|i)&gt;/g,'<$1$2>').replace(/\n/g,'<br>');}
  // Sprachspezifische Overrides ("cid|fr" usw.) haben Vorrang und gelten nur auf
  // der jeweiligen Sprachseite. Deutsche Overrides (ohne Suffix) gelten als
  // Fallback auf allen Seiten - aber nur, wenn sie sich vom deutschen Quelltext
  // unterscheiden (data-bh), sonst wuerden sie die Uebersetzungen ueberdecken.
  const lm={},gm={};
  Object.keys(map).forEach(c=>{
    const m2=c.match(/^(.*)\|(fr|it|en)$/);
    if(m2){ if(m2[2]===PAGELANG) lm[m2[1]]=map[c]; }
    else gm[c]=map[c];
  });
  function pick(el){
    const cid=el.dataset.cid;
    if(lm[cid]!=null)return lm[cid];
    const v=gm[cid];
    if(v==null)return null;
    const bh=el.dataset.bh;
    if(bh&&_fnv36(v)===bh)return null;
    return v;
  }
  function patch(root){
    root.querySelectorAll('.ctext[data-cid]').forEach(el=>{
      const v=pick(el);
      if(v!=null){
        // Link-Zeilen "[Text](URL)" werden von structCell an Ort und Stelle zu
        // Knoepfen. Enthaelt das Override solche Zeilen, definieren SIE die
        // Links der Zelle - die alten Knoepfe unter der Zelle verschwinden.
        // Ohne Link-Zeilen bleiben die bisherigen Knoepfe stehen (aeltere
        // Overrides kennen die Schreibweise noch nicht).
        el.innerHTML=structCell(v);
        if(hasLinkLines(v)){
          const wrap=el.closest('.cwrap')||el.parentElement;
          [...wrap.children].forEach(ch=>{
            if(ch!==el&&ch.classList&&ch.classList.contains('lks'))ch.remove();
          });
        }
      }
    });
    root.querySelectorAll('.ovr-txt[data-cid]').forEach(el=>{
      const v=pick(el);
      if(v!=null){el.innerHTML=plain(v);}
    });
  }
  // Spalten-Layouts zuerst anwenden (neue Teil-Zellen bekommen danach ihre Texte)
  Object.keys(gm).forEach(k=>{
    if(k.indexOf('lay|')!==0)return;
    const rid=k.slice(4),lay=layParse(gm[k]);if(!lay)return;
    document.querySelectorAll('.r[data-rid]').forEach(row=>{
      if(row.dataset.rid!==rid)return;
      layApply(row,lay,(src,key)=>{
        const c=src.cloneNode(true);c.classList.remove('clamped','expanded');
        const t=c.querySelector('.ctext[data-cid]');if(t)t.dataset.cid=rid+'|'+key;
        return c;
      });
    });
  });
  patch(document);
  // Inhalte in <template> (Stufen-Popups, News-Overlay, "Was ist FTEM?") ebenfalls patchen
  document.querySelectorAll('template').forEach(t=>patch(t.content));
  tnoteInit();
}
// Bemerkungen zu Abschnitten: nur zeigen, wenn Text vorhanden; am Computer
// standardmaessig offen, am Handy zu (Platz sparen)
function tnoteInit(){
  const wide=window.matchMedia('(min-width:760px)').matches;
  document.querySelectorAll('details.tnote').forEach(d=>{
    const tx=d.querySelector('.tn-tx');const has=!!(tx&&tx.textContent.trim());
    d.hidden=!has;
    const th=d.closest('details.theme');const ic=th&&th.querySelector(':scope>summary .tni');if(ic)ic.hidden=!has;
    if(!d.dataset.init){d.open=wide;d.dataset.init='1';}
  });
}
tnoteInit();
// Stufen-Balken (F1–M) bleibt beim Scrollen sichtbar: Die Kopfzeile eines
// offenen Themas liegt im horizontal scrollenden .scroller, wo position:sticky
// nach oben nicht greift. Darum schwebt eine Kopie fix unter der Seitenleiste,
// solange man sich im Thema befindet, und rollt seitlich mit.
(function(){
  const fh=document.createElement('div');fh.className='fhead';fh.hidden=true;
  const inner=document.createElement('div');inner.className='fh-in';fh.appendChild(inner);
  document.body.appendChild(fh);
  let cur=null,clone=null,corner=null,raf=0;
  // jede Sportart hat ihre eigene Kopfleiste: die sichtbare nehmen (nicht einfach die erste)
  function topEdge(){let m=0;document.querySelectorAll('header.top').forEach(h=>{if(h.offsetParent||getComputedStyle(h).position==='fixed'){const r=h.getBoundingClientRect();if(r.height>0)m=Math.max(m,r.bottom);}});return Math.max(0,m);}
  function pick(){
    const t0=topEdge();
    const ths=document.querySelectorAll('details.theme[open]:not(.nohd)');
    for(const th of ths){
      const head=th.querySelector('.grid>.r.head');if(!head||!head.offsetParent)continue;
      const hr=head.getBoundingClientRect(),tr=th.getBoundingClientRect();
      if(hr.top<t0&&tr.bottom>t0+hr.height+30)return th;
    }
    return null;
  }
  function sync(){
    if(!cur)return;
    const sc=cur.querySelector('.scroller'),head=cur.querySelector('.grid>.r.head');
    const r=sc.getBoundingClientRect(),hr=head.getBoundingClientRect();
    fh.style.top=topEdge()+'px';fh.style.left=r.left+'px';fh.style.width=sc.clientWidth+'px';
    inner.style.transform='translateX('+(hr.left-r.left)+'px)';
    if(corner)corner.style.transform='translateX('+(r.left-hr.left)+'px)';
  }
  function onSc(){sync();}
  function upd(){
    raf=0;const th=pick();
    if(th!==cur){
      if(cur){const s=cur.querySelector('.scroller');if(s)s.removeEventListener('scroll',onSc);}
      cur=th;inner.innerHTML='';clone=corner=null;
      if(cur){
        const head=cur.querySelector('.grid>.r.head');
        clone=head.cloneNode(true);clone.style.width=head.getBoundingClientRect().width+'px';clone.style.gridTemplateColumns=getComputedStyle(head).gridTemplateColumns;clone.style.columnGap=getComputedStyle(head).columnGap;
        corner=clone.querySelector('.rl.corner');if(corner)corner.style.position='relative';
        inner.appendChild(clone);
        cur.querySelector('.scroller').addEventListener('scroll',onSc,{passive:true});
        // Klick auf eine Stufe im schwebenden Balken = Klick im Original (Spalte hervorheben)
        clone.addEventListener('click',e=>{const c=e.target.closest('.c.hd[data-idx]');if(!c)return;
          const o=head.querySelector('.c.hd[data-idx="'+c.dataset.idx+'"]');if(o)o.click();
          setTimeout(()=>{clone.querySelectorAll('.c.hd[data-idx]').forEach(x=>{const y=head.querySelector('.c.hd[data-idx="'+x.dataset.idx+'"]');x.classList.toggle('active',!!(y&&y.classList.contains('active')));});},0);});
      }
      fh.hidden=!cur;
    }
    sync();
  }
  function req(){if(!raf)raf=requestAnimationFrame(upd);}
  window.addEventListener('scroll',req,{passive:true});
  window.addEventListener('resize',req);
  document.addEventListener('toggle',req,true);
})();

// Sprachwechsel behaelt die aktuelle Sportart (#hash) bei
document.querySelectorAll('.langsw a').forEach(a=>a.addEventListener('click',()=>{a.href=a.dataset.f+location.hash;}));

// ---- pro Sportart gekapselte Interaktivitaet ----
function initSport(sec){
  const q = sec.querySelector('.q');
  const themes = [...sec.querySelectorAll('details.theme')];
  const grps = [...sec.querySelectorAll('h2.grp')];
  function setupClamp(){
    sec.querySelectorAll('.cell').forEach(cell=>{
      const w=cell.querySelector('.cwrap');const btn=cell.querySelector('.more');
      if(!w||!btn)return;
      if(w.scrollHeight>w.clientHeight+6){cell.classList.add('clamped');btn.hidden=false;}
      else{cell.classList.remove('clamped');btn.hidden=true;}
      btn.onclick=()=>{
        const ex=!cell.classList.contains('expanded');
        const row=cell.closest('.r')||cell.parentElement;
        row.querySelectorAll('.cell').forEach(c=>{
          c.classList.toggle('expanded',ex&&c.classList.contains('clamped'));
          const b2=c.querySelector('.more');if(b2&&!b2.hidden)b2.textContent=ex?I18N.less:I18N.more;
        });
      };
    });
  }
  // "mehr"-Knopf bei breiten (verbundenen) Zellen im sichtbaren Bereich halten:
  // statt fix rechts unten in der Zelle rueckt er beim Seitwaertsscrollen mit,
  // damit er auf jeder Stufe klickbar ist (Feedback Handy).
  function fixMore(){
    sec.querySelectorAll('details.theme[open]').forEach(dd=>{
      const scEl=dd.querySelector('.scroller'); if(!scEl)return;
      const vr=scEl.getBoundingClientRect().right;
      dd.querySelectorAll('.cell .more').forEach(b=>{
        if(b.hidden)return;
        const c=b.closest('.cell').getBoundingClientRect();
        let r=8+Math.max(0,c.right-(vr-6));
        r=Math.min(r,Math.max(8,c.width-74)); // nie aus der Zelle hinausschieben
        b.style.right=Math.round(r)+'px';
      });
    });
  }
  let _mt=false;
  function queueMore(){if(_mt)return;_mt=true;requestAnimationFrame(()=>{_mt=false;fixMore();});}
  sec.__clamp = function(){setupClamp();fixMore();};
  if(!q) return; // Platzhalter-Seite ohne Werkzeuge
  const cnt = sec.querySelector('.cnt');
  const hitEl = sec.querySelector('.hits');
  let marks = [], cur = -1;
  function updateHits(){
    if(!hitEl) return;
    const term = q.value.trim();
    if(!term){ hitEl.textContent=''; return; }
    if(!marks.length){ hitEl.textContent = I18N.noHits; return; }
    hitEl.textContent = (cur>=0 ? (cur+1)+'/' : '') + marks.length + ' ' + I18N.hitsWord;
  }
  function gotoMark(i){
    if(!marks.length) return;
    cur = ((i % marks.length) + marks.length) % marks.length;
    marks.forEach(x=>x.classList.remove('cur'));
    const m = marks[cur];
    m.classList.add('cur');
    const det = m.closest('details'); if(det && !det.open) det.open = true;
    const cell = m.closest('.cell');
    if(cell && cell.classList.contains('clamped') && !cell.classList.contains('expanded')){
      cell.classList.add('expanded');
      const btn = cell.querySelector('.more'); if(btn) btn.textContent = I18N.less;
    }
    m.scrollIntoView({block:'center', inline:'center', behavior:'smooth'});
    updateHits();
  }
  q.addEventListener('keydown', e=>{
    if(e.key==='Enter'){ e.preventDefault(); gotoMark(cur + (e.shiftKey ? -1 : 1)); }
  });
  function clearMarks(el){el.querySelectorAll('mark').forEach(m=>m.replaceWith(document.createTextNode(m.textContent)));el.normalize();}
  function run(){
    const term=q.value.trim().toLowerCase();
    themes.forEach(clearMarks);
    let vis=0;
    themes.forEach(t=>{
      if(!term){t.classList.remove('hidden');return;}
      const hit=t.textContent.toLowerCase().includes(term);
      t.classList.toggle('hidden',!hit);
      if(hit){vis++;t.open=true;
        const re=new RegExp('('+term.replace(/[.*+?^${}()|[\]\\]/g,'\\$&')+')','gi');
        t.querySelectorAll('.cwrap p,.cwrap li,.tt').forEach(node=>{
          const walk=document.createTreeWalker(node,NodeFilter.SHOW_TEXT,null);const tn=[];let n;
          while(n=walk.nextNode())tn.push(n);
          tn.forEach(x=>{if(x.nodeValue.toLowerCase().includes(term)){const sp=document.createElement('span');sp.innerHTML=x.nodeValue.replace(/[&<>]/g,c=>({'&':'&amp;','<':'&lt;','>':'&gt;'}[c])).replace(re,'<mark>$1</mark>');x.replaceWith(sp);}});
        });
      }
    });
    if(cnt)cnt.textContent=term?(vis+' '+I18N.hits):(themes.length+' '+I18N.themes);
    grps.forEach(g=>{let s=g.nextElementSibling,any=false;while(s&&s.classList.contains('theme')){if(!s.classList.contains('hidden'))any=true;s=s.nextElementSibling;}g.classList.toggle('hidden',!!term&&!any);});
    marks = [...sec.querySelectorAll('mark')];
    cur = -1;
    updateHits();
  }
  q.addEventListener('input',run);
  const qx=sec.querySelector('.qx');
  if(qx){function qtog(){qx.hidden=!q.value;}q.addEventListener('input',qtog);qx.onclick=()=>{q.value='';qtog();run();q.focus();};}
  const toggleAll=sec.querySelector('.toggleall');
  if(toggleAll){toggleAll.onclick=()=>{const open=!toggleAll.classList.contains('allopen');themes.forEach(t=>t.open=open);toggleAll.classList.toggle('allopen',open);var lbl=toggleAll.getAttribute(open?'data-close':'data-open');toggleAll.title=lbl;toggleAll.setAttribute('aria-label',lbl);if(open)setTimeout(sec.__clamp,50);};}
  const pdfBtn=sec.querySelector('.pdf');
  if(pdfBtn)pdfBtn.onclick=()=>openPrintPicker(sec);
  const chatBtn=sec.querySelector('.chatbtn');
  if(chatBtn)chatBtn.onclick=()=>openChat(sec);
  const fbtn=sec.querySelector('.fltbtn');
  if(fbtn)fbtn.onclick=()=>openFilter(sec);
  themes.forEach(t=>t.addEventListener('toggle',()=>{if(t.open){const sc=t.querySelector('.scroller');if(sc)sc.scrollLeft=sec.__sx||0;setTimeout(sec.__clamp,50);}}));
  window.addEventListener('resize',()=>{if(!sec.hidden)setTimeout(sec.__clamp,150);});
  // synchronisiertes Seitwaerts-Scrollen innerhalb der Sportart.
  // WICHTIG fuers Handy: programmatisch gesetzte Positionen loesen selbst
  // scroll-Events aus ("Echos"). Wuerden die zurueck in den gerade gewischten
  // Scroller schreiben, stoppt dessen Traegheits-Scrollen abrupt. Darum werden
  // Echos markiert (__prog) und ignoriert; synchronisiert werden nur offene Themen.
  const scrollers=[...sec.querySelectorAll('.scroller')];
  sec.__sx=0;
  scrollers.forEach(s=>s.addEventListener('scroll',()=>{
    queueMore();
    if(s.__prog!==undefined){delete s.__prog;return;}
    sec.__sx=s.scrollLeft;
    scrollers.forEach(o=>{
      if(o===s)return;
      const d=o.closest('details.theme');
      if(d&&!d.open)return;                      // zugeklappt: erst beim Oeffnen syncen
      if(Math.abs(o.scrollLeft-sec.__sx)>1){o.__prog=sec.__sx;o.scrollLeft=sec.__sx;}
    });
  },{passive:true}));
  // Stufen-Spalten hervorheben
  const active=new Set();
  function phaseIdx(i){return i<3?'foundation':i<7?'talent':i<9?'elite':'mastery';}
  function applyHl(){
    sec.querySelectorAll('.c.hd[data-idx]').forEach(h=>h.classList.toggle('active',active.has(+h.dataset.idx)));
    sec.querySelectorAll('.stagebar .sb').forEach(b=>{const on=active.has(+b.dataset.si);b.classList.toggle('active',on);b.setAttribute('aria-pressed',on?'true':'false');});
    sec.querySelectorAll('.cell').forEach(c=>{
      c.classList.remove('hl-foundation','hl-talent','hl-elite','hl-mastery');
      const f=+c.dataset.from,t=+c.dataset.to;
      let hl=false;
      for(const i of active){if(i>=f&&i<=t){c.classList.add('hl-'+phaseIdx(i));hl=true;break;}}
      // Phasenuebergreifende Zellen: Farbverlauf bei Hervorhebung ausblenden
      if(c.__mg===undefined)c.__mg=c.style.getPropertyValue('--mg')||null;
      if(c.__mg)c.style.setProperty('--mg',hl?'linear-gradient(rgba(0,0,0,0),rgba(0,0,0,0))':c.__mg);
    });
  }
  function toggleStage(i){const had=active.has(i);active.clear();if(!had)active.add(i);applyHl();}
  sec.querySelectorAll('.c.hd[data-idx]').forEach(h=>h.addEventListener('click',()=>toggleStage(+h.dataset.idx)));
  function scrollToStage(i){
    const d=sec.querySelector('details.theme[open]');
    if(!d)return;
    // Auch verbundene Zellen komplett zeigen: fruehester Spaltenstart aller
    // Zellen, die Stufe i enthalten (z. B. F1-2 -> beim Sprung auf F2 ab F1)
    let j=i;
    d.querySelectorAll('.cell').forEach(c=>{const f=+c.dataset.from,t=+c.dataset.to;if(i>=f&&i<=t&&f<j)j=f;});
    const h=d.querySelector('.c.hd[data-idx="'+j+'"]');
    if(!h)return;
    const sc=h.closest('.scroller');if(!sc)return;
    // Erste Spalte: ganz nach links (kein Restversatz).
    // Sonst: Spalte j beginnt 10px rechts der Kante der Beschriftungsbox. Deren weisser
    // Rand (box-shadow, 6-7px) verdeckt so die Vorgaenger-Spalte, ohne dass Spalte j
    // angeschnitten wird. Wichtig: ab der Box-Kante rechnen (nicht Scroller-Kante +
    // Breite), sonst fehlt der Raster-Innenabstand und die Spalte rutscht unter die
    // Beschriftung (abgeschnittener linker Rand).
    const rlb=d.querySelector('.rl');
    const redge=rlb?rlb.getBoundingClientRect().right:(sc.getBoundingClientRect().left+158);
    const x=j===0?0:Math.max(0, sc.scrollLeft + h.getBoundingClientRect().left - redge - 10);
    scrollers.forEach(o=>{o.scrollTo({left:x,behavior:'smooth'});});
    sec.__sx=x;
  }
  sec.querySelectorAll('.stagebar .sb').forEach(b=>b.addEventListener('click',()=>{const i=+b.dataset.si;toggleStage(i);if(active.has(i))scrollToStage(i);}));
  run();
}
sections.forEach(initSport);

// ---- Stufendossier: erst Stufe waehlen, dann kompakt nur diese Stufe drucken ----
// Seitenraender oben/unten ueber @page, damit auch Folgeseiten Luft haben
// (Feedback Bjoern: Inhalt klebte ab Seite 2 am oberen Rand).
const DOSSIER_CSS = '@page{size:A4 portrait;margin:10mm 0 12mm}'
 +'body.ddoc{background:#fff!important;margin:0;padding:2mm 12mm 2mm;color:#1d2630;font-family:system-ui,-apple-system,"Segoe UI",Roboto,Arial,sans-serif}'
 +'.ds-head{border-left:5px solid #b6c0cc;padding:1px 0 9px 12px;margin:0 0 13px}'
 +'.ds-head.ph-foundation{border-color:#1f8fa6}.ds-head.ph-talent{border-color:#e2a900}.ds-head.ph-elite{border-color:#e8772e}.ds-head.ph-mastery{border-color:#d52b1e}'
 +'.ds-title{font-size:15px;font-weight:800;line-height:1.2}.ds-stage{font-size:12px;font-weight:700;color:#5a6472;margin-top:2px}'
 +'.ds-grp{font-size:10.5px;font-weight:800;text-transform:uppercase;letter-spacing:.06em;color:#5a6472;margin:13px 0 5px}'
 +'.ds-theme{break-inside:avoid;margin:0 0 8px;border:1px solid #dfe4ea;border-radius:6px;overflow:hidden}'
 +'.ds-theme h3{font-size:11.5px;font-weight:800;margin:0;padding:6px 9px;background:#f4f6f8;border-bottom:1px solid #dfe4ea;color:#1d2630}'
 +'.ds-row{display:grid;grid-template-columns:118px 1fr;gap:10px;padding:6px 9px;border-top:1px solid #eef1f4;break-inside:avoid}'
 +'.ds-row:first-of-type{border-top:none}'
 +'.ds-l{font-size:9.5px;font-weight:700;color:#39424e;line-height:1.3}'
 +'.ds-c{font-size:10px;line-height:1.42}.ds-c .cwrap{padding:0!important;max-height:none!important;overflow:visible!important;font-size:10px!important;line-height:1.42!important;color:#1d2630!important}'
 +'.ds-c .cwrap .zlab{background:#eef1f4!important;color:#4a5462!important}'
 +'.ds-empty{font-size:11px;color:#8a929c;padding:14px 2px}';

// ---- Filter: Stufe und/oder Thema (ersetzt "Zu Thema springen...") ----------
const fmodal=document.createElement('div');
fmodal.className='fmodal';
fmodal.innerHTML='<div class="fbox"><div class="fbar"><svg viewBox="0 0 24 24" aria-hidden="true"><path d="M4 6h16M7 12h10M10 18h4"/></svg><b></b>'
 +'<button class="fx" type="button" aria-label="'+_esc(I18N.printClose)+'">&times;</button></div>'
 +'<div class="fsec"><div class="ft">'+_esc(I18N.fltStage)+'</div><div class="fchips"></div></div>'
 +'<div class="fsec"><div class="ft">'+_esc(I18N.fltTheme)+'</div><div class="fthemes"></div></div>'
 +'<div class="ffoot"><button class="freset" type="button">'+_esc(I18N.fltReset)+'</button>'
 +'<button class="fapply" type="button">'+_esc(I18N.fltApply)+'</button></div></div>';
document.body.appendChild(fmodal);
const fchips=fmodal.querySelector('.fchips'),fthemes=fmodal.querySelector('.fthemes'),fttl=fmodal.querySelector('.fbar b');
let fltSec=null;
fmodal.addEventListener('click',e=>{if(e.target===fmodal)fmodal.classList.remove('on');});
fmodal.querySelector('.fx').onclick=()=>fmodal.classList.remove('on');
document.addEventListener('keydown',e=>{if(e.key==='Escape'&&fmodal.classList.contains('on')){e._ovl=true;fmodal.classList.remove('on');}});
function _phc(i){return i<3?'pf':i<7?'pt':i<9?'pe':'pm';}
function openFilter(sec){
  fltSec=sec;
  const st=(sec.__flt&&sec.__flt.st)||[],th=(sec.__flt&&sec.__flt.th)||[];
  fttl.textContent=I18N.fltTitle+' · '+(SPORT_NAMES[sec.dataset.sport]||'');
  const sbs=[...sec.querySelectorAll('.stagebar .sb')];
  fchips.innerHTML=sbs.map((b,i)=>'<button type="button" class="fchip '+_phc(i)+(st.indexOf(i)>=0?' sel':'')+'" data-i="'+i+'">'+_esc(b.textContent.trim())+'</button>').join('');
  fchips.querySelectorAll('.fchip').forEach(c=>c.onclick=()=>c.classList.toggle('sel'));
  fthemes.innerHTML=[...sec.querySelectorAll('details.theme')].map(t=>{
    const ttl=(t.querySelector('summary .tt')||{textContent:t.id}).textContent.trim();
    return '<label class="fthx"><input type="checkbox" value="'+_esc(t.id)+'"'+(th.indexOf(t.id)>=0?' checked':'')+'><span>'+_esc(ttl)+'</span></label>';
  }).join('');
  fmodal.classList.add('on');
}
fmodal.querySelector('.fapply').onclick=()=>{
  if(!fltSec)return;
  fltSec.__flt={st:[...fchips.querySelectorAll('.fchip.sel')].map(c=>+c.dataset.i).sort((a,b)=>a-b),
                th:[...fthemes.querySelectorAll('input:checked')].map(i=>i.value)};
  applyFilter(fltSec);fmodal.classList.remove('on');
};
fmodal.querySelector('.freset').onclick=()=>{
  if(!fltSec)return;
  fltSec.__flt={st:[],th:[]};applyFilter(fltSec);fmodal.classList.remove('on');
};
function applyFilter(sec){
  const st=(sec.__flt&&sec.__flt.st)||[],th=(sec.__flt&&sec.__flt.th)||[];
  const sel=st.length?st:null;
  // Spalten ein-/ausblenden: Raster pro Zeile neu aufspannen, Zellen-Spannen
  // auf die Schnittmenge mit den gewaehlten Stufen kuerzen.
  sec.querySelectorAll('details.theme .grid .r').forEach(r=>{
    // Bei aktivem Stufen-Filter duerfen die Spalten wachsen und die Breite fuellen
    r.style.gridTemplateColumns=sel?('var(--lblw) repeat('+sel.length+',minmax(var(--colw),1fr))'):'';
    let any=false;
    [...r.children].forEach(c=>{
      if(c.classList.contains('hd')&&c.dataset.idx!==undefined){
        c.style.display=(!sel||sel.indexOf(+c.dataset.idx)>=0)?'':'none';
      }else if(c.classList.contains('cell')){
        const f=+c.dataset.from,t=+c.dataset.to;
        if(!sel){c.style.display='';c.style.gridColumn='span '+(t-f+1);any=true;}
        else{const n=sel.filter(i=>i>=f&&i<=t).length;
          if(!n){c.style.display='none';}
          else{c.style.display='';c.style.gridColumn='span '+n;any=true;}}
      }
    });
    if(!r.classList.contains('head'))r.style.display=(sel&&!any)?'none':'';
  });
  // Themen ein-/ausblenden
  sec.querySelectorAll('details.theme').forEach(t=>{
    const show=!th.length||th.indexOf(t.id)>=0;
    t.style.display=show?'':'none';
    if(show&&th.length)t.open=true;
  });
  // Bereichstitel ohne sichtbares Thema ausblenden
  sec.querySelectorAll('h2.grp').forEach(h=>{
    let el=h.nextElementSibling,vis=false;
    while(el&&!(el.tagName==='H2'&&el.classList.contains('grp'))){
      if(el.matches('details.theme')&&el.style.display!=='none'){vis=true;break;}
      el=el.nextElementSibling;
    }
    h.style.display=vis?'':'none';
  });
  // Hinweisbalken + Zaehler auf dem Knopf
  const n=st.length+th.length;
  const btn=sec.querySelector('.fltbtn'),bad=btn?btn.querySelector('.fltn'):null;
  if(bad){bad.hidden=!n;bad.textContent=n;}
  let info=sec.querySelector('.fltinfo');
  if(!n){if(info)info.remove();}
  else{
    if(!info){info=document.createElement('div');info.className='fltinfo';
      const w=sec.querySelector('.wrap');w.insertBefore(info,w.firstChild);}
    const sbs=[...sec.querySelectorAll('.stagebar .sb')].map(b=>b.textContent.trim());
    const tn=th.map(id=>{const t=document.getElementById(id);
      return t?(t.querySelector('summary .tt')||{textContent:id}).textContent.trim():id;});
    info.innerHTML='<b>'+_esc(I18N.fltActive)+'</b>'
      +'<span class="flt-tag">'+_esc(st.length?st.map(i=>sbs[i]).join(', '):I18N.fltAllS)+'</span>'
      +'<span class="flt-tag">'+_esc(th.length?tn.join(' · '):I18N.fltAllT)+'</span>'
      +'<button class="flt-clear" type="button">✕ '+_esc(I18N.fltClear)+'</button>';
    info.querySelector('.flt-clear').onclick=()=>{sec.__flt={st:[],th:[]};applyFilter(sec);};
  }
  if(sec.__clamp)setTimeout(sec.__clamp,60);
}

let ppSec=null;
const pick=document.createElement('div');
pick.className='printpick';pick.hidden=true;
pick.innerHTML='<div class="pp-card" role="dialog" aria-modal="true"><button class="pp-x" type="button" aria-label="'+I18N.printClose+'">&times;</button>'
  +'<div class="pp-h">'+I18N.printPick+'</div><div class="pp-grid"></div>'
  +'<button class="pp-all" type="button">'+I18N.printAll+'</button></div>';
document.body.appendChild(pick);
const ppGrid=pick.querySelector('.pp-grid');
function esc2(s){const d=document.createElement('div');d.textContent=(s==null?'':s);return d.innerHTML;}
function stageMeta(sec,i){
  const h=sec.querySelector('.c.hd[data-idx="'+i+'"]');
  const full=h?(h.querySelector('.st')||{}).textContent||'':'';
  const ph=h?([...h.classList].find(c=>c.indexOf('ph-')===0)||''):'';
  return {full:full,ph:ph};
}
function openPrintPicker(sec){
  ppSec=sec;ppGrid.innerHTML='';
  sec.querySelectorAll('.stagebar .sb').forEach(b=>{
    const i=+b.dataset.si,m=stageMeta(sec,i);
    const el=document.createElement('button');
    el.type='button';el.className='pp-b '+m.ph;el.dataset.si=i;
    el.textContent=b.textContent;el.title=m.full;
    ppGrid.appendChild(el);
  });
  pick.hidden=false;document.documentElement.style.overflow='hidden';
}
function closePrintPicker(){pick.hidden=true;document.documentElement.style.overflow='';}
pick.addEventListener('click',e=>{if(e.target===pick||e.target.closest('.pp-x'))closePrintPicker();});
document.addEventListener('keydown',e=>{if(e.key==='Escape'&&!pick.hidden)closePrintPicker();});
pick.querySelector('.pp-all').onclick=()=>{const s=ppSec;closePrintPicker();if(s){s.querySelectorAll('details.theme').forEach(t=>t.open=true);setTimeout(()=>window.print(),180);}};
ppGrid.addEventListener('click',e=>{const b=e.target.closest('.pp-b');if(!b||!ppSec)return;const s=ppSec,i=+b.dataset.si;closePrintPicker();setTimeout(()=>printStage(s,i),60);});
function buildDossier(sec,i){
  const sportName=(sec.querySelector('header.top h1')||{}).textContent||'';
  const m=stageMeta(sec,i);
  let out='<div class="ds-head '+m.ph+'"><div class="ds-title">'+esc2(sportName)+'</div><div class="ds-stage">'+esc2(I18N.dossier)+' · '+esc2(m.full)+'</div></div>';
  const wrap=sec.querySelector('.wrap');if(!wrap)return out+'<div class="ds-empty">–</div>';
  let any=false;
  [...wrap.children].forEach(ch=>{
    if(ch.matches&&ch.matches('h2.grp')){out+='<div class="ds-grp">'+esc2(ch.textContent)+'</div>';}
    else if(ch.matches&&ch.matches('details.theme')){
      const title=(ch.querySelector('.tt')||{}).textContent||'';
      let rows='';
      ch.querySelectorAll('.r').forEach(r=>{
        if(r.classList.contains('head'))return;
        const rl=r.querySelector('.rl');
        const label=(rl&&!rl.classList.contains('nolbl'))?rl.textContent.trim():'';
        const cell=[...r.querySelectorAll('.cell')].find(c=>i>=+c.dataset.from&&i<=+c.dataset.to);
        if(!cell)return;
        const cw=cell.querySelector('.cwrap');
        if(!cw)return;
        const clone=cw.cloneNode(true);
        clone.querySelectorAll('.lks').forEach(el=>el.remove());          // Dokument-Links raus
        clone.querySelectorAll('a').forEach(a=>a.replaceWith(document.createTextNode(a.textContent)));
        const plain=clone.textContent.trim();
        if(!plain||plain==='–')return;
        rows+='<div class="ds-row"><div class="ds-l">'+esc2(label)+'</div><div class="ds-c"><div class="cwrap">'+clone.innerHTML+'</div></div></div>';
      });
      if(rows){out+='<section class="ds-theme"><h3>'+esc2(title)+'</h3>'+rows+'</section>';any=true;}
    }
  });
  if(!any)out+='<div class="ds-empty">–</div>';
  return out;
}
function printStage(sec,i){
  const win=window.open('','_blank');
  if(!win){alert(I18N.popupBlocked);return;}
  const appcss=(document.querySelector('style')||{}).textContent||'';
  const body=buildDossier(sec,i);
  const doc=win.document;
  doc.open();
  doc.write('<!DOCTYPE html><html lang="'+document.documentElement.lang+'"><head><meta charset="utf-8"><title>'+esc2(I18N.dossier)+'</title><style>'+appcss+'</style><style>'+DOSSIER_CSS+'</style></head><body class="ddoc">'+body+'</body></html>');
  doc.close();win.focus();
  setTimeout(()=>{try{win.print();}catch(e){}},500);
}

// ---- KI-Assistent (Chat) ----
const chatPanel=document.createElement('div');
chatPanel.className='chatpanel';chatPanel.hidden=true;
chatPanel.innerHTML='<div class="cp-card" role="dialog" aria-modal="true" aria-label="'+_esc(I18N.chatTitle)+'">'
 +'<div class="cp-head"><span class="cp-ic"><svg viewBox="0 0 24 24" aria-hidden="true"><path d="M21 11.5a8.4 8.4 0 0 1-12.4 7.4L3 20.5l1.6-5.4A8.4 8.4 0 1 1 21 11.5z"/><path d="M12 7.6l.85 2.05L15 10.5l-2.15.85L12 13.4l-.85-2.05L9 10.5l2.15-.85z"/></svg></span>'
 +'<span class="cp-t">'+_esc(I18N.chatTitle)+'</span><button class="cp-x" type="button" aria-label="'+_esc(I18N.printClose)+'">&times;</button></div>'
 +'<div class="cp-msgs"></div>'
 +'<form class="cp-form"><input class="cp-in" type="text" autocomplete="off" placeholder="'+_esc(I18N.chatPh)+'"><button class="cp-send" type="submit" aria-label="'+_esc(I18N.send)+'">&#10148;</button></form>'
 +'<div class="cp-note">'+_esc(I18N.chatNote)+'</div></div>';
document.body.appendChild(chatPanel);
const cpMsgs=chatPanel.querySelector('.cp-msgs'),cpForm=chatPanel.querySelector('.cp-form'),cpIn=chatPanel.querySelector('.cp-in'),cpSend=chatPanel.querySelector('.cp-send');
let chatSec=null,chatBusy=false;const chatHist=[];const chatWelcomed=new Set();
// Handy: Panel immer an den sichtbaren Bereich anpassen (Tastatur, Safari-Leisten),
// damit Kopfzeile mit X nie aus dem Bild rutscht. Zurueck-Taste schliesst den Coach.
const cpTouch=window.matchMedia&&window.matchMedia('(pointer:coarse)').matches;
function cpFit(){if(chatPanel.hidden)return;const vv=window.visualViewport;
  if(vv){chatPanel.style.top=vv.offsetTop+'px';chatPanel.style.height=vv.height+'px';chatPanel.style.bottom='auto';}}
if(window.visualViewport){visualViewport.addEventListener('resize',cpFit);visualViewport.addEventListener('scroll',cpFit);}
function openChat(sec){chatSec=sec;chatPanel.hidden=false;document.documentElement.style.overflow='hidden';
  const id=sec.dataset.sport;
  if(!chatWelcomed.has(id)){cpMsgs.innerHTML='';chatHist.length=0;addMsg('a',I18N.chatWelcome);addExamples();chatWelcomed.add(id);}
  cpFit();
  try{if(!(history.state&&history.state.ftemChat))history.pushState({ftemChat:1},'',location.href);}catch(_){}
  // auf dem Handy nicht automatisch die Tastatur oeffnen (verschiebt sonst die Ansicht)
  if(!cpTouch)setTimeout(()=>cpIn.focus(),60);}
function addExamples(){var ex=I18N.chatExamples||[];if(!ex.length)return;
  var wrap=document.createElement('div');wrap.className='cp-chips';
  ex.forEach(function(q){var b=document.createElement('button');b.type='button';b.className='cp-chip';b.textContent=q;
    b.onclick=function(){cpIn.value=q;if(cpForm.requestSubmit)cpForm.requestSubmit();else cpForm.dispatchEvent(new Event('submit',{cancelable:true}));};
    wrap.appendChild(b);});
  cpMsgs.appendChild(wrap);cpMsgs.scrollTop=cpMsgs.scrollHeight;}
function closeChat(fromPop){if(chatPanel.hidden)return;
  try{cpIn.blur();}catch(_){}
  chatPanel.hidden=true;document.documentElement.style.overflow='';
  chatPanel.style.top='';chatPanel.style.height='';chatPanel.style.bottom='';
  if(!fromPop){try{if(history.state&&history.state.ftemChat)history.back();}catch(_){}}}
window.addEventListener('popstate',function(){if(!chatPanel.hidden)closeChat(true);});
chatPanel.addEventListener('click',e=>{if(e.target===chatPanel||e.target.closest('.cp-x'))closeChat();});
document.addEventListener('keydown',e=>{if(e.key==='Escape'&&!chatPanel.hidden){closeChat();e._ovl=true;}});
function linkify(t){var d=document.createElement('div');d.textContent=t;var h=d.innerHTML;
  h=h.replace(/\*\*([^*]+)\*\*/g,'<strong>$1</strong>');
  h=h.replace(/^\s*#{1,6}\s*(.+)$/gm,'<strong>$1</strong>');
  h=h.replace(/(https?:\/\/[^\s<)]+)/g,'<a href="$1" target="_blank" rel="noopener">$1</a>');
  return h;}
function addMsg(role,text,think){const d=document.createElement('div');d.className='cp-msg '+role+(think?' think':'');
  if(role==='a'&&!think)d.innerHTML=linkify(text);else d.textContent=text;
  cpMsgs.appendChild(d);cpMsgs.scrollTop=cpMsgs.scrollHeight;return d;}
const _CST=['F1','F2','F3','T1','T2','T3','T4','E1','E2','M'];
// Zelltext mit Zeilenumbruechen (textContent klebt Absaetze/Listenpunkte zusammen)
function _cellTxt(el){let o='';(function w(n){if(n.nodeType===3){o+=n.nodeValue;return;}if(n.nodeType!==1)return;
  const t=n.tagName;if(t==='BR'){o+='\n';return;}const blk=/^(P|LI|DIV|UL|OL|H[1-6]|TR)$/.test(t);
  if(blk)o+='\n';if(t==='LI')o+='• ';n.childNodes.forEach(w);if(blk)o+='\n';})(el);
  return o.split('\n').map(l=>l.replace(/\s+/g,' ').trim()).filter(Boolean).join(' / ');}
function gatherChatContext(sec){
  const parts=['Format: Jede Zeile beginnt mit der Stufe bzw. dem Stufenbereich in eckigen Klammern, für den der Inhalt gilt (z.B. [T1–T2]). Inhalte nur für diese Stufen verwenden.'];
  sec.querySelectorAll('details.theme').forEach(t=>{
    const title=((t.querySelector('.tt')||{}).textContent||'').trim();if(title)parts.push('## '+title);
    t.querySelectorAll('.r').forEach(r=>{if(r.classList.contains('head'))return;
      const rl=r.querySelector('.rl');const label=(rl&&!rl.classList.contains('nolbl'))?rl.textContent.trim():'';
      // Jede Zelle mit ihrer Stufe (bzw. ihrem Stufenbereich) beschriften, damit
      // die KI Werte nie aus der Nachbarspalte uebernimmt. Gleicher Text in
      // mehreren Zellen wird zusammengefasst, die Stufen bleiben erhalten.
      const order=[];const byTxt=new Map();
      r.querySelectorAll('.cell').forEach(cl=>{const c=cl.querySelector('.cwrap');if(!c)return;
        const x=_cellTxt(c);if(!x||x==='–')return;
        const a=+cl.dataset.from,b=+cl.dataset.to;
        const st=(isNaN(a)||!_CST[a])?'':(_CST[a]+(b>a&&_CST[b]?'–'+_CST[b]:''));
        if(!byTxt.has(x)){byTxt.set(x,[]);order.push(x);}
        if(st)byTxt.get(x).push(st);});
      if(order.length){if(label)parts.push('### '+label);
        order.forEach(x=>{const st=byTxt.get(x);parts.push('- '+(st.length?'['+st.join(', ')+'] ':'')+x);});}
    });
  });
  let text=parts.join('\n');if(text.length>100000)text=text.slice(0,100000);
  const seenL=new Set();const links=[];
  sec.querySelectorAll('.lks a').forEach(a=>{const u=a.href;if(u&&!seenL.has(u)){seenL.add(u);links.push({t:(a.textContent||'').trim(),u:u});}});
  const name=(((sec.querySelector('header.top h1')||{}).textContent)||'').split('·')[0].trim();
  return {text:text,links:links,sport:name};
}
// Tageslimite: max. Fragen pro Tag und Browser (localStorage; Datum = Tageswechsel)
var CHAT_DAILY_LIMIT=10;
function chatQuota(){
  var today=new Date().toISOString().slice(0,10);
  try{
    var q=JSON.parse(localStorage.getItem('ftem-chatq')||'{}');
    if(q.day!==today)return {day:today,n:0};
    return {day:today,n:q.n||0};
  }catch(_){return {day:today,n:0};}
}
function chatQuotaInc(){
  try{var q=chatQuota();q.n++;localStorage.setItem('ftem-chatq',JSON.stringify(q));}catch(_){}
}
cpForm.addEventListener('submit',function(e){e.preventDefault();if(chatBusy||!chatSec)return;
  const qv=cpIn.value.trim();if(!qv)return;
  if(chatQuota().n>=CHAT_DAILY_LIMIT){addMsg('a',I18N.chatLimit);return;}
  var _ch=cpMsgs.querySelector('.cp-chips');if(_ch)_ch.remove();
  addMsg('u',qv);chatHist.push({role:'user',content:qv});cpIn.value='';
  chatBusy=true;cpSend.disabled=true;const thinking=addMsg('a','…',true);
  const ctx=gatherChatContext(chatSec);
  fetch('/.netlify/functions/chat',{method:'POST',headers:{'content-type':'application/json'},
    body:JSON.stringify({question:qv,context:ctx.text,links:ctx.links,sport:ctx.sport,lang:document.documentElement.lang,history:chatHist.slice(0,-1)})})
   .then(r=>r.json().then(j=>({ok:r.ok,j:j})).catch(()=>({ok:false,j:{}})))
   .then(function(res){thinking.remove();
     if(res.ok&&res.j.answer){addMsg('a',res.j.answer);chatHist.push({role:'assistant',content:res.j.answer});chatQuotaInc();}
     else{addMsg('a',(res.j&&res.j.message)||I18N.chatErr);}})
   .catch(function(){thinking.remove();addMsg('a',I18N.chatErr);})
   .then(function(){chatBusy=false;cpSend.disabled=false;cpIn.focus();});
});

// ---- Sportarten-Popup auf der Startseite (Athlet:innen-Weg | Mission Swiss-Ski) ----
const heroNodes=[...document.querySelectorAll('.node')];
function closePops(){heroNodes.forEach(n=>n.classList.remove('open'));}
heroNodes.forEach(n=>{
  n.addEventListener('click',e=>{
    if(e.target.closest('.npop'))return;      // Klicks auf die Popup-Links normal durchlassen
    e.stopPropagation();
    const was=n.classList.contains('open');
    closePops();
    if(!was)n.classList.add('open');
  });
  n.addEventListener('keydown',e=>{
    if(e.key==='Enter'||e.key===' '){e.preventDefault();const was=n.classList.contains('open');closePops();if(!was)n.classList.add('open');}
  });
});
document.addEventListener('click',e=>{if(!e.target.closest('.node'))closePops();});

// ---- Mission Swiss-Ski im Iframe-Overlay ----
const mm=document.querySelector('.mmodal');
function openMission(url,title){
  if(extMobile(url))return;
  mm.querySelector('.mm-t').textContent=title;
  mm.querySelector('.mm-ext').href=url;
  const fr=mm.querySelector('.mm-frame');
  fr.classList.remove('ld');            // weich einblenden, sobald geladen (kein Flackern)
  fr.onload=()=>fr.classList.add('ld');
  fr.src=url;
  mm.hidden=false;document.body.style.overflow='hidden';
}
function closeMission(){mm.hidden=true;mm.querySelector('.mm-frame').src='about:blank';document.body.style.overflow='';
  // Kam man aus einem Info-Popup (z. B. «Was ist FTEM?»), dorthin zurueckkehren
  if(typeof mmReturn!=='undefined'&&mmReturn&&mmReturn.tpl&&document.getElementById(mmReturn.tpl)){
    const r=mmReturn;mmReturn=null;openInfo(r.tpl,r.t||'');
  }
}
mm.addEventListener('click',e=>{if(e.target===mm)closeMission();});
mm.querySelector('.mm-x').addEventListener('click',closeMission);
document.querySelectorAll('.np-mission').forEach(a=>a.addEventListener('click',e=>{
  e.preventDefault();e.stopPropagation();closePops();
  openMission(a.getAttribute('href'), a.dataset.title||'Mission Swiss-Ski');
}));
// Handy: externe Inhalte im neuen Tab statt im Overlay oeffnen - so bleibt die
// Startseite erhalten und man kommt sicher zurueck (auch als installierte App)
function extMobile(href){
  if(!window.matchMedia('(max-width:760px)').matches)return false;
  window.open(href,'_blank','noopener');return true;
}
document.addEventListener('keydown',e=>{
  if(e.key==='Escape'){ if(!mm.hidden){closeMission();e._ovl=true;} else closePops(); }
});

// ---- Inhalts-Overlay (News, Was ist FTEM?, Missions-Auswahl) ----
const im=document.querySelector('.imodal');
let mmReturn=null; // Ruecksprung: welches Info-Popup war offen, als das Iframe-Overlay aufging
function openInfo(tplId,title){
  im.__tpl=tplId;im.__title=title;
  im.querySelector('.im-body').innerHTML=document.getElementById(tplId).innerHTML;
  // Stufen-Popups: Titel aus dem (ggf. per Admin-Override angepassten) Inhalt ableiten
  if(tplId.indexOf('tpl-ph-')===0){
    const nm=im.querySelector('.im-body .ps-name'),rg=im.querySelector('.im-body .ps-rng');
    if(nm&&rg)title=nm.textContent.trim()+' · '+rg.textContent.trim();
  }
  if(tplId==='tpl-news'&&typeof newsFilter==='function')newsFilter(im);
  im.querySelector('.im-t').textContent=title;
  im.classList.toggle('wide', tplId.indexOf('tpl-ph-')===0);
  im.querySelector('.im-box').classList.remove('grown'); // frisch geoeffnet = kompakt
  im.hidden=false;
}
// Stufen-Popup: Akkordeon + automatisch so skalieren, dass der offene
// Abschnitt ohne Scrollen komplett sichtbar ist
function fitSec(d){
  const cols=d.querySelector('.ps-cols'), body=d.querySelector('.ps-secbody');
  if(!cols||!body)return;
  cols.style.transform='';cols.style.width='';body.style.height='';body.style.overflow='';
  const imb=im.querySelector('.im-body');
  // Fixierte Kopfzeile (Titel+Stufenleiste) ueberdeckt den oberen Rand des
  // Scrollbereichs: beim Anscrollen ihre Hoehe abziehen, sonst verschwindet
  // die Abschnitt-Zeile darunter
  const fx=imb.querySelector('.ps-fix.has-stb');
  const fxh=fx?fx.offsetHeight:0;
  if(window.matchMedia('(max-width:760px)').matches){
    // Handy: nicht verkleinern (wuerde die Spalten abschneiden), sondern
    // seitlich wischbar machen
    body.style.overflowX='auto';
    setTimeout(()=>{imb.scrollTo({top:Math.max(0,d.offsetTop-fxh-10),behavior:'smooth'});},40);
    return;
  }
  const avail=imb.clientHeight - d.querySelector('summary').getBoundingClientRect().height - 64;
  const need=cols.scrollHeight;
  if(need>avail&&avail>120){
    const r=Math.max(.5, avail/need);
    cols.style.transformOrigin='top left';
    cols.style.transform='scale('+r+')';
    cols.style.width=(100/r)+'%';
    body.style.height=Math.ceil(need*r+8)+'px';
    body.style.overflow='hidden';
  }
  setTimeout(()=>{imb.scrollTo({top:Math.max(0,d.offsetTop-fxh-10),behavior:'smooth'});},40);
}
im&&im.addEventListener('toggle',e=>{
  const d=e.target;
  if(!d.matches||!d.matches('.im-body details.ps-theme'))return;
  // Fenster nur so gross wie noetig: waechst, sobald ein Abschnitt offen ist
  const box=im.querySelector('.im-box');
  if(d.open)im.querySelectorAll('.im-body details.ps-theme').forEach(o=>{if(o!==d)o.open=false;});
  const anyOpen=!!im.querySelector('.im-body details.ps-theme[open]');
  if(box)box.classList.toggle('grown',anyOpen);
  if(!d.open)return;
  fitSec(d);
},true);
// Themen/Abschnitte: Auf-/Zuklappen zuverlaessig ueber die GESAMTE Balkenbreite
// (delegiert, gilt auch fuer nachgeladene Inhalte in Popups und Praesentation)
document.addEventListener('click',e=>{
  const su=e.target.closest('summary');
  if(!su)return;
  const d=su.parentElement;
  if(!d||!d.matches||!d.matches('details.theme,details.ps-theme'))return;
  if(e.target.closest('a,button,select,input'))return;
  e.preventDefault();
  d.open=!d.open;
});
function closeInfo(){im.hidden=true;}
if(im){
  im.addEventListener('click',e=>{if(e.target===im)closeInfo();});
  im.querySelector('.im-x').addEventListener('click',closeInfo);
}
document.querySelectorAll('[data-open]').forEach(b=>b.addEventListener('click',()=>{if(document.getElementById(b.dataset.open))openInfo(b.dataset.open,b.dataset.t||'');}));
// Direktlinks in der News-Box: extern oeffnen, ohne das News-Overlay auszuloesen
document.querySelectorAll('.news-box .nb-lnk').forEach(a=>a.addEventListener('click',e=>{
  e.stopPropagation();e.preventDefault();
  let href=a.getAttribute('href')||'';
  if(a.dataset.urls){try{
    const m=JSON.parse(a.dataset.urls);
    const sid=(typeof homeSport!=='undefined'&&homeSport&&homeSport.value)?homeSport.value:'';
    href=m[sid]||m['default']||href;
  }catch(_){}}
  window.open(href,'_blank','noopener');
}));

// Alle externen Links (Dokumente, News, Missionen) im Iframe-Overlay oeffnen
document.addEventListener('click',e=>{
  const a=e.target.closest('.lks a, .news-link, .np-mission, .mission-item');
  if(!a)return;
  e.preventDefault();
  let href=a.getAttribute('href')||'';
  // Sportart-abhaengige News-Links (data-urls: {sportId: url, default: url})
  if(a.dataset.urls){try{
    const m=JSON.parse(a.dataset.urls);
    const sec=sections.find(s=>!s.hidden);
    const sid=sec?sec.dataset.sport:((typeof homeSport!=='undefined'&&homeSport&&homeSport.value)?homeSport.value:'');
    href=m[sid]||m['default']||href;
  }catch(_){}}
  // www.swiss-ski.ch verbietet Einbettung (X-Frame-Options: deny) -> neuer Tab statt iframe
  let host='';try{host=new URL(href,location.href).hostname;}catch(_){}
  if(host==='www.swiss-ski.ch'||host==='swiss-ski.ch'){window.open(href,'_blank','noopener');return;}
  if(im&&!im.hidden){mmReturn={tpl:im.__tpl,t:im.__title};closeInfo();}else{mmReturn=null;}
  openMission(href, a.dataset.title||a.textContent.replace('↗','').trim());
});
document.addEventListener('keydown',e=>{if(e.key==='Escape'&&!e._ovl&&im&&!im.hidden){closeInfo();e._ovl=true;}});

// ---- Sportarten-Dropdown im Titel + Steady-Chat-Knopf ----
// Sportart im Athlet:innen-Weg wechseln: Verlaufseintrag ersetzen statt anhaengen,
// damit "Zurueck" im Browser wieder zur Startseite fuehrt und nicht durch alle Sportarten.
sections.forEach(s=>{const ss=s.querySelector('.sportsel2');if(ss)ss.addEventListener('change',e=>{location.replace('#'+e.target.value);});});
// Zurueck-Knopf oben links: kam man von der Startseite dieser Seite, einen Schritt
// zurueck im Verlauf (wie der Browser-Knopf); sonst Startseite ohne neuen Eintrag.
// Vorher war es ein Link auf "#": Das legte jedes Mal einen neuen Verlaufseintrag an,
// und der Browser-Zurueck-Knopf sprang danach wieder in den Athlet:innen-Weg.
var _fromHome=false;
window.addEventListener('hashchange',function(e){
  var o=(e.oldURL||'').split('#')[1]||'';
  if(SPORT_IDS.indexOf(decodeURIComponent(location.hash.slice(1)))>=0&&SPORT_IDS.indexOf(decodeURIComponent(o))<0)_fromHome=true;
  if(!location.hash||location.hash==='#')_fromHome=false;
});
document.querySelectorAll('header.top a.back').forEach(a=>a.addEventListener('click',e=>{
  e.preventDefault();
  if(_fromHome){history.back();return;}
  try{history.replaceState(null,'',location.pathname+location.search);}catch(_){}
  route();
}));
const steadyBtn=document.querySelector('.steady');
if(steadyBtn)steadyBtn.addEventListener('click',()=>{const sec=sections.find(x=>!x.hidden);if(sec)openChat(sec);});

// ---- Startseite: Stufen-Klick -> Kurz-Summary; Piste/AW-Knopf -> Athlet:innen-Weg ----
const homeSport=document.querySelector('.homesport');
document.querySelectorAll('.sportpick').forEach(sp=>{
  const btn=sp.querySelector('.sp-btn'), list=sp.querySelector('.sp-list'),
        lbl=sp.querySelector('.sp-lbl'), curic=sp.querySelector('.sp-cur-ic'),
        sel=sp.parentNode.querySelector('.homesport');
  const closeL=()=>{list.hidden=true;btn.setAttribute('aria-expanded','false');};
  btn.addEventListener('click',e=>{e.stopPropagation();const o=list.hidden;list.hidden=!o;btn.setAttribute('aria-expanded',String(o));});
  list.querySelectorAll('.sp-opt').forEach(li=>li.addEventListener('click',()=>{
    const v=li.dataset.val;
    if(sel){sel.value=v;sel.dispatchEvent(new Event('change'));}
    lbl.textContent=li.querySelector('span').textContent;
    curic.innerHTML=li.querySelector('.sp-ic').outerHTML;
    list.querySelectorAll('.sp-opt').forEach(x=>x.setAttribute('aria-selected','false'));
    li.setAttribute('aria-selected','true');
    closeL();
  }));
  document.addEventListener('click',e=>{if(!list.hidden&&!sp.contains(e.target))closeL();});
  document.addEventListener('keydown',e=>{if(e.key==='Escape')closeL();});
});
// "Mission <Sportart>" in der Fusszeile folgt der gewaehlten Sportart
function updMissionLbl(){
  const el=document.querySelector('.bb-msport');
  if(!el)return;
  const sid=(homeSport&&homeSport.value)?homeSport.value:SPORT_IDS[0];
  el.textContent=SPORT_NAMES[sid]||sid;
}
if(homeSport)homeSport.addEventListener('change',updMissionLbl);
updMissionLbl();
// Vorwahl per Link: /?sport=<id> stellt die Sportart im Wahlmenue der Landing-
// page ein (fuer Weiterleitungen alter my.ftem-Links, siehe netlify.toml).
// Eigene Sportart (Sportart-Wahl bzw. letzte Wahl im Menue) bleibt im Browser
// gespeichert ('ftem-sport') und ist beim naechsten Besuch vorgewaehlt. Eine
// Vorwahl per Link gilt nur fuer diesen Besuch und ueberschreibt sie nicht.
var SPORT_VIA_LINK=false, _spNoSave=false;
function setHomeSport(v,save){
  if(SPORT_IDS.indexOf(v)<0)return;
  _spNoSave=!save;
  var li=document.querySelector('.sportpick .sp-opt[data-val="'+v+'"]');
  if(li){li.click();}else if(homeSport){homeSport.value=v;homeSport.dispatchEvent(new Event('change'));}
  _spNoSave=false;
  if(save){try{localStorage.setItem('ftem-sport',v);}catch(_){}}
}
// Bewusste Wahl (Menue oder Sportart-Wahl, nicht automatische Vorwahl):
// als eigene Sportart merken und fuer die Statistik als "sportwahl" zaehlen.
var SPORT_CHOSEN=false, SPORT_OWN=false;
if(homeSport)homeSport.addEventListener('change',function(){
  if(_spNoSave)return;
  SPORT_CHOSEN=true;
  try{localStorage.setItem('ftem-sport',homeSport.value);}catch(_){}
  if(window.__statPick)window.__statPick(homeSport.value);
});
(function(){
  try{
    var q=new URLSearchParams(location.search).get('sport');
    if(q&&SPORT_IDS.indexOf(q)>=0){
      SPORT_VIA_LINK=true;setHomeSport(q,false);
      history.replaceState(null,'',location.pathname+location.hash);
      return;
    }
    var mine=localStorage.getItem('ftem-sport');
    if(mine&&SPORT_IDS.indexOf(mine)>=0){SPORT_OWN=true;if(homeSport&&homeSport.value!==mine)setHomeSport(mine,false);}
  }catch(_){}
})();
// News nur fuer bestimmte Sportarten (data-sports): je nach gewaehlter Sportart
// ein-/ausblenden; in der News-Box max. 3 Meldungen; "NEU" an der ersten sichtbaren.
function newsFilter(root){
  root=root||document;
  const sid=(homeSport&&homeSport.value)?homeSport.value:SPORT_IDS[0];
  root.querySelectorAll('[data-sports]').forEach(el=>{el.hidden=el.dataset.sports.split(' ').indexOf(sid)<0;});
  root.querySelectorAll('.news-box .nb-list').forEach(ul=>{let n=0;
    ul.querySelectorAll(':scope > li').forEach(li=>{if(li.dataset.sports&&li.hidden)return;n++;li.hidden=n>3;});});
  const cards=[...root.querySelectorAll('.news-card')];
  if(cards.length){root.querySelectorAll('.news-card .news-new').forEach(b=>b.remove());
    const first=cards.find(c=>!c.hidden);
    if(first){const m=first.querySelector('.news-meta');if(m){const b=document.createElement('span');b.className='news-new';b.textContent='NEU';m.appendChild(b);}}}
}
newsFilter(document);
if(homeSport)homeSport.addEventListener('change',()=>{newsFilter(document);if(im&&!im.hidden&&im.__tpl==='tpl-news')newsFilter(im);});
function goAW(){location.hash='#'+(homeSport&&homeSport.value?homeSport.value:SPORT_IDS[0]);}
// AW-Knopf exakt ueber der Bergspitze; Hover blendet die Piste ein
const awCta=document.querySelector('.aw-cta'), heroEl=document.querySelector('.home-hero'), heroSvg=document.querySelector('.heromt');
const heroNews=document.querySelector('.hero-top-r .news-box');
function posAW(){
  if(!awCta||!heroEl)return;
  // "Mobil-Layout" gilt auch fuer Tablets im Hochformat (dort ueberdeckte die
  // News-Box sonst die M-Kachel und den Athlet:innen-Weg-Knopf).
  if(window.innerWidth<=760||(window.innerWidth<=1100&&window.innerHeight>window.innerWidth)){
    // Mobil: Knopf oben zentriert (CSS); News-Box rechts unten im Panorama,
    // knapp ueber der Fusszeile (deren Hoehe je nach Sprache/Umbruch variiert).
    awCta.style.left='';awCta.style.top='';awCta.style.bottom='';
    if(heroNews&&heroEl.clientHeight){
      const bb=heroEl.querySelector('.bottombar');
      // Versatz der .hero-top-r wirklich messen (in der installierten App kommt
      // die Safe-Area der Statusleiste dazu - fixe 16px waren dort zu wenig).
      const htr=heroNews.offsetParent;
      const t=heroEl.clientHeight-(bb?bb.offsetHeight:120)-12-heroNews.offsetHeight-((htr&&htr.offsetTop)||16);
      heroNews.style.top=Math.max(120,Math.round(t))+'px';
    }
    return;
  }
  if(heroNews)heroNews.style.top='';
  awCta.style.bottom='';
  const w=heroEl.clientWidth,h=heroEl.clientHeight;
  if(!w||!h)return; // Startseite ausgeblendet (Sportart offen) -> keine falschen Positionen setzen
  // Desktop: rechts beschnittene viewBox (1600) -> Gipfel ruecken in die Mitte; Mobil volle Breite
  const VBW=window.innerWidth<=760?1896:1600;
  if(heroSvg)heroSvg.setAttribute('viewBox','0 110 '+VBW+' 876');
  const s=Math.max(w/VBW,h/876),ox=(w-VBW*s)/2;
  let lx=Math.round(1018*s+ox);
  // Nie in die rechte Spalte (Sportwahl/News) hineinragen - bei schmalen
  // Querformat-Fenstern rueckt der Knopf sonst unter die News-Box.
  const htrEl=heroEl.querySelector('.hero-top-r');
  if(htrEl){
    const lim=Math.round(htrEl.getBoundingClientRect().left-heroEl.getBoundingClientRect().left-awCta.offsetWidth-14);
    if(lx>lim)lx=Math.max(10,lim);
  }
  awCta.style.left=lx+'px';
  awCta.style.top=Math.max(10,Math.round((227-110)*s-awCta.offsetHeight-12))+'px';
}
window.addEventListener('resize',posAW);posAW();

// Knopf exakt ueber der Bergspitze positionieren (Bild-x 1018 bei 1896x986, YMin-Slice)
// Hamburger-Menue (Mission, Was ist FTEM?, App, Feedback, Admin/Praesentation)
const menuBtn=document.querySelector('.menu-btn'), menuPanel=document.querySelector('.menu-panel');
if(menuBtn&&menuPanel){
  menuBtn.addEventListener('click',e=>{e.stopPropagation();menuPanel.hidden=!menuPanel.hidden;menuBtn.setAttribute('aria-expanded',String(!menuPanel.hidden));});
  document.addEventListener('click',e=>{if(!menuPanel.hidden&&!e.target.closest('.menu-panel')&&!e.target.closest('.menu-btn')){menuPanel.hidden=true;menuBtn.setAttribute('aria-expanded','false');}});
  document.addEventListener('keydown',e=>{if(e.key==='Escape'&&!menuPanel.hidden){menuPanel.hidden=true;menuBtn.setAttribute('aria-expanded','false');}});
  // Eintraege, die ein Overlay oeffnen, schliessen das Menue
  menuPanel.querySelectorAll('[data-open],.np-sportmission').forEach(b=>b.addEventListener('click',()=>{menuPanel.hidden=true;menuBtn.setAttribute('aria-expanded','false');}));
  const mpx=menuPanel.querySelector('.mp-x');
  if(mpx)mpx.addEventListener('click',()=>{menuPanel.hidden=true;menuBtn.setAttribute('aria-expanded','false');});
}
const langBtn=document.querySelector('.lang-ic .lang-ic-btn'), langMenu=document.querySelector('.lang-ic-menu');
if(langBtn&&langMenu){
  langBtn.addEventListener('click',e=>{e.stopPropagation();langMenu.hidden=!langMenu.hidden;langBtn.setAttribute('aria-expanded',String(!langMenu.hidden));});
  document.addEventListener('click',e=>{if(!langMenu.hidden&&!e.target.closest('.lang-ic')){langMenu.hidden=true;langBtn.setAttribute('aria-expanded','false');}});
  document.addEventListener('keydown',e=>{if(e.key==='Escape'&&!langMenu.hidden){langMenu.hidden=true;langBtn.setAttribute('aria-expanded','false');}});
}
// FTEM-Knoepfe: Klick -> Stufen-Popup; Hover -> Zone am Berg waechst, andere Knoepfe schrumpfen
const fbtns=document.querySelector('.fbtns');
const zstops=[...document.querySelectorAll('#zonegrad stop')],zstops2=[...document.querySelectorAll('#zonegrad2 stop')];
const ZN=[0,.355,.406,.522,.573,.755,.848,1];
function ztarget(k){
  const t=ZN.slice();
  if(k==='m'){t[1]=.455;t[2]=.506;}
  else if(k==='e'){t[1]=.245;t[2]=.296;t[3]=.632;t[4]=.683;}
  else if(k==='t'){t[3]=.412;t[4]=.463;t[5]=.848;t[6]=.905;}
  else if(k==='f'){t[5]=.652;t[6]=.718;}
  return t;
}
let zcur=ZN.slice(),zraf=0;
function zoneAnim(k){
  if(!zstops.length)return;
  const tgt=ztarget(k),from=zcur.slice(),t0=performance.now();
  cancelAnimationFrame(zraf);
  const step=n=>{
    const p=Math.min(1,(n-t0)/280),e=1-Math.pow(1-p,3);
    zcur=from.map((v,i)=>v+(tgt[i]-v)*e);
    zstops.forEach((s,i)=>s.setAttribute('offset',zcur[i].toFixed(4)));
    zstops2.forEach((s,i)=>s.setAttribute('offset',zcur[i].toFixed(4)));
    if(p<1)zraf=requestAnimationFrame(step);
  };
  zraf=requestAnimationFrame(step);
}
document.querySelectorAll('.fbtnw').forEach(bd=>{
  const k=bd.dataset.ph;
  const open=()=>{
    const sid=homeSport&&homeSport.value?homeSport.value:SPORT_IDS[0];
    let id='tpl-ph-'+k+'-'+sid, tpl=document.getElementById(id);
    if(!tpl){id='tpl-ph-'+k;tpl=document.getElementById(id);}
    if(tpl){openInfo(id, tpl.dataset.t||'');}else{goAW();}};
  bd.addEventListener('click',open);
  const on=()=>{if(fbtns)fbtns.className='fbtns hv-'+k;zoneAnim(k);};
  const off=()=>{if(fbtns)fbtns.className='fbtns';zoneAnim(null);};
  bd.addEventListener('mouseenter',on);
  bd.addEventListener('mouseleave',off);
  bd.addEventListener('focus',on);
  bd.addEventListener('blur',off);
});
document.querySelectorAll('.aw-btn').forEach(el=>{
  el.addEventListener('click',goAW);
  el.addEventListener('keydown',e=>{if(e.key==='Enter'||e.key===' '){e.preventDefault();goAW();}});
});
document.addEventListener('click',e=>{const g=e.target.closest('.aw-go');if(g){closeInfo();goAW();}});
// "Mission Sportart": Mission der vorgewaehlten Sportart direkt im Iframe
document.querySelectorAll('.np-sportmission').forEach(b=>b.addEventListener('click',()=>{
  const id=homeSport&&homeSport.value?homeSport.value:SPORT_IDS[0];
  const u=SPORT_MISSIONS[id];
  if(u)openMission(u,(SPORT_NAMES[id]||id)+' \u2013 Mission Swiss-Ski');
  else openInfo('tpl-missions','Mission Swiss-Ski');
}));

// ---- Versteckter Praesentationsmodus (Symbol unten, Passwort) ----
const PRES_PW='__PRES_PW__';
function presOff(){document.body.classList.remove('pres');if(document.fullscreenElement)document.exitFullscreen().catch(()=>{});}
function presOn(){
  document.body.classList.add('pres');
  if(document.documentElement.requestFullscreen)document.documentElement.requestFullscreen().catch(()=>{});
  const sec=sections.find(s=>!s.hidden);
  if(sec){const ths=[...sec.querySelectorAll('details.theme')];ths.forEach((t,i)=>t.open=i===0);if(ths[0])ths[0].scrollIntoView({block:'start'});if(sec.__clamp)setTimeout(sec.__clamp,80);}
}
// ---- Praesentations-Deck: Konzept -> Website -> Stufen -> Athlet:innen-Weg ----
const PDLBL=__PDLBL__;
const deck=document.createElement('div');deck.className='presdeck';deck.hidden=true;
deck.innerHTML='<div class="pd-top"><span class="pd-name"></span>'
 +'<select class="pd-sportsel" aria-label="'+_esc(PDLBL.sport)+'">'+SPORT_IDS.map(id=>'<option value="'+id+'">'+_esc(SPORT_NAMES[id]||id)+'</option>').join('')+'</select>'
 +'<span class="pd-count"></span><button class="pd-x" type="button" aria-label="Ende">&times;</button></div>'
 +'<div class="pd-body"></div>'
 +'<button class="pd-prev" type="button" aria-label="'+_esc(I18N.navPrev)+'">&#8249;</button>'
 +'<button class="pd-next" type="button" aria-label="'+_esc(I18N.navNext)+'">&#8250;</button>';
document.body.appendChild(deck);
const pdBody=deck.querySelector('.pd-body'),pdName=deck.querySelector('.pd-name'),
      pdCount=deck.querySelector('.pd-count'),pdSport=deck.querySelector('.pd-sportsel');
let pdIdx=0;
function deckSlides(){
  const sid=pdSport.value;
  const ph=['f','t','e','m'].map(k=>{
    const el=document.getElementById('tpl-ph-'+k+'-'+sid)||document.getElementById('tpl-ph-'+k);
    return {id:el?el.id:null,t:el?(el.dataset.t||''):''};
  }).filter(s=>s.id);
  // Letzte Seite = Athlet:innen-Weg als iframe IM Praesentationsmodus
  return [{id:'tpl-info',t:PDLBL.concept},{id:'tpl-pres-web',t:PDLBL.web}]
    .concat(ph)
    .concat([{ifr:true,t:PDLBL.aw+' – '+(SPORT_NAMES[sid]||sid)}]);
}
function pdRender(){
  const sl=deckSlides(),n=sl.length;
  if(pdIdx<0)pdIdx=0;
  if(pdIdx>=n)pdIdx=n-1; // letzte Seite: bleiben (Esc oder X beendet)
  const s=sl[pdIdx];
  pdBody.classList.toggle('pd-hasifr',!!s.ifr);
  if(s.ifr){
    const self=(location.pathname.split('/').pop()||'index.html');
    pdBody.innerHTML='<iframe class="pd-ifr" src="'+self+'#'+pdSport.value+'" title="'+_esc(s.t)+'"></iframe>';
  }else{
    pdBody.innerHTML=document.getElementById(s.id).innerHTML;
    // Phasen-Folien: Bereiche (WAS/WIE VIEL/Umfeld) starten zugeklappt
    pdBody.querySelectorAll('details:not(.ps-theme)').forEach(d=>d.open=true);
  }
  pdName.textContent=s.t;
  pdCount.textContent=(pdIdx+1)+' / '+n;
  pdBody.scrollTop=0;
}
function openDeck(){
  pdSport.value=(homeSport&&homeSport.value)?homeSport.value:SPORT_IDS[0];
  pdIdx=0;deck.hidden=false;document.body.classList.add('deckon');
  if(document.documentElement.requestFullscreen)document.documentElement.requestFullscreen().catch(()=>{});
  pdRender();
}
function closeDeck(exitFs){
  deck.hidden=true;document.body.classList.remove('deckon');
  if(exitFs&&document.fullscreenElement)document.exitFullscreen().catch(()=>{});
}
pdBody.addEventListener('click',e=>{
  const c=e.target.closest('.pdw');if(!c)return;
  const sid=pdSport.value,name=SPORT_NAMES[sid]||sid,t=c.dataset.t||'';
  const self=(location.pathname.split('/').pop()||'index.html');
  const act=c.dataset.act;
  if(act==='aw'){openMission(self+'#'+sid, t+' \u2013 '+name);}
  else if(act==='stages'){openMission(self, t);}
  else if(act==='mission'){const u=SPORT_MISSIONS[sid];u?openMission(u,name+' \u2013 Mission Swiss-Ski'):openInfo('tpl-missions','Mission Swiss-Ski');}
  else if(act==='news'){openInfo('tpl-news',t);}
  else if(act==='coach'){const sec=sections.find(s=>s.dataset.sport===sid);if(sec)openChat(sec);}
  else if(act==='app'){openInfo('tpl-app',t);}
});
deck.querySelector('.pd-x').addEventListener('click',()=>closeDeck(true));
deck.querySelector('.pd-prev').addEventListener('click',()=>{pdIdx--;pdRender();});
deck.querySelector('.pd-next').addEventListener('click',()=>{pdIdx++;pdRender();});
pdSport.addEventListener('change',pdRender);
document.addEventListener('keydown',e=>{
  if(deck.hidden)return;
  if(e._ovl)return; // Escape hat soeben ein Overlay geschlossen -> Deck bleibt offen
  if((typeof chatPanel!=='undefined'&&!chatPanel.hidden)||(im&&!im.hidden)||(mm&&!mm.hidden))return;
  if(e.target&&(e.target.tagName==='SELECT'||e.target.tagName==='INPUT'))return;
  if(e.key==='Escape'){closeDeck(true);return;}
  if(['ArrowRight','ArrowDown','PageDown',' '].includes(e.key)){e.preventDefault();pdIdx++;pdRender();}
  else if(['ArrowLeft','ArrowUp','PageUp'].includes(e.key)){e.preventDefault();pdIdx--;pdRender();}
});
document.addEventListener('fullscreenchange',()=>{if(!document.fullscreenElement&&!deck.hidden)closeDeck(false);});

// Praesentationsmodus wird aus dem Admin-Bereich gestartet (index.html?pres=1).
// Das fruehere Passwortfeld auf der Seite ist entfernt (Entscheid Michael).
if(new URLSearchParams(location.search).get('pres')==='1'){
  try{history.replaceState(null,'',location.pathname+location.hash);}catch(_){}
  setTimeout(openDeck,250);
}
document.addEventListener('fullscreenchange',()=>{if(!document.fullscreenElement)document.body.classList.remove('pres');});
document.addEventListener('keydown',e=>{
  if(!document.body.classList.contains('pres'))return;
  if(e.key==='Escape'){presOff();return;}
  const sec=sections.find(s=>!s.hidden); if(!sec)return;
  if(['ArrowRight','ArrowDown','PageDown','ArrowLeft','ArrowUp','PageUp'].includes(e.key)){
    e.preventDefault();
    const ths=[...sec.querySelectorAll('details.theme')];
    let idx=ths.findIndex(t=>t.open);
    const fwd=['ArrowRight','ArrowDown','PageDown'].includes(e.key);
    idx = idx<0 ? 0 : Math.min(Math.max(idx+(fwd?1:-1),0),ths.length-1);
    ths.forEach((t,i)=>t.open=i===idx);
    ths[idx].scrollIntoView({block:'start'});
    if(sec.__clamp)setTimeout(sec.__clamp,80);
  }
});

// ---- Umschalten Startseite <-> Sportart (per #hash, Zurueck-Taste funktioniert) ----
function show(id){
  closePops();
  presOff();
  sections.forEach(s=>{const sel=s.querySelector('.sportsel2');if(sel)sel.value=s.dataset.sport;});
  const stb=document.querySelector('.steady');if(stb)stb.hidden=!id;
  if(home.hidden!==!!id)home.hidden = !!id;
  // Nur Sektionen anfassen, deren Zustand wirklich wechselt (grosses DOM -> weniger Ruckeln)
  sections.forEach(s=>{const w=s.dataset.sport!==id;if(s.hidden!==w)s.hidden=w;});
  window.scrollTo(0,0);
  // Zurueck auf die Startseite: AW-Knopf neu ueber der Bergspitze positionieren
  if(!id)requestAnimationFrame(posAW);
  if(id){
    const sec=sections.find(s=>s.dataset.sport===id);
    if(sec&&sec.__clamp)setTimeout(sec.__clamp,60);
  }
}
// ---- Interaktive Kurzanleitung (Tour) ----
// Startseite: Schritte mit Sprechblase am jeweiligen Element (einmal pro Browser,
// localStorage 'ftem-guide'); Athlet:innen-Weg: einmaliger Hinweis auf den
// FTEM-Coach ('ftem-guide-aw'). Der "?"-Knopf neben dem Globus startet die Tour neu.
var TOUR=null;try{TOUR=JSON.parse(document.getElementById('tour-data').textContent);}catch(_){}
var tourEl=null;
function tourVis(el){if(!el)return false;var r=el.getBoundingClientRect();if(!r.width||!r.height)return false;var cs=getComputedStyle(el);return cs.visibility!=='hidden'&&cs.display!=='none';}
function tourEnd(){if(!tourEl)return;tourEl.forEach(function(e){e.remove();});tourEl=null;window.removeEventListener('resize',tourPos);window.removeEventListener('scroll',tourPos,true);document.removeEventListener('keydown',tourKey);}
function tourKey(e){if(e.key==='Escape')tourEnd();}
var tourCur=null;
function tourPos(){
  if(!tourEl||!tourCur)return;
  var els=tourCur.els,pad=6,vw=innerWidth,vh=innerHeight,rs=els.map(function(e){return e.getBoundingClientRect();});
  var svg=tourEl[0],holes='';
  // Rahmen je Element (auf den sichtbaren Bereich begrenzt)
  var bx=rs.map(function(r){var x=Math.max(3,r.left-pad),y=Math.max(3,r.top-pad);
    return {x:x,y:y,w:Math.min(vw-3,r.right+pad)-x,h:Math.min(vh-3,r.bottom+pad)-y};});
  bx.forEach(function(r,i){holes+='<rect x="'+r.x+'" y="'+r.y+'" width="'+r.w+'" height="'+r.h+'" rx="12" fill="#000"/>';
    var g=tourEl[3+i];if(g){g.style.left=r.x+'px';g.style.top=r.y+'px';g.style.width=r.w+'px';g.style.height=r.h+'px';}});
  // kein viewBox: SVG-Einheiten = CSS-Pixel (sonst verschiebt die Skalierung
  // bei Bildschirm-Zoom/Scrollbalken die Aussparungen gegenueber den Rahmen)
  svg.innerHTML='<defs><mask id="tourmask"><rect width="100%" height="100%" fill="#fff"/>'+holes+'</mask></defs><rect width="100%" height="100%" fill="rgba(10,16,24,.55)" mask="url(#tourmask)"/>';
  // Sprechblase: zuerst neben der Gesamtflaeche aller hervorgehobenen Elemente
  // (unten/oben/rechts/links), sonst neben dem ersten Element, sonst mittig
  var tip=tourEl[1],tw=tip.offsetWidth,th=tip.offsetHeight,gap=14,m=10;
  var U={l:Math.min.apply(0,bx.map(function(r){return r.x;})),t:Math.min.apply(0,bx.map(function(r){return r.y;})),
         r:Math.max.apply(0,bx.map(function(r){return r.x+r.w;})),b:Math.max.apply(0,bx.map(function(r){return r.y+r.h;}))};
  var A={l:bx[0].x,t:bx[0].y,r:bx[0].x+bx[0].w,b:bx[0].y+bx[0].h};
  var clx=function(x){return Math.max(m,Math.min(vw-tw-m,x));},cly=function(y){return Math.max(m,Math.min(vh-th-m,y));};
  // Kandidaten der Reihe nach; genommen wird der erste, der kein hervorgehobenes Element verdeckt
  function cands(R){var c=[],cx=(R.l+R.r)/2,cy=(R.t+R.b)/2;
    if(R.b+gap+th<=vh-m)c.push({cls:'below',top:R.b+gap,left:clx(cx-tw/2),ax:cx});
    if(R.t-gap-th>=m)c.push({cls:'above',top:R.t-gap-th,left:clx(cx-tw/2),ax:cx});
    if(R.r+gap+tw<=vw-m)c.push({cls:'noarrow',top:cly(cy-th/2),left:R.r+gap});
    if(R.l-gap-tw>=m)c.push({cls:'noarrow',top:cly(cy-th/2),left:R.l-gap-tw});
    return c;}
  var C=(els.length>1?cands(U):[]).concat(cands(A),[{cls:'noarrow',top:vh-th-m,left:clx(vw/2-tw/2)},{cls:'noarrow',top:m,left:clx(vw/2-tw/2)}]);
  function frei(c){return bx.every(function(r){return c.left+tw<=r.x||c.left>=r.x+r.w||c.top+th<=r.y||c.top>=r.y+r.h;});}
  var P=C.filter(frei)[0]||C[0];
  tip.className='tour-tip '+P.cls;tip.style.top=P.top+'px';tip.style.left=P.left+'px';
  if(P.ax!=null)tip.style.setProperty('--ax',Math.max(18,Math.min(tw-18,P.ax-P.left))+'px');
}
// steps: [{h,p,sel}], i: Startschritt, fertig: Callback am Ende (auch bei Abbruch)
function tourShow(steps,i,fertig){
  tourEnd();
  var list=steps.map(function(st){var els=[];st.sel.forEach(function(q){document.querySelectorAll(q).forEach(function(e){if(tourVis(e))els.push(e);});});return {h:st.h,p:st.p,els:els};})
    .filter(function(st){return st.els.length;});
  if(!list.length){if(fertig)fertig();return;}
  i=Math.max(0,Math.min(i||0,list.length-1));tourCur=list[i];
  var a=tourCur.els[0],ar=a.getBoundingClientRect();
  if(ar.top<60||ar.bottom>innerHeight-60)a.scrollIntoView({block:'center',behavior:'auto'});
  var svg=document.createElementNS('http://www.w3.org/2000/svg','svg');svg.setAttribute('class','tour-dim');
  var tip=document.createElement('div');tip.className='tour-tip';tip.setAttribute('role','dialog');tip.setAttribute('aria-live','polite');
  var n=list.length,last=i===n-1,dots='';
  if(n>1)for(var k=0;k<n;k++)dots+='<i'+(k===i?' class="on"':'')+'></i>';
  function esc(x){var d=document.createElement('div');d.textContent=x;return d.innerHTML;}
  tip.innerHTML=(n>1?'<div class="tt-step">'+(i+1)+' / '+n+'</div>':'')+'<h3>'+esc(tourCur.h)+'</h3><p>'+esc(tourCur.p)+'</p>'
    +'<div class="tt-act"><span class="tt-dots">'+dots+'</span>'
    +(n>1&&!last?'<button type="button" class="tt-skip">'+esc(TOUR.skip)+'</button>':'')
    +(i>0?'<button type="button" class="tt-back">'+esc(TOUR.back)+'</button>':'')
    +'<button type="button" class="tt-go">'+esc(n===1?TOUR.ok:(last?TOUR.done:TOUR.next))+'</button></div>';
  // tourEl: [Abdunklung, Sprechblase, (frei), Ring je Element]; erstes Element = Anker, weitere gestrichelt
  tourEl=[svg,tip,document.createComment('tour')];
  tourCur.els.forEach(function(e,k){var g=document.createElement('div');g.className='tour-ring'+(k?' sub':'');tourEl.push(g);});
  tourEl.forEach(function(e){document.body.appendChild(e);});
  var done=function(){tourEnd();if(fertig)fertig();};
  tip.querySelector('.tt-go').onclick=function(){if(last)done();else tourShow(steps,i+1,fertig);};
  var bk=tip.querySelector('.tt-back');if(bk)bk.onclick=function(){tourShow(steps,i-1,fertig);};
  var sk=tip.querySelector('.tt-skip');if(sk)sk.onclick=done;
  svg.addEventListener('click',function(e){e.stopPropagation();});
  window.addEventListener('resize',tourPos);window.addEventListener('scroll',tourPos,true);document.addEventListener('keydown',tourKey);
  tourPos();
  // Elemente koennen sich nach dem Start noch bewegen (Einblend-Animationen,
  // Layout nach Bildladen, Hover-Effekte): Position jede Frame pruefen und
  // Rahmen/Sprechblase nachfuehren, sobald sich etwas verschoben hat.
  var sigLast='',me=tourEl;
  (function follow(){
    if(tourEl!==me)return;
    var sig=tourCur.els.map(function(e){var r=e.getBoundingClientRect();return Math.round(r.left)+','+Math.round(r.top)+','+Math.round(r.width)+','+Math.round(r.height);}).join('|')+'|'+innerWidth+'x'+innerHeight;
    if(sig!==sigLast){sigLast=sig;tourPos();}
    requestAnimationFrame(follow);
  })();
  tip.querySelector('.tt-go').focus({preventScroll:true});
}
// ---- Sportart-Wahl ("Waehle deine Sportart") ----
// Erscheint einmal nach der Tour, wenn man ueber die allgemeine Startseite kommt
// (nicht per Sportart-Link, nicht im Athlet:innen-Weg). "Spaeter" = nicht mehr fragen.
function sportPickDue(){
  try{
    if(!TOUR||!TOUR.pick||SPORT_VIA_LINK||location.hash||/[?&]pres=1/.test(location.search))return false;
    return !localStorage.getItem('ftem-sport')&&!localStorage.getItem('ftem-sport-asked');
  }catch(_){return false;}
}
function sportPick(){
  if(document.querySelector('.spsel-bg'))return;
  var P=TOUR.pick,h='';
  document.querySelectorAll('#home .sportpick .sp-opt').forEach(function(li){
    var img=li.querySelector('img'),nm=li.querySelector('span').textContent;
    h+='<button type="button" class="tile" data-val="'+li.dataset.val+'"><img src="'+img.getAttribute('src')+'" alt="">'+_esc(nm)+'</button>';
  });
  var bg=document.createElement('div');bg.className='spsel-bg';
  bg.innerHTML='<div class="spsel" role="dialog" aria-modal="true" aria-labelledby="spsel-t"><h2 id="spsel-t">'+_esc(P.t)+'</h2><p class="sub">'+_esc(P.sub)+'</p>'
    +'<div class="tiles">'+h+'</div><div class="foot"><span>'+_esc(P.note)+'</span><button type="button" class="later">'+_esc(P.later)+'</button></div></div>';
  function close(){bg.remove();document.removeEventListener('keydown',key);try{localStorage.setItem('ftem-sport-asked','1');}catch(_){}}
  function key(e){if(e.key==='Escape')close();}
  bg.querySelectorAll('.tile').forEach(function(t){t.onclick=function(){setHomeSport(t.dataset.val,true);close();};});
  bg.querySelector('.later').onclick=close;
  bg.addEventListener('click',function(e){if(e.target===bg)close();});
  document.addEventListener('keydown',key);
  document.body.appendChild(bg);
  try{localStorage.setItem('ftem-sport-asked','1');}catch(_){}
}
// Merken schon beim Start (nicht erst am Ende): wer die Tour mit Esc abbricht,
// die Seite verlaesst oder in den Athlet:innen-Weg wechselt, soll sie nicht erneut sehen.
function tourHome(){if(!TOUR)return;try{localStorage.setItem('ftem-guide','1');}catch(_){}tourShow(TOUR.steps,0,function(){var own=null;try{own=localStorage.getItem('ftem-sport');}catch(_){}if(!own&&!SPORT_VIA_LINK)setTimeout(sportPick,250);});}
// Kleiner, nicht blockierender Hinweis (Sprechblase) an einem Element.
// Verschwindet nach dur ms von selbst (Pause, solange Maus/Finger darauf),
// mit x oder bei Klick irgendwo anders. opts: {anchor, t, p, ps, btns:[{l,pri,fn}], dur}
var ftHintEl=null;
function ftHintClose(){if(!ftHintEl)return;var h=ftHintEl;ftHintEl=null;clearTimeout(h.__tm);document.removeEventListener('pointerdown',h.__out,true);window.removeEventListener('resize',h.__pos);window.removeEventListener('scroll',h.__pos,true);if(h.__a)h.__a.classList.remove('fh-pulse');h.remove();}
function ftHint(o){
  ftHintClose();
  var a=o.anchor;if(!a||!tourVis(a))return;
  var h=document.createElement('div');h.className='ft-hint';h.setAttribute('role','status');
  function e(x){var d=document.createElement('div');d.textContent=x;return d.innerHTML;}
  h.innerHTML='<button type="button" class="fh-x" aria-label="'+e(o.x||'')+'">×</button><b>'+e(o.t)+'</b>'
    +(o.ps?'<span class="fh-l">'+e(o.p)+'</span><span class="fh-s">'+e(o.ps)+'</span>':e(o.p))
    +(o.btns&&o.btns.length?'<div class="fh-act">'+o.btns.map(function(b,i){return '<button type="button" data-i="'+i+'"'+(b.pri?' class="pri"':'')+'>'+e(b.l)+'</button>';}).join('')+'</div>':'')
    +'<div class="fh-bar"><i></i></div>';
  var dur=o.dur||6000;h.style.setProperty('--dur',dur+'ms');
  document.body.appendChild(h);ftHintEl=h;h.__a=a;a.classList.add('fh-pulse');
  h.__pos=function(){var r=a.getBoundingClientRect(),w=h.offsetWidth,hh=h.offsetHeight,cx=r.left+r.width/2;
    var left=Math.max(12,Math.min(innerWidth-w-12,cx-w+40)),top=r.bottom+12,cls='below';
    if(top+hh>innerHeight-8){top=r.top-12-hh;cls='above';}
    h.classList.remove('below','above');h.classList.add(cls);h.style.left=left+'px';h.style.top=top+'px';
    h.style.setProperty('--ax',Math.max(18,Math.min(w-18,cx-left))+'px');};
  h.__pos();window.addEventListener('resize',h.__pos);window.addEventListener('scroll',h.__pos,true);
  var left=dur,start=Date.now();
  function arm(){start=Date.now();h.__tm=setTimeout(ftHintClose,left);}
  function pause(){if(h.classList.contains('paused'))return;clearTimeout(h.__tm);left-=Date.now()-start;h.classList.add('paused');}
  function resume(){if(!h.classList.contains('paused'))return;h.classList.remove('paused');arm();}
  h.addEventListener('mouseenter',pause);h.addEventListener('mouseleave',resume);
  h.addEventListener('touchstart',pause,{passive:true});h.addEventListener('focusin',pause);
  arm();
  h.querySelector('.fh-x').onclick=ftHintClose;
  h.querySelectorAll('.fh-act button').forEach(function(btn){btn.onclick=function(){var f=o.btns[+btn.dataset.i].fn;ftHintClose();if(f)f();};});
  h.__out=function(ev){if(!h.contains(ev.target)&&ev.target!==a)ftHintClose();};
  setTimeout(function(){document.addEventListener('pointerdown',h.__out,true);},0);
}
function firstGuide(){
  var b=document.querySelector('.gd-btn');if(b)b.addEventListener('click',function(){var m=document.querySelector('#home .lang-ic-menu');if(m)m.hidden=true;ftHintClose();tourHome();});
  try{
    if(!TOUR||!TOUR.hint||location.hash||/[?&]pres=1/.test(location.search))return;
    var newVisitor=!localStorage.getItem('ftem-guide'), pick=sportPickDue();
    if(!newVisitor&&!pick)return;
    // Statt automatischer Tour/Sportart-Wahl nur ein kleiner Hinweis (einmal pro Browser)
    setTimeout(function(){
      if(location.hash||!im.hidden||tourEl||document.querySelector('.spsel-bg'))return;
      try{localStorage.setItem('ftem-guide','1');localStorage.setItem('ftem-sport-asked','1');}catch(_){}
      var H=TOUR.hint;
      ftHint({anchor:document.querySelector('#home .gd-btn'),t:H.t,p:H.p,ps:H.ps,x:H.x,dur:6000,
        btns:[{l:H.tour,pri:true,fn:tourHome},{l:H.pick,fn:sportPick}]});
    },900);
  }catch(_){}
}
// Coach-Hinweis beim ersten Oeffnen des Athlet:innen-Wegs (kleine Sprechblase, nicht blockierend)
function coachTip(){
  try{
    if(!TOUR||localStorage.getItem('ftem-guide-aw')||/[?&]pres=1/.test(location.search))return;
    setTimeout(function(){
      var c=document.querySelector('.steady');
      if(!location.hash||!tourVis(c)||tourEl||!im.hidden)return;
      try{localStorage.setItem('ftem-guide-aw','1');}catch(_){}
      ftHint({anchor:c,t:TOUR.coach.h,p:TOUR.coach.p,x:(TOUR.hint||{}).x,dur:6000});
    },1200);
  }catch(_){}
}
function route(){
  document.documentElement.classList.remove('h'); // ab jetzt steuert JS die Sichtbarkeit
  const id=decodeURIComponent(location.hash.replace('#',''));
  show(SPORT_IDS.includes(id)?id:'');
  if(window.__statRoute)window.__statRoute(id);
  if(SPORT_IDS.includes(id)&&window.__statSport)window.__statSport(id);
}
// ---- anonyme Nutzungsstatistik (Tabelle ftem_stats) ----
// 1 "zugriff" pro Browser-Sitzung (sessionStorage-Waechter, wie Feedback/Club-App),
// 1 "sport|<id>" pro Sitzung und angeschauter Sportart. Keine Cookies, keine IDs,
// keine IP-Adressen. Fehlt die Tabelle, passiert still nichts (try/catch).
(function(){
  if(!SUPA_URL||!SUPA_KEY)return;
  // Automatische Besucher (Suchmaschinen, Ueberwachungsdienste, Testbrowser) nicht zaehlen
  try{var _ua=navigator.userAgent||'';
    if(navigator.webdriver||/bot|crawl|spider|slurp|headless|lighthouse|pagespeed|pingdom|uptime|monitor|statuscake|site24x7|checkly|preview|facebookexternalhit|whatsapp|python|curl|wget|phantom|selenium|puppeteer|playwright/i.test(_ua))return;
  }catch(_){}
  function once(kind,meta){
    try{
      var k='ftem-st-'+kind+(meta?'-'+meta:'');
      if(sessionStorage.getItem(k))return false;
      sessionStorage.setItem(k,'1');return true;
    }catch(_){return false;} // ohne sessionStorage lieber gar nicht zaehlen (sonst Doppelzaehlung)
  }
  function ev(kind,meta,force){
    if(!force&&!once(kind,meta))return;
    try{
      fetch(SUPA_URL+'/rest/v1/ftem_stats',{method:'POST',
        headers:{apikey:SUPA_KEY,Authorization:'Bearer '+SUPA_KEY,'Content-Type':'application/json',Prefer:'return=minimal'},
        body:JSON.stringify({kind:kind,meta:meta||null})}).catch(function(){});
    }catch(_){}
  }
  // Zugriff ueber die Netlify-Funktion "hit": sie ergaenzt die grobe Herkunft
  // (Land, Kanton, Ort - aus der IP abgeleitet, die IP wird nicht gespeichert).
  // Klappt das nicht (z.B. lokal geoeffnet), wird wie bisher direkt gezaehlt.
  if(once('zugriff',PAGELANG)){
    var direct=function(){ev('zugriff',PAGELANG,true);};
    try{
      fetch('/.netlify/functions/hit',{method:'POST',headers:{'Content-Type':'application/json'},body:JSON.stringify({l:PAGELANG})})
        .then(function(r){if(!r.ok)direct();}).catch(direct);
    }catch(_){direct();}
  }
  window.__statPick=function(sid){ev('sportwahl',sid);};
  // Aufruf Athlet:innen-Weg pro Sportart. Landet jemand nur wegen der automatischen
  // Vorwahl (erste Sportart, nichts gewaehlt, kein Link) dort, zaehlt der Aufruf erst
  // nach 20 s - wer vorher zu einer anderen Sportart oder zur Startseite wechselt,
  // war "falsch gelandet" und wird nicht gezaehlt.
  var initHash=location.hash, pend=null;
  function cancelPend(){if(pend){clearTimeout(pend.t);pend=null;}}
  window.__statRoute=function(id){if(pend&&pend.sid!==id)cancelPend();};
  window.__statSport=function(sid){
    if(pend&&pend.sid===sid)return;
    var deep=initHash&&decodeURIComponent(initHash.slice(1))===sid;
    var sure=sid!==SPORT_IDS[0]||SPORT_CHOSEN||SPORT_OWN||SPORT_VIA_LINK||deep;
    if(sure){ev('sport',sid);return;}
    try{if(sessionStorage.getItem('ftem-st-sport-'+sid))return;}catch(_){return;}
    pend={sid:sid,t:setTimeout(function(){pend=null;ev('sport',sid);},20000)};
  };
  // Link-Klicks: jeder Link, der die Seite verlaesst (Lernflink, swiss-ski.ch,
  // PDFs unter assets/ ...), einmal pro Sitzung und Link+Fundort. Gespeichert
  // werden nur Link, Linktext und Fundort (Sportart, Thema, Zeile, Stufe, Sprache).
  var STG=['F1','F2','F3','T1','T2','T3','T4','E1','E2','M'];
  function txt(e,n){return e?String(e.innerText||e.textContent||'').replace(/\s+/g,' ').trim().slice(0,n||80):'';}
  function linkCtx(a){
    var o={u:a.href,t:txt(a,80)||a.getAttribute('aria-label')||'',l:PAGELANG};
    var sec=a.closest('section.sport');if(sec)o.s=sec.getAttribute('data-sport')||'';
    var th=a.closest('details.theme');
    if(th){o.k=th.getAttribute('data-k')||th.getAttribute('data-title')||'';var tt=th.querySelector(':scope > summary .tt');o.th=txt(tt,60);}
    var im=a.closest('.imodal');if(im){o.a='Übersicht: '+txt(im.querySelector('.im-t'),50);}
    else if(!sec){var hs=a.closest('section,header,footer,nav,.bottombar,.mlist');
      o.a=hs?(hs.id||hs.className.split(' ')[0]||hs.tagName.toLowerCase()):'seite';}
    var r=a.closest('.r');if(r){var rl=r.querySelector(':scope > .rl');o.r=txt(rl,60);}
    var c=a.closest('.cell');
    if(c&&c.hasAttribute('data-from')){var f=+c.getAttribute('data-from'),t=+c.getAttribute('data-to');
      o.st=STG[f]+(t>f?'–'+STG[t]:'');}
    return o;
  }
  function onLink(e){
    var a=e.target&&e.target.closest?e.target.closest('a[href]'):null;if(!a)return;
    if(e.type==='auxclick'&&e.button!==1)return;
    var h=a.getAttribute('href')||'';
    if(!h||h.charAt(0)==='#'||/^javascript:/i.test(h)||a.closest('.langsw'))return;
    var u;try{u=new URL(a.href,location.href);}catch(_){return;}
    var intern=u.origin===location.origin&&!/\/assets\//.test(u.pathname);
    if(intern&&!/^(mailto|tel):/.test(u.protocol))return; // Seitenwechsel innerhalb FTEM nicht zaehlen
    try{var o=linkCtx(a);
      // eigene Dokumente ohne Versions-Anhang (?v=…) und ohne Domain speichern
      if(u.origin===location.origin){o.u=u.pathname.replace(/^.*\/assets\//,'assets/');}
      ev('link',JSON.stringify(o).slice(0,900));}catch(_){}
  }
  document.addEventListener('click',onLink,true);
  document.addEventListener('auxclick',onLink,true);
})();
// F1-M-Leiste waehrend des Scrollens ausblenden (nur Handy) - sie erscheint
// automatisch wieder, sobald das Scrollen stoppt.
(function(){
  var t=null;
  window.addEventListener('scroll',function(){
    if(!window.matchMedia('(max-width:760px)').matches)return;
    document.body.classList.add('is-scrolling');
    if(t)clearTimeout(t);
    t=setTimeout(function(){document.body.classList.remove('is-scrolling');},320);
  },{passive:true});
})();
// "Als App aufs Handy legen" ausblenden, wenn die Seite bereits als App laeuft
// (Standalone-Modus) oder die Installation erkannt wurde (appinstalled-Event,
// gemerkt im localStorage). iOS-Safari im Browser-Tab kann eine bestehende
// Installation nicht erkennen - dort verschwindet der Knopf erst nach dem
// ersten Oeffnen ueber das App-Icon.
(function(){
  function hideApp(){document.querySelectorAll('.bb-app,.mp-app').forEach(function(e){e.style.display='none';});}
  var standalone=(window.matchMedia&&window.matchMedia('(display-mode: standalone)').matches)||window.navigator.standalone===true;
  var flag=false;try{flag=localStorage.getItem('ftem-installed')==='1';}catch(_){}
  if(standalone){try{localStorage.setItem('ftem-installed','1');}catch(_){}}
  if(standalone||flag)hideApp();
  window.addEventListener('appinstalled',function(){try{localStorage.setItem('ftem-installed','1');}catch(_){}hideApp();});
})();
// App-Update-Hinweis: erscheint nur in der INSTALLIERTEN App auf iPhone/iPad,
// wenn ein neues Huellen-Paket (Icon/Splash/Vollbild) eine Neuinstallation
// braucht (NEED_SHELL im Generator setzen). Android aktualisiert die Huelle
// automatisch - dort ist kein Banner noetig. Die App merkt sich ihre
// Huellen-Generation im localStorage; beim Loeschen der App loescht iOS
// diesen Speicher mit -> nach der Neuinstallation ist die neue Generation
// vermerkt und das Banner verschwindet von selbst.
var SHELL_V=__SHELL_V__;
window.__shellBanner=function(need){
  var standalone=(window.matchMedia&&window.matchMedia('(display-mode: standalone)').matches)||window.navigator.standalone===true;
  var ios=/iPhone|iPad|iPod/i.test(navigator.userAgent)||(navigator.platform==='MacIntel'&&navigator.maxTouchPoints>1);
  if(!standalone||!ios)return false;
  var inst=0;
  try{
    inst=parseInt(localStorage.getItem('ftem-shellv')||'0',10)||0;
    if(!inst){inst=SHELL_V;localStorage.setItem('ftem-shellv',String(SHELL_V));}
    if(need&&parseInt(localStorage.getItem('ftem-shellv-x')||'0',10)>=need)return false;
  }catch(_){return false;}
  if(!need||inst>=need)return false;
  var old=document.querySelector('.updbar');if(old)old.remove();
  var d=document.createElement('div');d.className='updbar';d.setAttribute('role','status');
  d.innerHTML='<div class="updtxt"><b></b><span></span></div><button class="updx" aria-label="OK">✕</button>';
  d.querySelector('b').textContent=I18N.updTitle;
  d.querySelector('span').textContent=I18N.updBody;
  d.querySelector('.updx').addEventListener('click',function(){
    try{localStorage.setItem('ftem-shellv-x',String(need));}catch(_){}
    d.remove();
  });
  document.body.appendChild(d);
  return true;
};
__shellBanner(__NEED_SHELL__);
// Stufenleiste im Stufen-Popup: filtert die Spalten der drei Abschnitte auf
// eine Stufe («Alle X-Stufen» = zurueck zur Gesamtansicht). Das Popup wird bei
// jedem Oeffnen frisch aus dem Template geklont -> Leiste startet auf «Alle».
document.addEventListener('click',function(e){
  const b=e.target&&e.target.closest?e.target.closest('.ps-sb'):null;
  if(!b)return;
  const root=b.closest('.ph-sum');if(!root)return;
  root.querySelectorAll('.ps-sb').forEach(x=>x.classList.toggle('on',x===b));
  const st=b.dataset.st;
  root.querySelectorAll('.ps-theme').forEach(d=>{
    d.querySelectorAll('.ps-col').forEach(c=>{c.style.display=(st==='alle'||(c.dataset.st||'').split(' ').indexOf(st)>=0)?'':'none';});
    const pc=d.querySelector('.ps-cols');
    if(pc)pc.style.gridTemplateColumns=(st==='alle')?'':'minmax(220px,540px)';
  });
  // Die Abschnitte sind ein Akkordeon (immer nur einer offen): beim Filtern
  // mindestens den ersten oeffnen, damit die Auswahl sofort sichtbar ist.
  if(st!=='alle'&&!root.querySelector('.ps-theme[open]')){
    const f=root.querySelector('.ps-theme');if(f)f.open=true;
  }
});
window.addEventListener('hashchange',route);
route();firstGuide();coachTip();window.addEventListener('hashchange',function(){tourEnd();ftHintClose();coachTip();});
autoWV({});
loadOverrides().then(map=>{applyOverrides(map);autoWV(map);sections.forEach(s=>{if(s.__clamp)s.__clamp();});});
// Feedback -> direkt in Supabase speichern (kein Mailprogramm). Anonym oder mit Name/Verband/E-Mail.
(function(){
  const panel=document.querySelector('.fb-panel'); if(!panel)return;
  const send=panel.querySelector('.fb-send'), ta=panel.querySelector('.fb-text'),
        anon=panel.querySelector('.fb-anon-cb'), idbox=panel.querySelector('.fb-id'),
        nm=panel.querySelector('.fb-name'), vb=panel.querySelector('.fb-verband'),
        em=panel.querySelector('.fb-email'), msg=panel.querySelector('.fb-msg');
  function syncAnon(){idbox.classList.toggle('hide',anon.checked);}
  anon.addEventListener('change',syncAnon); syncAnon();
  function setMsg(t,cls){msg.hidden=!t;msg.className='fb-msg'+(cls?' '+cls:'');msg.textContent=t||'';}
  send.addEventListener('click',function(){
    const txt=(ta.value||'').trim();
    if(!txt){setMsg(panel.dataset.empty,'bad');ta.focus();return;}
    const anonymous=anon.checked;
    const row={message:txt,anonymous:anonymous,lang:(document.documentElement.lang||'de'),page:(location.pathname+location.hash).slice(0,300)};
    if(!anonymous){row.name=(nm.value||'').trim()||null;row.verband=(vb.value||'').trim()||null;row.email=(em.value||'').trim()||null;}
    if(!SUPA_URL||!SUPA_KEY){setMsg(panel.dataset.err,'bad');return;}
    send.disabled=true;setMsg(panel.dataset.sending,'');
    fetch(SUPA_URL+'/rest/v1/ftem_feedback',{method:'POST',
      headers:{apikey:SUPA_KEY,Authorization:'Bearer '+SUPA_KEY,'Content-Type':'application/json',Prefer:'return=minimal'},
      body:JSON.stringify([row])})
     .then(function(r){if(!r.ok)throw new Error('HTTP '+r.status);
       ta.value='';nm.value='';vb.value='';em.value='';
       setMsg(panel.dataset.ok,'ok');send.disabled=false;
       setTimeout(function(){panel.hidden=true;setMsg('',null);},1500);
     }).catch(function(){setMsg(panel.dataset.err,'bad');send.disabled=false;});
  });
})();
"""

ADMIN_TMPL = r'''<!DOCTYPE html><html lang="de"><head><meta charset="utf-8">
<meta name="viewport" content="width=device-width,initial-scale=1"><title>FTEM Admin</title>
<link rel="preconnect" href="https://fonts.googleapis.com">
<link rel="preconnect" href="https://fonts.gstatic.com" crossorigin>
<link rel="stylesheet" href="https://fonts.googleapis.com/css2?family=Inter:wght@400;500;600;700;800&display=swap">
<script>try{document.documentElement.setAttribute("data-theme",localStorage.getItem("ftem-theme")||(matchMedia("(prefers-color-scheme:dark)").matches?"dark":"light"))}catch(e){}</script>
<style>
__MAINCSS__
/* ---- Admin-Zusatz ---- */
#gate{position:fixed;inset:0;z-index:200;display:flex;align-items:center;justify-content:center;padding:20px;overflow:hidden;background:radial-gradient(1200px 720px at 50% -12%,#17263f,#0f1622 58%,#090d17)}
#gate::before,#gate::after{content:"";position:absolute;border-radius:50%;filter:blur(72px);opacity:.55;pointer-events:none;mix-blend-mode:screen}
#gate::before{width:520px;height:520px;left:-130px;top:-130px;background:radial-gradient(circle,#1f8fa6,transparent 70%);animation:gfloat1 16s ease-in-out infinite}
#gate::after{width:560px;height:560px;right:-150px;bottom:-170px;background:radial-gradient(circle,#e8772e,transparent 70%);animation:gfloat2 20s ease-in-out infinite}
@keyframes gfloat1{0%,100%{transform:translate(0,0)}50%{transform:translate(70px,46px)}}
@keyframes gfloat2{0%,100%{transform:translate(0,0)}50%{transform:translate(-56px,-44px)}}
.gmount{position:absolute;left:0;right:0;bottom:0;width:100%;height:230px;pointer-events:none;z-index:1}
.gatebox{position:relative;z-index:2;background:rgba(255,255,255,.06);backdrop-filter:blur(17px);-webkit-backdrop-filter:blur(17px);border:1px solid rgba(255,255,255,.14);border-radius:20px;padding:32px 30px 26px;width:374px;max-width:100%;text-align:center;color:#fff;box-shadow:0 26px 64px rgba(0,0,0,.5);animation:gIn .7s cubic-bezier(.2,.8,.2,1) both}
@keyframes gIn{from{opacity:0;transform:translateY(20px) scale(.97)}to{opacity:1;transform:none}}
.glock{width:62px;height:62px;margin:0 auto 15px;display:flex;align-items:center;justify-content:center;border-radius:17px;background:linear-gradient(150deg,rgba(255,255,255,.14),rgba(255,255,255,.03));border:1px solid rgba(255,255,255,.16);box-shadow:0 8px 22px rgba(0,0,0,.4)}
.glock svg{width:31px;height:31px}
.gtitle{font-size:27px;font-weight:800;letter-spacing:3px;margin:0;line-height:1}
.gtitle span{display:inline-block;text-shadow:0 0 20px currentColor;animation:gGlow 3.4s ease-in-out infinite}
.gtitle .fF{color:#38b6cf}.gtitle .fT{color:#f2bd1a;animation-delay:.3s}.gtitle .fE{color:#f0873d;animation-delay:.6s}.gtitle .fM{color:#e5382b;animation-delay:.9s}
@keyframes gGlow{0%,100%{filter:brightness(1)}50%{filter:brightness(1.4)}}
.gsub{color:rgba(255,255,255,.6);font-size:11.5px;font-weight:700;letter-spacing:.16em;text-transform:uppercase;margin:7px 0 18px}
.gquote{margin:0 0 20px;padding:12px 15px;border-radius:12px;background:rgba(255,255,255,.05);border-left:3px solid #e2a900;text-align:left}
.gquote .gqlabel{font-size:9px;font-weight:800;letter-spacing:.13em;text-transform:uppercase;color:#f2bd1a;margin:0 0 5px}
.gquote .gqtext{font-size:13px;line-height:1.5;color:rgba(255,255,255,.92);font-style:italic}
.gquote .gqby{display:block;font-style:normal;margin-top:5px;font-size:11px;color:rgba(255,255,255,.5)}
.gatebox input{width:100%;padding:12px 14px;border:1px solid rgba(255,255,255,.18);border-radius:11px;font-size:14px;background:rgba(255,255,255,.08);color:#fff;box-sizing:border-box;transition:border-color .15s,box-shadow .15s,background .15s}
.gatebox input::placeholder{color:rgba(255,255,255,.45)}
.gatebox input:focus{outline:none;border-color:#e2a900;box-shadow:0 0 0 3px rgba(226,169,0,.25);background:rgba(255,255,255,.13)}
.gatebox button{margin-top:14px;width:100%;background:linear-gradient(135deg,#e5382b,#c8241a);color:#fff;border:none;border-radius:11px;padding:13px;font-weight:800;font-size:14.5px;letter-spacing:.4px;cursor:pointer;transition:transform .08s,box-shadow .2s,filter .15s;box-shadow:0 8px 22px rgba(213,43,30,.4)}
.gatebox button:hover{box-shadow:0 12px 28px rgba(213,43,30,.55);filter:brightness(1.05)}
.gatebox button:active{transform:translateY(1px)}
.gateerr{color:#ff9c91;font-size:12.5px;margin-top:11px;min-height:16px;font-weight:700}
@media(prefers-reduced-motion:reduce){#gate::before,#gate::after,.gatebox,.gtitle span{animation:none!important}}
.abar{position:sticky;top:0;z-index:90;background:rgba(255,255,255,.97);backdrop-filter:blur(8px);border-bottom:1px solid #e4e8ec;padding:9px 16px;display:flex;flex-wrap:wrap;gap:10px;align-items:center}
.abar h1{font-size:15px;margin:0;font-weight:800}
.abar label{font-size:12.5px;font-weight:700;display:flex;align-items:center;gap:6px}
.abar select{padding:6px 32px 6px 10px;border:1px solid #cfd6dd;border-radius:8px;font-size:13px;font-weight:700}
.abar .sp{flex:1}
.astatus{font-size:12.5px;color:#697080}
.asave{background:#d52b1e;color:#fff;border:none;border-radius:8px;padding:8px 16px;font-weight:800;font-size:13px;cursor:pointer}
.asave:disabled{opacity:.5;cursor:default}
.agloss{background:#5a6b8f;color:#fff;border:none;border-radius:8px;padding:8px 14px;font-weight:800;font-size:13px;cursor:pointer}
.agloss:hover{filter:brightness(1.08)}
.asite{text-decoration:none;font-size:13px;font-weight:700;color:#d52b1e}
#glosspanel{max-width:900px;margin:0 auto;padding:8px 18px 60px}
#pendpanel{max-width:900px;margin:0 auto;padding:8px 18px 60px}
#statspanel{max-width:980px;margin:0 auto;padding:8px 18px 60px}
/* Fragen & Antworten des FTEM-Coach in der Statistik */
.stat-qa{margin-top:6px;border:1px solid #e3e7ec;border-radius:10px;overflow:hidden}
.stat-qa details+details{border-top:1px solid #eef0f3}
.stat-qa summary{display:flex;gap:9px;align-items:baseline;padding:8px 12px;cursor:pointer;font-size:12px;list-style:none}
.stat-qa summary::-webkit-details-marker{display:none}
.stat-qa summary:hover{background:#f7f8fa}
.stat-qa .qa-t{flex:none;color:#8a93a0;font-size:10.5px}
.stat-qa .qa-l{flex:none;font-size:9.5px;font-weight:800;color:#1f8fa6;border:1px solid rgba(31,143,166,.4);border-radius:5px;padding:0 5px}
.stat-qa .qa-s{flex:none;font-size:10px;font-weight:700;color:#8a93a0}
.stat-qa .qa-q{font-weight:700;color:#1d2630;min-width:0;overflow:hidden;text-overflow:ellipsis;white-space:nowrap}
.stat-qa details[open] .qa-q{white-space:normal}
.stat-qa .qa-a{padding:2px 12px 11px 12px;font-size:12px;line-height:1.55;color:#39424e;background:#fafbfc}
.stat-card{background:#fff;border:1px solid #e3e7ec;border-radius:14px;padding:16px 18px;margin:14px 0}
.stat-h{display:flex;align-items:center;gap:10px;flex-wrap:wrap}
.stat-h b{font-size:15px}
.stat-pill{font-size:11px;font-weight:800;color:#fff;background:#d52b1e;border-radius:999px;padding:3px 10px}
.stat-lsel{margin-left:auto;font:inherit;font-size:12px;padding:4px 8px;border:1px solid #d9dee4;border-radius:8px;background:#fff;color:#2c3440;max-width:100%}
.stat-lu{font-size:10.5px;color:#98a1ad;word-break:break-all}
.stat-ltab td{vertical-align:top}
.stat-ltab td:first-child{max-width:320px}
.stat-ltab a{color:inherit;font-weight:700;text-decoration:none}
.stat-ltab a:hover{text-decoration:underline}
.stat-more{margin-top:6px}
.stat-more summary{cursor:pointer;font-size:12px;font-weight:700;color:#d52b1e}
[data-theme="dark"] .stat-lsel{background:transparent;border-color:rgba(255,255,255,.2);color:#e6ebf1}
.geo-map{display:block;width:100%;height:auto;margin:4px 0 2px}
.geo-map path{stroke:#fff;stroke-width:.6;stroke-linejoin:round}
.geo-map path:hover{stroke:#2c3440;stroke-width:1.2}
.geo-map .geo-lake{fill:#cfe3f1;stroke:none;pointer-events:none}
.geo-map .geo-dot{fill:#1f3a5f;fill-opacity:.7;stroke:#fff;stroke-width:1.2}
.geo-map .geo-dot:hover{fill-opacity:.95}
.geo-leg{display:flex;align-items:center;gap:4px;font-size:10.5px;color:#98a1ad;margin-bottom:6px}
.geo-leg i{display:inline-block;width:22px;height:9px;border-radius:2px}
.geo-cols{display:grid;grid-template-columns:repeat(auto-fit,minmax(260px,1fr));gap:0 20px}
[data-theme="dark"] .geo-map{--geo0:#2a3448}
[data-theme="dark"] .geo-map path{stroke:#1c2740}
[data-theme="dark"] .geo-map .geo-lake{fill:#24405a}
.stat-botbar{margin:10px 0 14px;padding:10px 12px;border:1px solid #e3e7ec;border-radius:10px;background:#f7f9fb;font-size:12.5px;display:flex;flex-wrap:wrap;gap:6px 14px;align-items:center}
.stat-botbar label{font-weight:700;display:flex;gap:6px;align-items:center;cursor:pointer}
.stat-botbar details{flex-basis:100%;font-size:12px}
.stat-botbar summary{cursor:pointer;color:#d52b1e;font-weight:700}
.stat-botbar details div{margin-top:4px;color:#4a5563;line-height:1.5}
.stat-botnote{flex-basis:100%;font-size:11px;color:#98a1ad}
[data-theme="dark"] .stat-botbar{background:transparent;border-color:rgba(255,255,255,.14)}
.stat-range{display:flex;flex-wrap:wrap;align-items:center;gap:6px;margin:10px 0 4px}
.stat-range span{font-size:12px;font-weight:700;color:#4a5563;margin-right:2px}
.stat-range button{font:inherit;font-size:12px;font-weight:700;border:1px solid #d9dee4;background:#fff;color:#2c3440;border-radius:999px;padding:5px 12px;cursor:pointer}
.stat-range button:hover{border-color:#d52b1e}
.stat-range button.on{background:#d52b1e;border-color:#d52b1e;color:#fff}
[data-theme="dark"] .stat-range span{color:#aeb8c6}
[data-theme="dark"] .stat-range button{background:transparent;border-color:rgba(255,255,255,.2);color:#e6ebf1}
[data-theme="dark"] .stat-range button.on{background:#d52b1e;border-color:#d52b1e;color:#fff}
.stat-sub{font-size:11.5px;color:#697080;margin:4px 0 12px}
.stat-kpis{display:flex;gap:10px;flex-wrap:wrap;margin-bottom:14px}
.stat-kpi{flex:1 1 118px;min-width:118px;background:#f7f8fa;border:1px solid #e9edf1;border-radius:10px;padding:10px 12px}
.stat-kpi b{display:block;font-size:22px;font-variant-numeric:tabular-nums;line-height:1.15}
.stat-kpi span{font-size:10.5px;color:#697080;font-weight:700}
.stat-cht-t{font-size:11px;font-weight:800;color:#4a5563;margin:12px 0 4px;letter-spacing:.02em;text-transform:uppercase}
.stat-cht{position:relative;display:flex;align-items:flex-end;gap:2px;height:120px;padding-top:14px;padding-right:4px;border-bottom:1px solid #e9edf1}
.stat-col{flex:1 1 0;display:flex;flex-direction:column-reverse;min-width:3px;height:100%;overflow:visible}
.stat-col .stat-seg:last-of-type{border-radius:2px 2px 0 0}
.stat-n{display:block;flex:none;font-style:normal;font-weight:700;font-size:9px;line-height:12px;color:#697080;text-align:center;white-space:nowrap;font-variant-numeric:tabular-nums;margin:0 -6px}
@media (max-width:700px){.stat-cht.viele .stat-n{display:none}}
.stat-seg{width:100%;flex:none}
.stat-max{position:absolute;right:0;top:0;font-size:10px;color:#98a1ad;font-variant-numeric:tabular-nums}
.stat-x{display:flex;gap:2px;padding-right:4px;margin-top:3px}
.stat-x i{flex:1 1 0;font-style:normal;font-size:9px;color:#98a1ad;text-align:center;min-width:3px;overflow:visible;white-space:nowrap}
.stat-leg{display:flex;gap:14px;font-size:11px;color:#4a5563;margin-top:9px;flex-wrap:wrap;font-weight:600}
.stat-leg i{font-style:normal;display:inline-flex;align-items:center;gap:5px}
.stat-leg .dot{width:9px;height:9px;border-radius:3px;display:inline-block}
.stat-foot{font-size:10.5px;color:#8a93a0;margin-top:10px;line-height:1.5}
.stat-err{background:#fdf2f1;border:1px solid rgba(213,43,30,.35);color:#a2231a;border-radius:10px;padding:12px 14px;font-size:12.5px;line-height:1.6;margin-top:14px}
.stat-err code{background:#fff;border-radius:5px;padding:2px 6px;font-size:10.5px;display:inline-block;margin-top:3px;color:#1d2630}
table.stat-top{width:100%;border-collapse:collapse;margin-top:6px}
.stat-top th{font-size:10px;text-transform:uppercase;letter-spacing:.05em;color:#8a93a0;text-align:left;padding:5px 8px;border-bottom:1px solid #e9edf1}
.stat-top td{font-size:12.5px;padding:7px 8px;border-bottom:1px solid #f0f2f5;font-variant-numeric:tabular-nums}
.pend-l{font-size:13.5px;margin:22px 0 8px;color:#1d2630}
.pend-it{background:#fff;border:1px solid #e3e7ec;border-radius:10px;padding:10px 12px;margin-bottom:8px;display:grid;grid-template-columns:1fr auto;gap:3px 14px;align-items:center}
.pend-meta{font-size:11px;font-weight:800;color:#1f8fa6;grid-column:1;letter-spacing:.01em}
.pend-tx{font-size:12px;color:#39424e;grid-column:1;line-height:1.45}
.pend-go{grid-column:2;grid-row:1/3;font:inherit;font-size:12px;font-weight:700;border:1px solid rgba(213,43,30,.4);color:#d52b1e;background:#fff;border-radius:8px;padding:7px 12px;cursor:pointer;white-space:nowrap}
/* Dunkelmodus fuer Statistik & Pendenzen (Feedback Bjoern: Karten blieben weiss,
   Schrift dadurch fast unlesbar hell) */
[data-theme="dark"] .stat-card{background:#172231;border-color:rgba(255,255,255,.10)}
[data-theme="dark"] .stat-kpi{background:#1c2740;border-color:rgba(255,255,255,.10)}
[data-theme="dark"] .stat-kpi span,[data-theme="dark"] .stat-sub{color:#98a4b3}
[data-theme="dark"] .stat-cht{border-bottom-color:rgba(255,255,255,.12)}
[data-theme="dark"] .stat-cht-t,[data-theme="dark"] .stat-leg{color:#aeb8c6}
[data-theme="dark"] .stat-n{color:#aeb8c6}
[data-theme="dark"] .stat-top th{border-bottom-color:rgba(255,255,255,.14)}
[data-theme="dark"] .stat-top td{border-bottom-color:rgba(255,255,255,.07)}
[data-theme="dark"] .stat-err{background:rgba(213,43,30,.14);color:#f29d94;border-color:rgba(240,126,114,.4)}
[data-theme="dark"] .stat-err code{background:#141d2c;color:#e7edf4}
[data-theme="dark"] .stat-qa{border-color:rgba(255,255,255,.12)}
[data-theme="dark"] .stat-qa details+details{border-top-color:rgba(255,255,255,.08)}
[data-theme="dark"] .stat-qa summary:hover{background:#1c2740}
[data-theme="dark"] .stat-qa .qa-q{color:#e7edf4}
[data-theme="dark"] .stat-qa .qa-a{background:#141d2c;color:#c2ccd8}
[data-theme="dark"] .pend-l{color:#e7edf4}
[data-theme="dark"] .pend-it{background:#172231;border-color:rgba(255,255,255,.10)}
[data-theme="dark"] .pend-tx{color:#c2ccd8}
[data-theme="dark"] .pend-go{background:#1c2740}
.pend-go:hover{background:#fdf5f4}
#fbpanel{max-width:900px;margin:0 auto;padding:8px 18px 60px}
.fbbadge{display:inline-flex;align-items:center;justify-content:center;min-width:17px;height:17px;padding:0 4px;margin-left:6px;border-radius:9px;background:#d52b1e;color:#fff;font-size:10.5px;font-weight:800;vertical-align:1px}
.fbfilter{display:flex;align-items:center;gap:5px;font-size:12.5px;font-weight:700;color:#546a8c;cursor:pointer}
.fbfilter input{width:15px;height:15px;accent-color:#d52b1e}
.fbcard{border:1px solid #e4e8ec;border-left:4px solid #d52b1e;border-radius:10px;background:#fff;padding:11px 13px;margin:9px 0;display:flex;gap:12px;align-items:flex-start}
.fbcard.done{border-left-color:#9fb0a5;opacity:.62}
.fbcard .fbc-main{flex:1;min-width:0}
.fbcard .fbc-msg{font-size:13.5px;line-height:1.5;color:#1d2630;white-space:pre-wrap;overflow-wrap:anywhere}
.fbcard .fbc-meta{margin-top:6px;font-size:11.5px;color:#7a8698;display:flex;flex-wrap:wrap;gap:4px 12px}
.fbcard .fbc-meta b{color:#546a8c;font-weight:700}
.fbcard .fbc-meta a{color:#d52b1e;text-decoration:none}
.fbcard .fbc-act{display:flex;flex-direction:column;gap:6px;flex:none}
.fbcard .fbc-act button{font:inherit;font-size:11.5px;font-weight:700;border:1px solid #d4dae1;border-radius:7px;background:#fff;padding:5px 9px;cursor:pointer;white-space:nowrap}
.fbcard .fbc-act button:hover{background:#f2f4f6}
.fbtag{display:inline-block;font-size:10px;font-weight:800;letter-spacing:.04em;text-transform:uppercase;padding:1px 7px;border-radius:20px;background:#eef2f6;color:#546a8c}
.fbtag.anon{background:#f0ece2;color:#8a6d2f}
.fbtoast{position:fixed;right:18px;bottom:18px;z-index:2000;display:flex;align-items:center;gap:12px;max-width:370px;background:#1d2630;color:#fff;padding:13px 14px;border-radius:12px;box-shadow:0 16px 44px rgba(0,0,0,.42);transform:translateY(14px);opacity:0;transition:transform .25s,opacity .25s}
.fbtoast.show{transform:none;opacity:1}
.fbtoast-ic{flex:none;display:flex}
.fbtoast-tx{flex:1;min-width:0}
.fbtoast-tx b{font-size:13.5px}
.fbtoast-sub{font-size:11.5px;color:#aab4c2;margin-top:1px}
.fbtoast-go{flex:none;font:inherit;font-size:12px;font-weight:800;background:#d52b1e;color:#fff;border:0;border-radius:8px;padding:7px 12px;cursor:pointer}
.fbtoast-go:hover{filter:brightness(1.1)}
.fbtoast-x{flex:none;background:none;border:0;color:#aab4c2;font-size:19px;line-height:1;cursor:pointer;padding:0 2px}
.glosbar{display:flex;align-items:center;gap:12px;margin:10px 0 6px}
.glosbar input{flex:1;padding:9px 12px;border:1px solid #cfd6dd;border-radius:9px;font-size:14px}
.glosnote{font-size:12.5px;color:#697080;margin:0 0 10px}
.glosadd{display:flex;flex-wrap:wrap;gap:8px;align-items:center;margin:0 0 12px;background:#fff;border:1px solid #e4e8ec;border-radius:10px;padding:10px 12px}
.glosadd input{padding:8px 10px;border:1px solid #cfd6dd;border-radius:8px;font-size:13px;min-width:150px}
.glosadd button{background:#5a6b8f;color:#fff;border:none;border-radius:8px;padding:8px 14px;font-weight:800;font-size:13px;cursor:pointer}
.glosadd button:hover{filter:brightness(1.08)}
.glostab{width:100%;border-collapse:collapse;font-size:13px;background:#fff;border:1px solid #e4e8ec;border-radius:12px;overflow:hidden}
.glostab th{text-align:left;background:#f2f4f7;color:#546a8c;font-weight:800;font-size:11.5px;letter-spacing:.04em;padding:9px 12px;position:sticky;top:0}
.glostab td{padding:8px 12px;border-top:1px solid #eef1f4;vertical-align:top}
.glostab tr:hover td{background:#fafbfc}
.note{max-width:1100px;margin:12px auto 0;padding:0 18px;color:#8a6a00;font-size:12.5px}
#app .wrap{padding-bottom:70px}
#app .cell .cwrap{max-height:none!important;overflow:visible!important;display:block!important;-webkit-line-clamp:unset!important}
#app .cell{height:auto}
.cedit{width:100%;min-height:42px;border:1px solid #d4dae1;border-radius:6px;background:#fff;padding:6px 7px;font:inherit;font-size:11.5px;line-height:1.42;color:#1d2630;resize:vertical;overflow:hidden}
.cedit:focus{outline:none;border-color:#d52b1e;box-shadow:0 0 0 2px rgba(213,43,30,.14)}
.cedit.changed{border-color:#d52b1e;background:#fff8f7}
.cedit.curchg{box-shadow:0 0 0 3px rgba(213,43,30,.35);border-color:#d52b1e}
/* Uebersetzung-pruefen-Markierung: Deutsch wurde geaendert */
.cedit-wrap{position:relative}
/* Live-Vorschau der fokussierten Zelle - bewusst klar vom (weissen) Eingabefeld
   abgehoben (blaeulich getoent, gestrichelt): Admins tippten versehentlich in die
   Vorschau statt ins Feld (Feedback Matheo 10/2026). Klick auf die Vorschau
   springt ins zugehoerige Eingabefeld. */
.cprev{margin-top:6px;border:1.5px dashed #8fb3d4;border-radius:8px;background:#edf4fb;padding:8px 10px 9px;cursor:pointer}
.cprev:hover{border-color:#5f93c4}
.cprev-h{font-size:9.5px;font-weight:800;letter-spacing:.08em;text-transform:uppercase;color:#4a7194;margin-bottom:5px;display:flex;align-items:center;gap:6px}
.cprev-h::before{content:"";width:12px;height:12px;flex:none;background:currentColor;
  -webkit-mask:url('data:image/svg+xml,<svg xmlns="http://www.w3.org/2000/svg" viewBox="0 0 24 24" fill="none" stroke="black" stroke-width="2.4"><path d="M2 12s3.5-6.5 10-6.5S22 12 22 12s-3.5 6.5-10 6.5S2 12 2 12z"/><circle cx="12" cy="12" r="2.6"/></svg>') center/contain no-repeat;
  mask:url('data:image/svg+xml,<svg xmlns="http://www.w3.org/2000/svg" viewBox="0 0 24 24" fill="none" stroke="black" stroke-width="2.4"><path d="M2 12s3.5-6.5 10-6.5S22 12 22 12s-3.5 6.5-10 6.5S2 12 2 12z"/><circle cx="12" cy="12" r="2.6"/></svg>') center/contain no-repeat}
.cprev-h small{font-weight:600;letter-spacing:.02em;text-transform:none;color:#7d99b3;margin-left:auto}
.cprev-cell{font-size:11.5px;line-height:1.45}
.cprev-cell .lks{margin-top:8px}
[data-theme="dark"] .cprev{background:#152233;border-color:#3b5a7a}
[data-theme="dark"] .cprev:hover{border-color:#5f93c4}
[data-theme="dark"] .cprev-h{color:#8fb3d4}
[data-theme="dark"] .cprev-h small{color:#6d88a3}
/* Formatierungshilfe: ausklappbarer Spickzettel direkt neben der Zelle */
.cfmt{margin-top:6px;border:1px solid var(--line);border-radius:8px;background:var(--card);font-size:11px}
.cfmt summary{cursor:pointer;padding:5px 10px;font-weight:800;font-size:10px;letter-spacing:.06em;text-transform:uppercase;color:#98a1ad;list-style:none;display:flex;align-items:center;gap:6px}
.cfmt summary::before{content:"▸";font-size:9px;transition:transform .15s}
.cfmt[open] summary::before{transform:rotate(90deg)}
.cfmt summary::-webkit-details-marker{display:none}
.cfmt summary:hover{color:var(--ink)}
/* Aufgeklappt schwebt der Spickzettel NEBEN der Zelle (fixe Position via JS),
   damit er in schmalen Zellen nicht eingequetscht wird. */
.cfmt-t{position:fixed;z-index:410;width:340px;max-width:calc(100vw - 16px);max-height:72vh;overflow:auto;box-sizing:border-box;
  display:none;grid-template-columns:minmax(0,128px) minmax(0,1fr);gap:5px 12px;align-items:baseline;
  background:var(--bg);border:1px solid var(--line);border-radius:10px;padding:11px 13px;
  box-shadow:0 14px 40px rgba(0,0,0,.28);font-size:11px}
.cfmt-t.on{display:grid}
.cfmt-t .k{font-family:ui-monospace,Consolas,monospace;font-size:10.5px;background:rgba(127,140,160,.12);border-radius:4px;padding:1px 6px;white-space:pre-wrap;overflow-wrap:anywhere}
[data-theme="dark"] .cfmt-t .k{background:rgba(255,255,255,.10)}
.cedit.needs-review{border-color:#e0932c;background:#fffaf1}
.revflag{position:absolute;top:5px;right:5px;z-index:5;border:0;background:none;padding:0;margin:0;cursor:help;font:inherit;line-height:0}
.revflag.aisugg{right:28px;cursor:pointer}
.revdot.ai{background:#1f8fa6;font-size:11px}
.revflag.aisugg:hover .revdot{background:#16768a}
.revflag.aisugg[disabled]{opacity:.6;cursor:wait}
.revdot{display:flex;align-items:center;justify-content:center;width:18px;height:18px;border-radius:50%;background:#e0932c;color:#fff;font-size:12px;font-weight:800;line-height:1;box-shadow:0 1px 4px rgba(0,0,0,.25)}
.revflag:hover .revdot,.revflag:focus-visible .revdot{background:#c67c18}
.revtip{position:fixed;z-index:9999;display:none;width:290px;max-width:calc(100vw - 20px);background:#1d2630;color:#eef1f5;font-size:11.5px;font-weight:500;line-height:1.45;padding:11px 12px;border-radius:9px;box-shadow:0 12px 32px rgba(0,0,0,.36);text-align:left;white-space:normal;pointer-events:none}
.revtip b{display:block;color:#f4c983;font-weight:800;margin-bottom:7px;line-height:1.3}
.rt-sec{margin-top:7px}
.rt-lb{display:block;font-size:9.5px;font-weight:800;letter-spacing:.07em;text-transform:uppercase;color:#8b97a6;margin-bottom:2px}
.rt-tx{background:rgba(255,255,255,.06);border-radius:6px;padding:5px 7px;max-height:150px;overflow:auto}
.rt-tx.rt-old{opacity:.85}
.rt-tx ins{background:rgba(90,190,120,.32);color:#c7f2d4;text-decoration:none;border-radius:2px}
.rt-tx.rt-old del{background:rgba(216,72,58,.34);color:#f7c6bf;text-decoration:line-through;border-radius:2px}
.rt-tx del{display:none}
.rt-old ins{display:none}
.rt-hint{margin-top:8px;font-size:10px;color:#9aa5b3;font-style:italic}
[data-theme="dark"] .cedit.needs-review{background:#2c2413;border-color:#e0932c}
.chgnav{display:inline-flex;align-items:center;gap:5px}
.chgnav button{font:inherit;font-size:12px;font-weight:700;border:1px solid #d4dae1;border-radius:7px;background:#fff;padding:4px 9px;cursor:pointer}
.chgnav button:hover{background:#f2f4f6}
.chgnav #chgpos{font-size:12px;font-weight:800;color:#d52b1e;min-width:44px;text-align:center}
.chgnav #chgundo{color:#d52b1e;border-color:rgba(213,43,30,.4)}
/* Startseiten-Inhalte im Admin (Landingpage-Texte) */
.adm-home{padding:12px 14px 16px;display:flex;flex-direction:column;gap:12px}
.adm-field label{display:block;font-size:10.5px;font-weight:800;color:#546a8c;letter-spacing:.06em;text-transform:uppercase;margin:0 0 4px}
.adm-field label .adm-hint{display:block;font-style:normal;text-transform:none;letter-spacing:0;font-weight:600;color:#98a1ad;font-size:10.5px;margin-top:1px}
.adm-field .cedit{font-size:12.5px}
.adm-cbar{display:flex;gap:4px;justify-content:flex-end;flex-wrap:wrap;padding:5px 6px 0;opacity:.5;transition:opacity .15s}
.cell:hover>.adm-cbar,.cell:focus-within>.adm-cbar{opacity:1}
.adm-cb{font:inherit;font-size:10.5px;line-height:1;padding:3px 8px;border:1px solid #d4dae1;border-radius:999px;background:#fff;color:#4a5866;cursor:pointer;white-space:nowrap}
.adm-cb:hover{border-color:#d52b1e;color:#d52b1e}
.adm-cmenu{position:fixed;z-index:200;background:#fff;border:1px solid #d4dae1;border-radius:9px;box-shadow:0 10px 28px rgba(0,0,0,.16);padding:6px;display:flex;flex-direction:column;gap:4px;min-width:170px}
.adm-cmh{font-size:11px;color:#6b7785;padding:2px 4px 3px}
.adm-cmo,.adm-cmx{font:inherit;font-size:12px;text-align:left;padding:6px 9px;border:1px solid #e3e7ec;border-radius:6px;background:#f7f8fa;color:#1d2630;cursor:pointer}
.adm-cmo span{color:#d52b1e;font-weight:700;padding:0 4px}
.adm-cmo:hover{border-color:#d52b1e;background:#fff8f7}
.adm-cmx{background:none;border-color:transparent;color:#6b7785;text-align:center}
[data-theme="dark"] .adm-cb{background:#141d2c;color:#c9d3df;border-color:rgba(255,255,255,.16)}
[data-theme="dark"] .adm-cmenu{background:#1b2536;border-color:rgba(255,255,255,.16)}
[data-theme="dark"] .adm-cmo{background:#141d2c;color:#e7edf4;border-color:rgba(255,255,255,.12)}
.adm-sec{border:1px solid #e4e8ec;border-radius:10px;padding:10px 12px;display:flex;flex-direction:column;gap:10px;background:#fafbfc}
.adm-sect{font-size:12.5px;font-weight:800;color:#1d2630}
.adm-tag{font-size:10.5px;font-weight:700;color:#697080;background:#eef1f4;border-radius:20px;padding:2px 9px;margin-left:8px;letter-spacing:.02em;vertical-align:2px}
.adm-shnote{margin:0;font-size:12.5px;color:#697080;line-height:1.5}
/* Verweis-Karten (zentral gepflegte Themen) in der Sport-Ansicht: halbtransparent */
details.theme.shref{opacity:.55}
details.theme.shref:hover,details.theme.shref[open]{opacity:1}
.adm-shwho{font-size:12px;font-weight:600;color:#1f8fa6;background:rgba(31,143,166,.08);border:1px solid rgba(31,143,166,.25);border-radius:9px;padding:7px 11px;line-height:1.45}
.adm-shtag{color:#1f8fa6;background:rgba(31,143,166,.12);white-space:normal;line-height:1.6;text-transform:none;letter-spacing:0}
.adm-shsep{display:flex;align-items:center;gap:10px;margin:22px 2px 4px;color:#8a94a1;font-size:10.5px;font-weight:800;letter-spacing:.09em;text-transform:uppercase}
.adm-shsep:after{content:"";flex:1;height:1px;background:rgba(90,100,114,.22)}
.adm-shsep:first-of-type{margin-top:8px}
.adm-note{margin:0;font-size:12px;color:#8a6a00;background:#fdf7e4;border:1px solid #f0e2ad;border-radius:8px;padding:7px 10px}
</style></head>
<body>
<div id="gate">
  <svg class="gmount" viewBox="0 0 1440 230" preserveAspectRatio="none" aria-hidden="true">
    <polygon points="0,230 250,74 520,230" fill="#1f8fa6" opacity=".16"/>
    <polygon points="290,230 620,28 950,230" fill="#e2a900" opacity=".17"/>
    <polygon points="700,230 1000,92 1300,230" fill="#e8772e" opacity=".16"/>
    <polygon points="1040,230 1330,52 1440,188 1440,230" fill="#d52b1e" opacity=".16"/>
  </svg>
  <form id="gateform" class="gatebox">
    <div class="glock">
      <svg viewBox="0 0 24 24" fill="none" stroke="url(#ftemlock)" stroke-width="1.8" stroke-linecap="round" stroke-linejoin="round" aria-hidden="true">
        <defs><linearGradient id="ftemlock" x1="0" y1="0" x2="1" y2="1">
          <stop offset="0" stop-color="#38b6cf"/><stop offset=".38" stop-color="#f2bd1a"/><stop offset=".7" stop-color="#f0873d"/><stop offset="1" stop-color="#e5382b"/></linearGradient></defs>
        <rect x="4.6" y="10.4" width="14.8" height="10.2" rx="2.4"/>
        <path d="M8 10.4V7.4a4 4 0 0 1 8 0v3"/>
        <circle cx="12" cy="15" r="1.55" fill="url(#ftemlock)" stroke="none"/>
      </svg>
    </div>
    <div class="gtitle"><span class="fF">F</span><span class="fT">T</span><span class="fE">E</span><span class="fM">M</span></div>
    <div class="gsub">Admin &middot; Inhalte bearbeiten</div>
    <div class="gquote"><div class="gqlabel">Spruch des Tages</div><div class="gqtext" id="gqtext"></div></div>
    <input id="gatepw" type="password" placeholder="Passwort" autocomplete="current-password">
    <button type="submit">Anmelden</button>
    <div id="gateerr" class="gateerr"></div>
  </form>
</div>
<div id="app" hidden>
  <header class="abar">
    <h1><svg viewBox="0 0 24 24" width="15" height="15" fill="none" stroke="#d52b1e" stroke-width="1.9" stroke-linecap="round" stroke-linejoin="round" style="vertical-align:-2px;margin-right:5px" aria-hidden="true"><rect x="4.6" y="10.4" width="14.8" height="10.2" rx="2.4"/><path d="M8 10.4V7.4a4 4 0 0 1 8 0v3"/></svg>FTEM &ndash; Inhalte bearbeiten</h1>
    <label>Sportart: <select id="sportsel">__SPORT_OPTIONS__</select></label>
    <label>Sprache: <select id="langsel"><option value="de">Deutsch</option><option value="fr">Français</option><option value="it">Italiano</option><option value="en">English</option></select></label>
    <span class="sp"></span>
    <span id="astatus" class="astatus"></span>
    <span id="chgnav" class="chgnav" hidden>
      <button id="chgprev" type="button" title="Vorherige Änderung">&#9650;</button>
      <span id="chgpos"></span>
      <button id="chgnext" type="button" title="Nächste Änderung">&#9660;</button>
      <button id="chgundo" type="button" title="Diese Änderung rückgängig machen">&#8634; Rückgängig</button>
    </span>
    <button id="asave" class="asave" disabled>Speichern</button>
    <button id="glossbtn" class="agloss" type="button">Glossar</button>
    <button id="pendbtn" class="agloss" type="button">Pendenzen<span id="pendbadge" class="fbbadge" hidden>0</span></button>
    <button id="statbtn" class="agloss" type="button">Statistik</button>
    <button id="fbbtn" class="agloss" type="button">Feedback<span id="fbbadge" class="fbbadge" hidden>0</span></button>
    <button id="presbtn" class="agloss" type="button" title="Präsentationsmodus auf der Webseite starten" onclick="window.open('index.html?pres=1','_blank')">Präsentation</button>
    <a href="index.html" class="asite">&#8617; Zur Seite</a>
  </header>
  <div id="note" class="note"></div>
  <div id="fbpanel" hidden>
    <div class="glosbar"><b style="font-size:14px">Feedback-Eingänge</b><span id="fbcount" class="astatus"></span>
      <label class="fbfilter"><input id="fbopen" type="checkbox"> nur offene</label></div>
    <div id="fbtable"></div>
  </div>
  <div id="glosspanel" hidden>
    <div class="glosbar"><input id="glosq" type="search" placeholder="Begriff suchen (DE, FR, IT oder EN) …"><span id="gloscount" class="astatus"></span></div>
    <p class="glosnote">Feste Übersetzungen DE&nbsp;&rarr;&nbsp;FR/IT/EN. Diese Begriffe werden bei der Übersetzung der Inhalte einheitlich verwendet. Neue Begriffe: Deutsch plus mindestens eine Übersetzung angeben – fehlende Sprachen können später ergänzt werden.</p>
    <div class="glosadd">
      <input id="gde" type="text" placeholder="Deutsch">
      <input id="gfr" type="text" placeholder="Français">
      <input id="git" type="text" placeholder="Italiano">
      <input id="gen" type="text" placeholder="English">
      <button id="gaddbtn" type="button">Hinzufügen</button>
      <span id="gaddmsg" class="astatus"></span>
    </div>
    <div id="glostable"></div>
  </div>
  <div id="pendpanel" hidden>
    <div class="glosbar"><b style="font-size:14px">Pendenzen &ndash; Übersetzungen nachführen</b><span id="pendcount" class="astatus"></span></div>
    <p class="glosnote">Hier stehen alle Textfelder, deren <b>deutscher</b> Inhalt geändert wurde und deren Übersetzung noch nicht nachgeführt oder geprüft ist. Bis dahin zeigen die FR/IT/EN-Seiten dort den aktuellen deutschen Text (damit nie Veraltetes steht). «Öffnen» springt direkt zum Feld in der richtigen Sprache. Dort gibt es drei Wege: den blauen <b>«Ü»</b>-Knopf am Feld klicken (KI-Vorschlag mit Glossar – einsetzen, anpassen, speichern), die Übersetzung von Hand anpassen und speichern, oder mit Klick auf das orange «!» die bestehende ohne Änderung als geprüft markieren. Danach verschwindet die Pendenz.</p>
    <div id="pendtable"></div>
  </div>
  <div id="statspanel" hidden>
    <div class="glosbar"><b style="font-size:14px">Statistik &ndash; Nutzung der Webseite</b><span id="statinfo" class="astatus"></span></div>
    <div id="statrange" class="stat-range" role="group" aria-label="Zeitraum"><span>Zeitraum:</span><button type="button" data-d="7" onclick="setStatDays(7)">7 Tage</button><button type="button" data-d="30" onclick="setStatDays(30)">30 Tage</button><button type="button" data-d="90" onclick="setStatDays(90)">90 Tage</button><button type="button" data-d="365" onclick="setStatDays(365)">365 Tage</button><button type="button" data-d="3650" onclick="setStatDays(3650)">Seit Start</button></div>
    <div id="statsbody"></div>
  </div>
  <div id="editwrap">__ADMIN_SECTIONS__</div>
</div>
<script>
__RENDER_JS__
const ORIGS=__ADMIN_ORIG__, GLOSS=__GLOSSARY__, PW="__ADMIN_PW__", SUPA_URL="__SUPA_URL__", SUPA_KEY="__SUPA_KEY__";
// Schreibzugriffe laufen ueber die geschuetzte Netlify-Funktion save.js (Passwort-
// Pruefung + service-role-Schluessel auf dem Server). Der oeffentliche Schluessel
// wird nur noch zum LESEN verwendet.
function admWrite(rows,del){
  return fetch('/.netlify/functions/save',{method:'POST',headers:{'Content-Type':'application/json'},
    body:JSON.stringify({key:window.__admkey||'',rows:rows||[],del:del||[]})});
}
const ALANGS=['de','fr','it','en'], ALABEL={de:'DE',fr:'FR',it:'IT',en:'EN'};
let LNG='de';
const gate=document.getElementById('gate'),app=document.getElementById('app');
function gesc(s){return String(s).replace(/[&<>]/g,function(c){return {'&':'&amp;','<':'&lt;','>':'&gt;'}[c];});}
function renderGloss(q){
  q=(q||'').trim().toLowerCase();
  const rows=GLOSS.filter(function(g){
    if(!q)return true;
    return ['de','fr','it','en'].some(function(l){return (g[l]||'').toLowerCase().indexOf(q)>=0;});
  });
  document.getElementById('gloscount').textContent=rows.length+' Begriffe';
  let h='<table class="glostab"><thead><tr><th>Deutsch</th><th>Français</th><th>Italiano</th><th>English</th></tr></thead><tbody>';
  rows.forEach(function(g){h+='<tr><td>'+gesc(g.de)+'</td><td>'+gesc(g.fr)+'</td><td>'+gesc(g.it||'')+'</td><td>'+gesc(g.en||'')+'</td></tr>';});
  document.getElementById('glostable').innerHTML=h+'</tbody></table>';
}
const glosDe=new Set(GLOSS.map(function(g){return g.de;}));
// Neue Glossar-Begriffe liegen in der bestehenden ftem_overrides-Tabelle
// (cid = "gloss|Begriff", txt = JSON {fr,it,en}) - keine eigene Tabelle noetig.
function _glossMerge(de,fr,it,en){
  if(glosDe.has(de)){GLOSS.forEach(function(g){if(g.de===de){if(fr)g.fr=fr;if(it)g.it=it;if(en)g.en=en;}});}
  else{glosDe.add(de);GLOSS.unshift({de:de,fr:fr||'',it:it||'',en:en||''});}
}
// Alle Zeilen holen: Supabase liefert pro Abruf hoechstens 1000 Zeilen,
// darum seitenweise (Range) und stabil sortiert nachladen.
function ovAll(q){
  var out=[];
  function page(o){
    return fetch(SUPA_URL+'/rest/v1/ftem_overrides?select=cid,txt'+q+'&order=cid',
        {headers:{apikey:SUPA_KEY,Authorization:'Bearer '+SUPA_KEY,Range:o+'-'+(o+999)}})
      .then(function(r){if(!r.ok)throw 0;return r.json();})
      .then(function(rows){rows=rows||[];out=out.concat(rows);return rows.length<1000?out:page(o+1000);});
  }
  return page(0);
}
function loadGlossAdditions(){
  if(!SUPA_URL||!SUPA_KEY)return Promise.resolve();
  return ovAll('&cid=like.gloss%7C*').catch(function(){return [];})
    .then(function(rows){
      (rows||[]).forEach(function(x){
        var de=x.cid.slice(6),tr={};
        try{tr=JSON.parse(x.txt)||{};}catch(e){}
        _glossMerge(de,tr.fr||'',tr.it||'',tr.en||'');
      });
    }).catch(function(){});
}
function addGloss(){
  const de=document.getElementById('gde').value.trim(), fr=document.getElementById('gfr').value.trim(),
        it=document.getElementById('git').value.trim(), en=document.getElementById('gen').value.trim();
  const msg=document.getElementById('gaddmsg');
  if(!de||!(fr||it||en)){msg.textContent='Bitte Deutsch plus mindestens eine Übersetzung ausfüllen.';return;}
  if(!SUPA_URL||!SUPA_KEY){msg.textContent='Cloud-Speicher nicht eingerichtet – Begriff kann nicht gespeichert werden.';return;}
  msg.textContent='Speichere …';
  // bestehende Uebersetzungen des Begriffs nicht verlieren (Felder ergaenzen sich)
  var old=null;GLOSS.forEach(function(g){if(g.de===de)old=g;});
  const tr={fr:fr||(old&&old.fr)||'',it:it||(old&&old.it)||'',en:en||(old&&old.en)||''};
  admWrite([{cid:'gloss|'+de,txt:JSON.stringify(tr)}])
   .then(function(r){
     if(!r.ok)throw new Error('HTTP '+r.status);
     _glossMerge(de,tr.fr,tr.it,tr.en);
     ['gde','gfr','git','gen'].forEach(function(i){document.getElementById(i).value='';});
     msg.textContent='✓ hinzugefügt';
     renderGloss(document.getElementById('glosq').value);
   }).catch(function(e){msg.textContent='Fehler: '+e.message;});
}
function toggleGloss(){
  const gp=document.getElementById('glosspanel'),ew=document.getElementById('editwrap'),sw=document.getElementById('sportsel').parentNode;
  const show=gp.hidden;
  gp.hidden=!show; ew.hidden=show; sw.style.visibility=show?'hidden':'';
  document.getElementById('glossbtn').textContent=show?'← Bearbeiten':'Glossar';
  if(show){document.getElementById('fbpanel').hidden=true;var fbb0=document.getElementById('fbbtn');if(fbb0)fbb0.firstChild.textContent='Feedback';
    document.getElementById('pendpanel').hidden=true;var pb0=document.getElementById('pendbtn');if(pb0)pb0.firstChild.textContent='Pendenzen';
    document.getElementById('statspanel').hidden=true;document.getElementById('statbtn').textContent='Statistik';}
  if(show&&!gp.dataset.done){gp.dataset.done='1';renderGloss('');
    loadGlossAdditions().then(function(){renderGloss(document.getElementById('glosq').value);});
    document.getElementById('glosq').addEventListener('input',function(e){renderGloss(e.target.value);});
    document.getElementById('gaddbtn').addEventListener('click',addGloss);}
}
// --- Pendenzen: Uebersetzungen, die dem geaenderten deutschen Text hinterherhinken ---
// Grundlage ist der Review-Zustand (isStale): Deutsch wurde inhaltlich geaendert,
// und die Sprache wurde seither weder korrigiert noch als geprueft markiert.
function pendList(){
  // Grundlage sind die Felder im Admin (auch neu getrennte Zellen); Texte von
  // weggefallenen Zellen (z.B. nach "Verbinden") zaehlen nicht mehr.
  var out=[],cids={};
  app.querySelectorAll('.cedit[data-cid]').forEach(function(t){cids[t.dataset.cid]=1;});
  ['fr','it','en'].forEach(function(l){
    Object.keys(cids).forEach(function(cid){
      if(isStale(l,cid))out.push({l:l,cid:cid});
    });
  });
  return out;
}
function pendBadge(){
  var b=document.getElementById('pendbadge');
  if(!b)return;
  var n=pendList().length;
  b.textContent=n;b.hidden=(n===0);
}
function pendLoc(cid){
  var ta=app.querySelector('.cedit[data-cid="'+cid+'"]');
  if(!ta)return null;
  var sec=ta.closest('section.sport'),sid=sec?sec.dataset.sport:'';
  var sname;
  if(sid==='__shared'){sname='Sportartübergreifend';}
  else{var o=sel.querySelector('option[value="'+sid+'"]');sname=o?o.textContent:sid;}
  var tt='';
  var th=ta.closest('details.theme');
  if(th){var t2=th.querySelector('summary .tt');
    if(t2){var c=t2.cloneNode(true);
      // Cluster-Etikett (z.B. «Ski (3)» bei den drei Mental-Bloecken) behalten,
      // damit in der Pendenzenliste klar ist, WELCHER Block gemeint ist
      var sh=c.querySelector('.adm-shtag'),shl=sh?sh.textContent.trim():'';
      c.querySelectorAll('.adm-tag').forEach(function(x){x.parentNode.removeChild(x);});
      tt=c.textContent.trim();if(shl)tt+=' ('+shl.split(' · ').join(', ')+')';}}
  var row=ta.closest('.r'),rl=row?((row.querySelector('.rl')||{}).textContent||''):'';
  var fld=ta.closest('.adm-field'),fl=fld?((fld.querySelector('label')||{}).textContent||''):'';
  return {ta:ta,sec:sec,sname:sname,theme:tt,row:(rl||fl||'').trim()};
}
function renderPend(){
  var items=pendList(),tb=document.getElementById('pendtable');
  document.getElementById('pendcount').textContent=items.length+(items.length===1?' Pendenz':' Pendenzen');
  if(!items.length){tb.innerHTML='<p class="glosnote" style="margin-top:14px">Keine Pendenzen – alle Übersetzungen sind auf dem Stand des deutschen Texts.</p>';return;}
  var LN={fr:'Français',it:'Italiano',en:'English'},h='';
  ['fr','it','en'].forEach(function(l){
    var its=items.filter(function(x){return x.l===l;});
    if(!its.length)return;
    h+='<h3 class="pend-l">'+LN[l]+' <span class="adm-tag">'+its.length+'</span></h3>';
    its.forEach(function(x){
      var lo=pendLoc(x.cid);if(!lo)return;
      var de=curDe(x.cid),sn=de.length>120?de.slice(0,120)+'…':de;
      h+='<div class="pend-it"><div class="pend-meta">'+fbEsc(lo.sname)
        +(lo.theme?' · '+fbEsc(lo.theme):'')+(lo.row?' · '+fbEsc(lo.row):'')+'</div>'
        +'<div class="pend-tx">'+fbEsc(sn)+'</div>'
        +'<button type="button" class="pend-go" data-cid="'+fbEsc(x.cid)+'" data-l="'+l+'">Öffnen &rarr;</button></div>';
    });
  });
  tb.innerHTML=h;
  tb.querySelectorAll('.pend-go').forEach(function(b){
    b.addEventListener('click',function(){pendOpen(b.dataset.cid,b.dataset.l);});
  });
}
function pendOpen(cid,l){
  togglePend(); // Panel schliessen, zurueck zur Bearbeitung
  langSel.value=l;langSel.dispatchEvent(new Event('change'));
  var lo=pendLoc(cid);if(!lo)return;
  sel.value=lo.sec.dataset.sport;showSport(sel.value);
  var p=lo.ta.parentElement;
  while(p){if(p.tagName==='DETAILS')p.open=true;p=p.parentElement;}
  lo.sec.querySelectorAll('.cedit').forEach(autosize);
  setTimeout(function(){
    lo.ta.scrollIntoView({block:'center',behavior:'smooth'});
    lo.ta.classList.add('curchg');
    setTimeout(function(){lo.ta.classList.remove('curchg');},2600);
    lo.ta.focus({preventScroll:true});
  },140);
}
function togglePend(){
  var pp=document.getElementById('pendpanel'),ew=document.getElementById('editwrap'),sw=document.getElementById('sportsel').parentNode;
  var show=pp.hidden;
  pp.hidden=!show; ew.hidden=show; sw.style.visibility=show?'hidden':'';
  document.getElementById('pendbtn').firstChild.textContent=show?'← Bearbeiten':'Pendenzen';
  if(show){
    document.getElementById('glosspanel').hidden=true;document.getElementById('glossbtn').textContent='Glossar';
    document.getElementById('fbpanel').hidden=true;var fbb=document.getElementById('fbbtn');if(fbb)fbb.firstChild.textContent='Feedback';
    document.getElementById('statspanel').hidden=true;document.getElementById('statbtn').textContent='Statistik';
    renderPend();
  }
}
// --- Statistik: Nutzungszahlen der Webseite (Tabelle ftem_stats) -------------
// Bausteine nach der Club-App-Vorlage: KPI-Kacheln, CSS-Saeulenchart (gestapelt),
// Top-Tabelle. Aggregiert wird im Browser. Zeitraum waehlbar (7/30/90/365 Tage
// oder seit Start). Supabase liefert pro Anfrage hoechstens 1000 Zeilen, darum
// wird seitenweise geladen (Range-Header, parallel).
var STAT_DAYS=30,STAT_LAST=null,STAT_BOTINFO=null;
function _dkey(d){function p(n){return (n<10?'0':'')+n;}return d.getFullYear()+'-'+p(d.getMonth()+1)+'-'+p(d.getDate());}
var _MON=['Jan','Feb','Mär','Apr','Mai','Jun','Jul','Aug','Sep','Okt','Nov','Dez'];
// Raster: bis 31 Tage pro Tag, bis 120 Tage pro Woche (ab Montag), sonst pro Monat
function _statGran(tage){return tage<=31?'tag':(tage<=120?'woche':'monat');}
function _bucketStart(d,gran){var x=new Date(d);x.setHours(0,0,0,0);
  if(gran==='woche'){x.setDate(x.getDate()-((x.getDay()+6)%7));}
  else if(gran==='monat'){x.setDate(1);}
  return x;}
function _bucketNext(x,gran){var y=new Date(x);
  if(gran==='tag')y.setDate(y.getDate()+1);else if(gran==='woche')y.setDate(y.getDate()+7);else y.setMonth(y.getMonth()+1);
  return y;}
function zeitChart(reihen,tage,farben,einheit){
  var gran=_statGran(tage),start=new Date();start.setHours(0,0,0,0);start.setDate(start.getDate()-(tage-1));
  var b=_bucketStart(start,gran),end=new Date(),days=[],m={};
  while(b<=end){var k=_dkey(b);days.push({k:k,d:new Date(b)});m[k]={};b=_bucketNext(b,gran);}
  reihen.forEach(function(r){var k=_dkey(_bucketStart(new Date(r.ts),gran));if(m[k])m[k][r.key]=(m[k][r.key]||0)+1;});
  var keys=Object.keys(farben),max=0,n=days.length;
  days.forEach(function(dy){var s=0;keys.forEach(function(kk){s+=m[dy.k][kk]||0;});dy.sum=s;if(s>max)max=s;});
  var mx=max||1,cols='',xs='';
  days.forEach(function(dy,i){
    var segs='',tip=[];
    keys.forEach(function(kk){var c=m[dy.k][kk]||0;
      if(c>0){segs+='<span class="stat-seg" style="height:'+(c/mx*100)+'%;background:'+farben[kk]+'"></span>';
        if(keys.length>1)tip.push(kk+': '+c);}});
    var dd=dy.d.getDate(),mm=dy.d.getMonth()+1,lbl,title;
    if(gran==='tag'){title=dd+'.'+mm+'.';lbl=(n<=14)?String(dd):([1,5,10,15,20,25].indexOf(dd)>=0?dd+'.':'');}
    else if(gran==='woche'){title='Woche ab '+dd+'.'+mm+'.';lbl=(n<=10||i%2===0)?dd+'.'+mm+'.':'';}
    else{title=_MON[mm-1]+' '+dy.d.getFullYear();lbl=_MON[mm-1]+(mm===1||i===0?' '+String(dy.d.getFullYear()).slice(2):'');}
    title+=' · '+dy.sum+' '+einheit+(tip.length?' ('+tip.join(', ')+')':'');
    cols+='<span class="stat-col" title="'+fbEsc(title)+'">'+segs+(dy.sum>0?'<b class="stat-n">'+dy.sum+'</b>':'')+'</span>';
    xs+='<i>'+lbl+'</i>';
  });
  return '<div class="stat-cht'+(n>16?' viele':'')+'">'+cols+'</div><div class="stat-x">'+xs+'</div>';
}
function _statKpi(v,lbl){return '<div class="stat-kpi"><b>'+v+'</b><span>'+lbl+'</span></div>';}
function _statRange(tage){return tage>=3650?'seit Start':(tage===365?'365 Tagen':tage+' Tagen');}
// Automatische Zugriffe erkennen (nur Eintraege mit Herkunft, ab 06.11.2026):
// a) Rechenzentrums-Standorte grosser Anbieter in den USA (Suchmaschinen,
//    Link-Vorschauen von WhatsApp/Teams/Facebook), b) Orte, von denen Zugriffe in
//    sehr regelmaessigem Takt kommen (z. B. alle 10 Minuten = Ueberwachungsdienst).
var STAT_HIDEBOT=true;
var DC_CITIES=['Ashburn','Boydton','Sandston','Henrico','Des Moines','West Des Moines','Council Bluffs','Prineville','The Dalles','Boardman','Hillsboro','Quincy','Forest City','Lenoir','Moncks Corner','Gallatin','DeKalb','Huntsville','Fort Worth','Altoona','Los Lunas','New Albany','Papillion','Eagle Mountain','Pryor','Hilliard','San Antonio','Clifton','Santa Clara','Mountain View'];
function _botKeys(rows){
  var by={};rows.forEach(function(x){if(x.kind!=='zugriff'||String(x.meta||'').charAt(0)!=='{')return;
    var g=null;try{g=JSON.parse(x.meta);}catch(_){}if(!g)return;
    var k=(g.c||'')+'|'+(g.r||'')+'|'+(g.ci||'');(by[k]=by[k]||[]).push(new Date(x.created_at).getTime());});
  var out={};
  Object.keys(by).forEach(function(k){var t=by[k].sort(function(a,b){return a-b;});
    var p=k.split('|');
    if(p[0]==='US'&&DC_CITIES.indexOf(p[2])>=0){out[k]='Rechenzentrum';return;}
    if(t.length<30)return;
    var d=[];for(var i=1;i<t.length;i++)d.push(t[i]-t[i-1]);
    var s=d.slice().sort(function(a,b){return a-b;}),med=s[Math.floor(s.length/2)];
    if(med>3*3600e3)return;
    var near=d.filter(function(v){return Math.abs(v-med)<=med*0.15;}).length;
    if(near/d.length>=0.6)out[k]='regelmässiger Takt (ca. alle '+Math.round(med/60000)+' Min.)';});
  return out;
}
function _isBot(x,bk){if(x.kind!=='zugriff'||String(x.meta||'').charAt(0)!=='{')return false;
  var g=null;try{g=JSON.parse(x.meta);}catch(_){}if(!g)return false;
  return !!bk[(g.c||'')+'|'+(g.r||'')+'|'+(g.ci||'')];}
function renderStats(rows,tage){
  var body=document.getElementById('statsbody');
  var allRows=rows,bk=_botKeys(rows),nBot=0;
  if(STAT_HIDEBOT){rows=rows.filter(function(x){var b=_isBot(x,bk);if(b)nBot++;return !b;});}
  else rows.forEach(function(x){if(_isBot(x,bk))nBot++;});
  STAT_BOTINFO={n:nBot,keys:bk};
  // "Seit Start": effektive Laenge ab dem aeltesten Eintrag
  if(tage>=3650){var old=rows.length?new Date(rows[rows.length-1].created_at):new Date();
    var eff=Math.max(1,Math.ceil((Date.now()-new Date(old).setHours(0,0,0,0))/864e5));}
  else var eff=tage;
  var PER=tage>=3650?'seit Start':(tage+' T'), ZR=tage>=3650?'seit Start':('in '+_statRange(tage)), gran=_statGran(eff);
  var granTxt={tag:'pro Tag',woche:'pro Woche',monat:'pro Monat'}[gran];
  var d0=new Date();d0.setHours(0,0,0,0);var t0=d0.getTime(),t7=Date.now()-7*864e5;
  var ki=[],zu=[],sports={},picks={},kiToday=0,ki7=0,zuToday=0,zu7=0,zuLang={},qaList=[],links=[],geo=[];
  rows.forEach(function(x){
    var t=new Date(x.created_at).getTime();
    if(x.kind==='ki_frage'){ki.push({ts:x.created_at,key:'KI-Fragen'});if(t>=t0)kiToday++;if(t>=t7)ki7++;
      var qa=null;try{qa=JSON.parse(x.meta);}catch(_){}
      if(qa&&qa.q){qa.ts=x.created_at;qaList.push(qa);}}
    else if(x.kind==='zugriff'){var zm=String(x.meta||'de'),l;
      if(zm.charAt(0)==='{'){var g=null;try{g=JSON.parse(zm);}catch(_){}
        l=String((g&&g.l)||'de').toUpperCase().slice(0,2);if(g){g.ts=x.created_at;geo.push(g);}}
      else l=zm.toUpperCase().slice(0,2);
      zu.push({ts:x.created_at,key:l});zuLang[l]=(zuLang[l]||0)+1;if(t>=t0)zuToday++;if(t>=t7)zu7++;}
    else if(x.kind==='sport'&&x.meta){var s=sports[x.meta]||{n:0,last:x.created_at};
      s.n++;if(x.created_at>s.last)s.last=x.created_at;sports[x.meta]=s;}
    else if(x.kind==='sportwahl'&&x.meta){picks[x.meta]=(picks[x.meta]||0)+1;}
    else if(x.kind==='link'&&x.meta){var o=null;try{o=JSON.parse(x.meta);}catch(_){}
      if(o&&o.u){o.ts=x.created_at;links.push(o);}}
  });
  var LFARBEN={'DE':'#d52b1e','FR':'#1f8fa6','IT':'#e2a900','EN':'#e8772e'};
  var leg='';Object.keys(LFARBEN).forEach(function(l){if(zuLang[l])leg+='<i><span class="dot" style="background:'+LFARBEN[l]+'"></span>'+l+' · '+zuLang[l]+' ('+Math.round(zuLang[l]/zu.length*100)+' %)</i>';});
  var spName={};for(var oi=0;oi<sel.options.length;oi++){var o=sel.options[oi];if(o.value!=='__shared')spName[o.value]=o.textContent;}
  var spSum=0;Object.keys(sports).forEach(function(k){spSum+=sports[k].n;});
  var top=Object.keys(sports).map(function(k){return {id:k,n:sports[k].n,last:sports[k].last};})
    .sort(function(a,b){return b.n-a.n;});
  function fdate(iso){var d=new Date(iso);function p(n){return (n<10?'0':'')+n;}
    return p(d.getDate())+'.'+p(d.getMonth()+1)+'.'+d.getFullYear()+' '+p(d.getHours())+':'+p(d.getMinutes());}
  var topHtml=top.length?('<div class="stat-cht-t">Besuchte Sportarten ('+PER+')</div>'
    +'<table class="stat-top"><thead><tr><th>Sportart</th><th>Aufrufe</th><th>Anteil</th><th>zuletzt</th></tr></thead><tbody>'
    +top.map(function(x){return '<tr><td>'+fbEsc(spName[x.id]||x.id)+'</td><td>'+x.n+'</td><td>'+Math.round(x.n/spSum*100)+' %</td><td>'+fdate(x.last)+'</td></tr>';}).join('')
    +'</tbody></table>'):'';
  // Bewusst gewaehlte Sportart (Sportart-Wahl / Menue auf der Startseite), ab 25.11.2026
  var pkSum=0;Object.keys(picks).forEach(function(k){pkSum+=picks[k];});
  var pk=Object.keys(picks).map(function(k){return {id:k,n:picks[k]};}).sort(function(a,b){return b.n-a.n;});
  topHtml+=pk.length?('<div class="stat-cht-t">Gewählte Sportart auf der Startseite ('+PER+')</div>'
    +'<table class="stat-top"><thead><tr><th>Sportart</th><th>Wahlen</th><th>Anteil</th></tr></thead><tbody>'
    +pk.map(function(x){return '<tr><td>'+fbEsc(spName[x.id]||x.id)+'</td><td>'+x.n+'</td><td>'+Math.round(x.n/pkSum*100)+' %</td></tr>';}).join('')
    +'</tbody></table>'):'';
  topHtml+='<div class="stat-botnote">Besuchte Sportarten: ein Aufruf des Athlet:innen-Wegs pro Sitzung und Sportart. Seit 25.11.2026 zählt ein Aufruf über die blosse Vorwahl (Ski Alpin) erst nach 20 s, damit «falsch gelandete» Besuche nicht mitzählen. Gewählte Sportart: bewusste Wahl im Menü oder in «Wähle deine Sportart», einmal pro Sitzung.</div>';
  function avg(n){return (n/eff).toFixed(1).replace('.',',');}
  var kpiZr=tage>=3650?'Seit Start':(tage+' Tage');
  var hZu='<div class="stat-card"><div class="stat-h"><b>Zugriffe</b><span class="stat-pill">'+zu.length+' '+ZR+'</span></div>'
    +'<div class="stat-sub">Ein Zugriff = eine Browser-Sitzung (einmal pro Besuch gezählt, ohne Cookies, IDs oder IP-Adressen).</div>'
    +'<div class="stat-kpis">'+_statKpi(zuToday,'Heute')+_statKpi(zu7,'7 Tage')+(tage!==7?_statKpi(zu.length,kpiZr):'')+_statKpi(avg(zu.length),'Ø pro Tag · '+PER)+'</div>'
    +'<div class="stat-cht-t">Zugriffe '+granTxt+' ('+PER+') · gestapelt nach Sprache</div>'
    +zeitChart(zu,eff,LFARBEN,'Zugriffe')
    +(leg?'<div class="stat-leg">'+leg+'</div>':'')
    +topHtml+'</div>';
  var hKi='<div class="stat-card"><div class="stat-h"><b>KI-Fragen (FTEM-Coach)</b><span class="stat-pill">'+ki.length+' '+ZR+'</span></div>'
    +'<div class="stat-sub">Eine Frage = eine beantwortete Frage an den FTEM-Coach (serverseitig gezählt, Limite 10/Tag pro IP).</div>'
    +'<div class="stat-kpis">'+_statKpi(kiToday,'Heute')+_statKpi(ki7,'7 Tage')+(tage!==7?_statKpi(ki.length,kpiZr):'')+_statKpi(avg(ki.length),'Ø pro Tag · '+PER)+'</div>'
    +'<div class="stat-cht-t">Fragen '+granTxt+' ('+PER+')</div>'
    +zeitChart(ki,eff,{'KI-Fragen':'#d52b1e'},'Fragen')
    +(qaList.length?('<div class="stat-cht-t">Letzte Fragen &amp; Antworten ('+Math.min(qaList.length,100)+(qaList.length>100?' von '+qaList.length:'')+')</div>'
      +'<div class="stat-qa">'+qaList.slice(0,100).map(function(x){
        var sportN=x.s?fbEsc(x.s):'';
        return '<details><summary><span class="qa-t">'+fdate(x.ts)+'</span>'
          +'<span class="qa-l">'+fbEsc(String(x.l||'de').toUpperCase())+'</span>'
          +(sportN?('<span class="qa-s">'+sportN+'</span>'):'')
          +'<span class="qa-q">'+fbEsc(x.q)+'</span></summary>'
          +'<div class="qa-a">'+fbEsc(x.a||'').replace(/\n/g,'<br>')+'</div></details>';
      }).join('')+'</div>'):'<p class="glosnote">Frage-Texte erscheinen hier ab dem nächsten Deploy (ältere Fragen wurden nur gezählt, ohne Text).</p>')
    +'</div>';
  var intro=rows.length?'':'<p class="glosnote" style="margin-top:14px">Keine Daten in diesem Zeitraum.</p>';
  var bl=Object.keys(bk).map(function(k){var p=k.split('|');return fbEsc((p[2]||'?')+(p[1]?' ('+p[1]+')':'')+', '+p[0])+': '+fbEsc(bk[k]);});
  intro+='<div class="stat-botbar"><label><input type="checkbox" '+(STAT_HIDEBOT?'checked ':'')+'onchange="STAT_HIDEBOT=this.checked;if(STAT_LAST)renderStats(STAT_LAST.rows,STAT_LAST.tage)"> Automatische Zugriffe ausblenden</label>'
    +'<span>'+nBot+' Zugriffe '+(STAT_HIDEBOT?'ausgeblendet':'als automatisch erkannt')+' (Überwachungsdienste, Suchmaschinen, Link-Vorschauen)</span>'
    +(bl.length?'<details><summary>Erkannte Quellen ('+bl.length+')</summary><div>'+bl.join('<br>')+'</div></details>':'')
    +'<div class="stat-botnote">Erkennung ab Erfassung der Herkunft (06.11.2026); ältere Zugriffe lassen sich nicht zuordnen. Seit dem 10.11.2026 werden sich selbst als Bot meldende Besucher gar nicht mehr gezählt.</div></div>';
  STAT_LINKS={links:links,eff:eff,tage:tage,PER:PER,ZR:ZR,kpiZr:kpiZr,granTxt:granTxt,spName:spName,fdate:fdate};
  STAT_GEO={geo:geo,zu:zu.length,PER:PER,ZR:ZR};
  body.innerHTML=intro+hZu+'<div id="statgeo"></div><div id="statlinks"></div>'+hKi;
  renderLinkCard();renderGeoCard();
  document.getElementById('statinfo').textContent=(tage>=3650?'seit Start':('letzte '+tage+' Tage'))+' · '+rows.length+' Einträge · aktualisiert '+new Date().toLocaleTimeString('de-CH',{hour:'2-digit',minute:'2-digit'});
}
// Karte C: Link-Klicks (kind 'link', meta = JSON mit Link + Fundort)
var STAT_LINKS=null,STAT_LSPORT='';
// Sprachversionen eines Links (FR/IT-Lernflink …) auf den deutschen Link zurueckfuehren,
// damit derselbe Inhalt in allen Sprachen als eine Zeile erscheint.
var LINK_REV=__LINK_REV__;
var _AREA={home:'Startseite',seite:'Startseite',bottombar:'Menüleiste',mlist:'Mission'};
function _linkHost(u){try{var x=new URL(u);var p=x.pathname.length>1?x.pathname:'';return x.host.replace(/^www\./,'')+p+(x.hash||'');}catch(_){return u;}}
function _top(obj){var b='',n=-1;Object.keys(obj).forEach(function(k){if(obj[k]>n){n=obj[k];b=k;}});return b;}
function renderLinkCard(){
  var box=document.getElementById('statlinks');if(!box||!STAT_LINKS)return;
  var D=STAT_LINKS,all=D.links,spName=D.spName;
  var sps={};all.forEach(function(o){var k=o.s||'';sps[k]=(sps[k]||0)+1;});
  var L=STAT_LSPORT?all.filter(function(o){return (o.s||'')===(STAT_LSPORT==='_none'?'':STAT_LSPORT);}):all;
  var d0=new Date();d0.setHours(0,0,0,0);var t0=d0.getTime(),t7=Date.now()-7*864e5,nT=0,n7=0;
  var byU={},byTh={};
  L.forEach(function(o){var t=new Date(o.ts).getTime();if(t>=t0)nT++;if(t>=t7)n7++;
    var cu=LINK_REV[o.u]||o.u,lg=String(o.l||'de').toUpperCase();
    var u=byU[cu]||(byU[cu]={n:0,txt:{},ctx:{},lang:{},last:o.ts});u.n++;if(o.ts>u.last)u.last=o.ts;
    u.lang[lg]=(u.lang[lg]||0)+1;
    if(o.t)u.txt[o.t]=(u.txt[o.t]||0)+(lg==='DE'?1000:1);
    var area=_AREA[o.a]||o.a||'Startseite';
    var where=o.s?((spName[o.s]||o.s)+(o.k?' · '+o.k:'')+(o.r&&lg==='DE'?' · '+o.r:'')+(o.st?' · '+o.st:'')):area;
    u.ctx[where]=(u.ctx[where]||0)+1;
    var tk=o.k||(o.s?'(ohne Thema)':area);
    var th=byTh[tk]||(byTh[tk]={n:0,u:{}});th.n++;th.u[cu]=1;});
  var opts='<option value="">Alle Sportarten ('+all.length+')</option>'
    +Object.keys(sps).filter(function(k){return k;}).sort(function(a,b){return sps[b]-sps[a];})
      .map(function(k){return '<option value="'+fbEsc(k)+'"'+(STAT_LSPORT===k?' selected':'')+'>'+fbEsc(spName[k]||k)+' ('+sps[k]+')</option>';}).join('')
    +(sps['']?'<option value="_none"'+(STAT_LSPORT==='_none'?' selected':'')+'>Startseite &amp; Übersichten ('+sps['']+')</option>':'');
  var uList=Object.keys(byU).map(function(k){return {u:k,n:byU[k].n,t:_top(byU[k].txt),w:_top(byU[k].ctx),wn:Object.keys(byU[k].ctx).length,last:byU[k].last,
      lg:Object.keys(byU[k].lang).sort(function(a,b){return byU[k].lang[b]-byU[k].lang[a];}).map(function(l){return l+' '+byU[k].lang[l];}).join(' · ')};})
    .sort(function(a,b){return b.n-a.n||(a.t<b.t?-1:1);});
  var thList=Object.keys(byTh).map(function(k){return {k:k,n:byTh[k].n,nu:Object.keys(byTh[k].u).length};}).sort(function(a,b){return b.n-a.n;});
  function urow(x){return '<tr><td><a href="'+fbEsc(/^assets\//.test(x.u)?'/'+x.u:x.u)+'\" target="_blank" rel="noopener">'+fbEsc(x.t||_linkHost(x.u))+'</a>'
    +'<div class="stat-lu">'+fbEsc(_linkHost(x.u))+'</div><div class="stat-lu">'+fbEsc(x.lg)+'</div></td>'
    +'<td>'+fbEsc(x.w)+(x.wn>1?' <span class="stat-lu">(+'+(x.wn-1)+' weitere)</span>':'')+'</td>'
    +'<td>'+x.n+'</td><td>'+Math.round(x.n/L.length*100)+' %</td><td>'+D.fdate(x.last)+'</td></tr>';}
  var TH='<thead><tr><th>Link</th><th>Wo (häufigster Fundort)</th><th>Klicks</th><th>Anteil</th><th>zuletzt</th></tr></thead>';
  var uHtml=uList.length?('<div class="stat-cht-t">Meistgeklickte Links ('+D.PER+')</div>'
    +'<table class="stat-top stat-ltab">'+TH+'<tbody>'+uList.slice(0,25).map(urow).join('')+'</tbody></table>'
    +(uList.length>25?'<details class="stat-more"><summary>Alle '+uList.length+' Links anzeigen</summary><table class="stat-top stat-ltab">'+TH+'<tbody>'+uList.slice(25).map(urow).join('')+'</tbody></table></details>':'')):'';
  var thHtml=thList.length?('<div class="stat-cht-t">Klicks nach Thema ('+D.PER+')</div>'
    +'<table class="stat-top"><thead><tr><th>Thema</th><th>Klicks</th><th>Anteil</th><th>versch. Links</th></tr></thead><tbody>'
    +thList.slice(0,20).map(function(x){return '<tr><td>'+fbEsc(x.k)+'</td><td>'+x.n+'</td><td>'+Math.round(x.n/L.length*100)+' %</td><td>'+x.nu+'</td></tr>';}).join('')
    +'</tbody></table>'):'';
  box.innerHTML='<div class="stat-card"><div class="stat-h"><b>Link-Klicks</b><span class="stat-pill">'+L.length+' '+D.ZR+'</span>'
    +'<select class="stat-lsel" onchange="STAT_LSPORT=this.value;renderLinkCard()">'+opts+'</select></div>'
    +'<div class="stat-sub">Ein Klick = ein angeklickter Link, der die FTEM-Seite verlässt (Lernflink, swiss-ski.ch, Dokumente …), einmal pro Besuch und Fundort gezählt. Sprachversionen desselben Links werden zusammengefasst (Aufteilung DE/FR/IT/EN unter dem Link). Gezählt wird ab der Veröffentlichung dieser Funktion.</div>'
    +'<div class="stat-kpis">'+_statKpi(nT,'Heute')+_statKpi(n7,'7 Tage')+(D.tage!==7?_statKpi(L.length,D.kpiZr):'')+_statKpi(Object.keys(byU).length,'versch. Links')+'</div>'
    +'<div class="stat-cht-t">Klicks '+D.granTxt+' ('+D.PER+')</div>'
    +zeitChart(L.map(function(o){return {ts:o.ts,key:'Klicks'};}),D.eff,{'Klicks':'#1f8fa6'},'Klicks')
    +thHtml+uHtml
    +(L.length?'':'<p class="glosnote">Noch keine Link-Klicks in diesem Zeitraum.</p>')+'</div>';
}
// Karte D: Herkunft der Zugriffe (Welt- und Schweizkarte). Die Herkunft
// (Land, Kanton, Ort, Koordinaten auf ca. 10 km gerundet) setzt die Netlify-
// Funktion "hit" aus der IP - die IP selbst wird nicht gespeichert.
// Kartenformen: assets/geo/ftem_geo.json (Natural-Earth-Projektion fuer die Welt,
// einfache Lat/Lon-Projektion fuer die Schweiz), wird erst hier geladen.
var STAT_GEO=null,GEO_SHAPES=null,GEO_URL='__GEO_URL__';
function _geoColor(n,max){if(!n)return 'var(--geo0,#e9edf1)';
  var t=Math.log(1+n)/Math.log(1+max);t=0.18+0.82*t;
  function mix(a,b){return Math.round(a+(b-a)*t);}
  return 'rgb('+mix(253,180)+','+mix(224,20)+','+mix(220,12)+')';}
function _neXY(W,lo,la){var l=lo*Math.PI/180,p=la*Math.PI/180,p2=p*p,p4=p2*p2;
  var x=l*(0.8707-0.131979*p2+p4*(-0.013791+p4*(0.003971*p2-0.001529*p4)));
  var y=p*(1.007226+p2*(0.015085+p4*(-0.044475+0.028874*p2-0.005916*p4)));
  return [W.tx+W.k*x,W.ty-W.k*y];}
function _chXY(C,lo,la){return [C.pad+(lo*C.cos-C.x0)*C.k,C.pad+(-la-C.y0)*C.k];}
function _geoTable(title,list,tot,cols){
  if(!list.length)return '';
  return '<div class="stat-cht-t">'+title+'</div><table class="stat-top"><thead><tr><th>'+cols+'</th><th>Zugriffe</th><th>Anteil</th></tr></thead><tbody>'
    +list.map(function(x){return '<tr><td>'+fbEsc(x.n)+'</td><td>'+x.v+'</td><td>'+Math.round(x.v/tot*100)+' %</td></tr>';}).join('')+'</tbody></table>';}
function renderGeoCard(){
  var box=document.getElementById('statgeo');if(!box||!STAT_GEO)return;
  if(!GEO_SHAPES){box.innerHTML='<div class="stat-card"><div class="stat-h"><b>Herkunft der Zugriffe</b></div><p class="glosnote">Karten werden geladen …</p></div>';
    fetch(GEO_URL).then(function(r){if(!r.ok)throw new Error('HTTP '+r.status);return r.json();})
      .then(function(j){GEO_SHAPES=j;renderGeoCard();})
      .catch(function(e){box.innerHTML='<div class="stat-card"><div class="stat-h"><b>Herkunft der Zugriffe</b></div><p class="glosnote">Karten konnten nicht geladen werden ('+fbEsc(e.message)+').</p></div>';});
    return;}
  var D=STAT_GEO,G=D.geo,W=GEO_SHAPES.world,C=GEO_SHAPES.ch;
  var byC={},byK={},byCity={},chN=0;
  G.forEach(function(g){if(g.c)byC[g.c]=(byC[g.c]||0)+1;
    if(g.c==='CH'){chN++;var r=String(g.r||'').replace(/^CH-/,'').toUpperCase();if(r)byK[r]=(byK[r]||0)+1;
      if(g.ci&&isFinite(g.la)&&isFinite(g.lo)){var ck=g.ci;var o=byCity[ck]||(byCity[ck]={n:0,la:g.la,lo:g.lo});o.n++;}}});
  var maxC=0;Object.keys(byC).forEach(function(k){if(byC[k]>maxC)maxC=byC[k];});
  var maxK=0;Object.keys(byK).forEach(function(k){if(byK[k]>maxK)maxK=byK[k];});
  // Weltkarte
  var wp='';Object.keys(W.c).forEach(function(k){var n=byC[k]||0;
    wp+='<path d="'+W.c[k].d+'" style="fill:'+_geoColor(n,maxC)+'"><title>'+fbEsc(W.c[k].n)+': '+n+' Zugriffe</title></path>';});
  var wsvg='<svg class="geo-map" viewBox="0 0 '+W.w+' '+W.h+'" role="img" aria-label="Weltkarte der Zugriffe">'+wp+'</svg>';
  // Schweizkarte: Kantone eingefaerbt, Orte als Punkte
  var cp='';Object.keys(C.c).forEach(function(k){var n=byK[k]||0;
    cp+='<path d="'+C.c[k].d+'" style="fill:'+_geoColor(n,maxK)+'"><title>'+fbEsc(C.c[k].n)+': '+n+' Zugriffe</title></path>';});
  cp+='<path d="'+C.lakes+'" class="geo-lake"/>';
  var cities=Object.keys(byCity).map(function(k){return {n:k,v:byCity[k].n,la:byCity[k].la,lo:byCity[k].lo};}).sort(function(a,b){return b.v-a.v;});
  var maxCi=cities.length?cities[0].v:1;
  cities.slice().reverse().forEach(function(x){var p=_chXY(C,x.lo,x.la);if(p[0]<0||p[1]<0||p[0]>C.w||p[1]>C.h)return;
    var r=3+11*Math.sqrt(x.v/maxCi);
    cp+='<circle cx="'+p[0].toFixed(1)+'" cy="'+p[1].toFixed(1)+'" r="'+r.toFixed(1)+'" class="geo-dot"><title>'+fbEsc(x.n)+': '+x.v+' Zugriffe</title></circle>';});
  var csvg='<svg class="geo-map" viewBox="0 0 '+C.w+' '+C.h+'" role="img" aria-label="Schweizkarte der Zugriffe">'+cp+'</svg>';
  var cList=Object.keys(byC).map(function(k){return {n:(W.c[k]&&W.c[k].n)||k,v:byC[k]};}).sort(function(a,b){return b.v-a.v;});
  var kList=Object.keys(byK).map(function(k){return {n:(C.c[k]&&C.c[k].n)||k,v:byK[k]};}).sort(function(a,b){return b.v-a.v;});
  var noGeo=D.zu-G.length;
  var sub='Herkunft aus der IP-Adresse abgeleitet (Land, Kanton, Ort – auf ca. 10 km gerundet), die IP-Adresse selbst wird nicht gespeichert. '
    +'Erfasst ab der Veröffentlichung dieser Funktion'+(noGeo>0?' – '+noGeo+' ältere Zugriffe im Zeitraum sind ohne Herkunft':'')+'. Der Ort ist eine Schätzung des Internetanbieters und kann abweichen.';
  var legend='<div class="geo-leg"><span>wenig</span><i style="background:'+_geoColor(1,10)+'"></i><i style="background:'+_geoColor(3,10)+'"></i><i style="background:'+_geoColor(10,10)+'"></i><span>viel</span></div>';
  box.innerHTML='<div class="stat-card"><div class="stat-h"><b>Herkunft der Zugriffe</b><span class="stat-pill">'+G.length+' mit Herkunft '+D.ZR+'</span></div>'
    +'<div class="stat-sub">'+sub+'</div>'
    +(G.length?'':'<p class="glosnote">Noch keine Zugriffe mit Herkunft in diesem Zeitraum.</p>')
    +'<div class="stat-kpis">'+_statKpi(cList.length,'Länder')+_statKpi(G.length?Math.round(chN/G.length*100)+' %':'–','aus der Schweiz')+_statKpi(kList.length,'Kantone')+_statKpi(cities.length,'Orte in der Schweiz')+'</div>'
    +'<div class="stat-cht-t">Welt · Zugriffe pro Land ('+D.PER+')</div>'+wsvg+legend
    +'<div class="geo-cols"><div>'+_geoTable('Länder ('+D.PER+')',cList.slice(0,15),G.length,'Land')+'</div></div>'
    +'<div class="stat-cht-t">Schweiz · Zugriffe pro Kanton, Punkte = Orte ('+D.PER+')</div>'+csvg+legend
    +'<div class="geo-cols"><div>'+_geoTable('Kantone',kList,chN,'Kanton')+'</div><div>'
    +_geoTable('Orte (Top 20)',cities.slice(0,20),chN,'Ort')+'</div></div></div>';
}
function _statRangeBtns(){
  var w=document.getElementById('statrange');if(!w)return;
  w.querySelectorAll('button').forEach(function(b){b.classList.toggle('on',+b.dataset.d===STAT_DAYS);});
}
function setStatDays(d){STAT_DAYS=d;_statRangeBtns();loadStats();}
function loadStats(){
  var body=document.getElementById('statsbody'),tage=STAT_DAYS;
  _statRangeBtns();
  body.innerHTML='<p class="glosnote" style="margin-top:14px">Lade Statistik …</p>';
  var q=SUPA_URL+'/rest/v1/ftem_stats?select=created_at,kind,meta&order=created_at.desc,id.desc';
  if(tage<3650)q+='&created_at=gte.'+encodeURIComponent(new Date(Date.now()-tage*864e5).toISOString());
  var H={apikey:SUPA_KEY,Authorization:'Bearer '+SUPA_KEY};
  var PAGE=1000;
  function page(i){return fetch(q,{headers:Object.assign({'Range-Unit':'items',Range:(i*PAGE)+'-'+(i*PAGE+PAGE-1)},H)})
    .then(function(r){if(!r.ok&&r.status!==206)throw new Error('HTTP '+r.status);return r.json();});}
  // erste Seite mit Gesamtzahl holen, Rest parallel
  fetch(q,{headers:Object.assign({'Range-Unit':'items',Range:'0-'+(PAGE-1),Prefer:'count=exact'},H)})
   .then(function(r){if(!r.ok&&r.status!==206)throw new Error('HTTP '+r.status);
     var cr=r.headers.get('content-range')||'',tot=parseInt(cr.split('/')[1],10);
     return r.json().then(function(first){
       var n=isNaN(tot)?1:Math.ceil(tot/PAGE),ps=[];
       if(n>1)body.innerHTML='<p class="glosnote" style="margin-top:14px">Lade Statistik … ('+tot+' Einträge)</p>';
       for(var i=1;i<n;i++)ps.push(page(i));
       return Promise.all(ps).then(function(rest){return rest.reduce(function(a,b){return a.concat(b);},first);});
     });})
   .then(function(rows){if(tage===STAT_DAYS){STAT_LAST={rows:rows||[],tage:tage};renderStats(rows||[],tage);}})
   .catch(function(e){
     body.innerHTML='<div class="stat-err"><b>Statistik konnte nicht geladen werden</b> ('+fbEsc(e.message)+').<br>'
      +'Falls die Tabelle fehlt, kann Luca sie in Supabase (SQL-Editor) einmalig anlegen:<br>'
      +'<code>create table if not exists public.ftem_stats (id bigint generated always as identity primary key, created_at timestamptz not null default now(), kind text not null, meta text);</code><br>'
      +'<code>alter table public.ftem_stats enable row level security;</code><br>'
      +'<code>create policy "stats einfuegen" on public.ftem_stats for insert with check (true);</code><br>'
      +'<code>create policy "stats lesen" on public.ftem_stats for select using (true);</code></div>';
   });
}
function toggleStats(){
  var sp=document.getElementById('statspanel'),ew=document.getElementById('editwrap'),sw=document.getElementById('sportsel').parentNode;
  var show=sp.hidden;
  sp.hidden=!show; ew.hidden=show; sw.style.visibility=show?'hidden':'';
  document.getElementById('statbtn').textContent=show?'← Bearbeiten':'Statistik';
  if(show){
    document.getElementById('glosspanel').hidden=true;document.getElementById('glossbtn').textContent='Glossar';
    document.getElementById('fbpanel').hidden=true;var fbb=document.getElementById('fbbtn');if(fbb)fbb.firstChild.textContent='Feedback';
    document.getElementById('pendpanel').hidden=true;var pb=document.getElementById('pendbtn');if(pb)pb.firstChild.textContent='Pendenzen';
    loadStats();
  }
}
// --- Feedback-Verwaltung im Admin ---
var FEEDBACK=null;
function fbEsc(s){return String(s==null?'':s).replace(/[&<>]/g,function(c){return {'&':'&amp;','<':'&lt;','>':'&gt;'}[c];});}
function fbFetch(){
  if(!SUPA_URL||!SUPA_KEY)return Promise.resolve([]);
  return fetch(SUPA_URL+'/rest/v1/ftem_feedback?select=*&order=created_at.desc',
      {headers:{apikey:SUPA_KEY,Authorization:'Bearer '+SUPA_KEY}})
    .then(function(r){return r.ok?r.json():[];}).catch(function(){return [];});
}
function fbBadge(){
  var open=(FEEDBACK||[]).filter(function(f){return !f.done;}).length;
  var b=document.getElementById('fbbadge');
  if(b){b.textContent=open;b.hidden=(open===0);}
}
function renderFeedback(){
  var onlyOpen=document.getElementById('fbopen').checked;
  var rows=(FEEDBACK||[]).filter(function(f){return onlyOpen?!f.done:true;});
  document.getElementById('fbcount').textContent=rows.length+(rows.length===1?' Eintrag':' Einträge');
  if(!rows.length){document.getElementById('fbtable').innerHTML='<p class="glosnote">Keine '+(onlyOpen?'offenen ':'')+'Feedbacks vorhanden.</p>';return;}
  var h='';
  rows.forEach(function(f){
    var d=f.created_at?new Date(f.created_at):null;
    var ds=d?d.toLocaleString('de-CH',{day:'2-digit',month:'2-digit',year:'numeric',hour:'2-digit',minute:'2-digit'}):'';
    var who=f.anonymous?'<span class="fbtag anon">anonym</span>':'<span class="fbtag">'+(fbEsc(f.name)||'ohne Namen')+'</span>';
    var meta=['<span><b>'+ds+'</b></span>','<span>'+String(f.lang||'de').toUpperCase()+'</span>'];
    if(!f.anonymous){
      if(f.verband)meta.push('<span><b>Verband:</b> '+fbEsc(f.verband)+'</span>');
      if(f.email)meta.push('<span><b>E-Mail:</b> <a href="mailto:'+fbEsc(f.email)+'">'+fbEsc(f.email)+'</a></span>');
    }
    if(f.page)meta.push('<span><b>Seite:</b> '+fbEsc(f.page)+'</span>');
    h+='<div class="fbcard'+(f.done?' done':'')+'"><div class="fbc-main">'
      +'<div class="fbc-msg">'+fbEsc(f.message)+'</div>'
      +'<div class="fbc-meta">'+who+meta.join('')+'</div></div>'
      +'<div class="fbc-act"><button data-fbdone="'+fbEsc(f.id)+'">'+(f.done?'↺ Wieder öffnen':'✓ Erledigt')+'</button></div></div>';
  });
  var t=document.getElementById('fbtable');t.innerHTML=h;
  t.querySelectorAll('[data-fbdone]').forEach(function(btn){btn.addEventListener('click',function(){markDone(btn.getAttribute('data-fbdone'));});});
}
function markDone(id){
  var f=(FEEDBACK||[]).filter(function(x){return String(x.id)===String(id);})[0]; if(!f)return;
  var nv=!f.done; f.done=nv; renderFeedback(); fbBadge();
  if(SUPA_URL&&SUPA_KEY){
    fetch(SUPA_URL+'/rest/v1/ftem_feedback?id=eq.'+encodeURIComponent(id),{method:'PATCH',
      headers:{apikey:SUPA_KEY,Authorization:'Bearer '+SUPA_KEY,'Content-Type':'application/json',Prefer:'return=minimal'},
      body:JSON.stringify({done:nv})}).catch(function(){});
  }
}
function toggleFb(){
  var fp=document.getElementById('fbpanel'),gp=document.getElementById('glosspanel'),ew=document.getElementById('editwrap'),sw=document.getElementById('sportsel').parentNode;
  var show=fp.hidden;
  fp.hidden=!show;
  if(show){gp.hidden=true;document.getElementById('glossbtn').textContent='Glossar';
    document.getElementById('pendpanel').hidden=true;var pb1=document.getElementById('pendbtn');if(pb1)pb1.firstChild.textContent='Pendenzen';
    document.getElementById('statspanel').hidden=true;document.getElementById('statbtn').textContent='Statistik';}
  ew.hidden=show; sw.style.visibility=show?'hidden':'';
  document.getElementById('fbbtn').firstChild.textContent=show?'← Bearbeiten':'Feedback';
  if(show)renderFeedback();
}
function showFbToast(n){
  var t=document.createElement('div');t.className='fbtoast';
  t.innerHTML='<span class="fbtoast-ic"><svg viewBox="0 0 24 24" width="20" height="20" fill="none" stroke="#fff" stroke-width="1.9" stroke-linecap="round" stroke-linejoin="round"><path d="M18 8a6 6 0 0 0-12 0c0 7-3 9-3 9h18s-3-2-3-9"/><path d="M13.7 21a2 2 0 0 1-3.4 0"/></svg></span>'
    +'<div class="fbtoast-tx"><b>'+n+(n===1?' neues Feedback':' neue Feedbacks')+'</b><div class="fbtoast-sub">Es gibt offene Rückmeldungen.</div></div>'
    +'<button type="button" class="fbtoast-go">Ansehen</button><button type="button" class="fbtoast-x" aria-label="schliessen">&times;</button>';
  document.body.appendChild(t);
  requestAnimationFrame(function(){t.classList.add('show');});
  function close(){t.classList.remove('show');setTimeout(function(){if(t.parentNode)t.parentNode.removeChild(t);},250);}
  t.querySelector('.fbtoast-go').addEventListener('click',function(){close();var fp=document.getElementById('fbpanel');if(!fp||fp.hidden)toggleFb();});
  t.querySelector('.fbtoast-x').addEventListener('click',close);
  setTimeout(close,10000);
}
function fbInit(){
  var op=document.getElementById('fbopen'); if(op)op.addEventListener('change',renderFeedback);
  document.getElementById('fbbtn').addEventListener('click',toggleFb);
  fbFetch().then(function(rows){FEEDBACK=rows||[];fbBadge();
    var open=FEEDBACK.filter(function(f){return !f.done;});
    if(open.length)showFbToast(open.length);
  });
}
const statusEl=document.getElementById('astatus'),saveBtn=document.getElementById('asave'),sel=document.getElementById('sportsel'),langSel=document.getElementById('langsel');
// Basiswerte pro Sprache (deutscher Quelltext bzw. dessen Uebersetzung; wird
// durch geladene Cloud-Overrides ersetzt) + ungespeicherte Eingaben pro Sprache
const base={}; ALANGS.forEach(function(l){base[l]=Object.assign({},ORIGS[l]);});
const edits={de:{},fr:{},it:{},en:{}};
// Review-Zustand: gegen welchen deutschen Text wurde eine Uebersetzung zuletzt geprueft.
// Gespeichert wird der deutsche TEXT (Baseline), damit der Hinweis zeigen kann, was sich
// geaendert hat. cid ohne Suffix; pro Sprache. Persistiert als "rev|<cid>|<lang>"-Zeilen.
const reviewed={fr:{},it:{},en:{}};
function curDe(cid){return edits.de[cid]!==undefined?edits.de[cid]:(base.de[cid]||'');}
function reviewedDe(l,cid){return (reviewed[l]&&reviewed[l][cid]!==undefined)?reviewed[l][cid]:(base.de[cid]||'');}
function _nolnk(s){
  // Link-Zeilen "[Text](URL)" fuer Vergleiche ausblenden - aeltere Pruef-Staende
  // in der Datenbank kennen die angehaengten Link-Zeilen noch nicht.
  return String(s||'').split('\n').filter(function(l){
    return !/^\[[^\]]+\]\(https?:\/\/[^\s)]+\)$/.test(l.trim());
  }).join('\n').replace(/\n{3,}/g,'\n\n').trim();
}
function isStale(l,cid){
  if(l==='de')return false;
  var de=curDe(cid); if(!de)return false;
  return _nolnk(reviewedDe(l,cid))!==_nolnk(de);
}
function updateReview(){
  var show=(LNG!=='de');
  app.querySelectorAll('.cedit[data-cid]').forEach(function(ta){
    var st=show&&isStale(LNG,ta.dataset.cid);
    ta.classList.toggle('needs-review',st);
    if(ta.__revflag)ta.__revflag.hidden=!st;
    if(ta.__aisugg)ta.__aisugg.hidden=!st;
  });
  if(typeof pendBadge==='function')pendBadge();
}
// KI-Uebersetzungsvorschlag: neuen deutschen Text (samt Glossar + bisheriger
// Uebersetzung als Referenz) an die Netlify-Funktion schicken; das Resultat
// landet als ungespeicherte Aenderung im Feld und kann angepasst werden.
function aiSuggest(ta,btn){
  if(LNG==='de')return;
  var cid=ta.dataset.cid;
  var deNew=curDe(cid);
  if(!deNew){statusEl.textContent='Kein deutscher Text vorhanden.';return;}
  var gl=[];
  try{
    var low=deNew.toLowerCase();
    GLOSS.forEach(function(g){
      if(g.de&&g[LNG]&&low.indexOf(g.de.toLowerCase())>=0)gl.push({de:g.de,tr:g[LNG]});
    });
  }catch(_){}
  var dot=btn.querySelector('.revdot');
  dot.textContent='…';btn.disabled=true;statusEl.textContent='Hole Übersetzungsvorschlag …';
  fetch('/.netlify/functions/chat',{method:'POST',headers:{'Content-Type':'application/json'},
    body:JSON.stringify({mode:'translate',target:LNG,de_new:deNew,key:window.__admkey||'',
      de_old:reviewedDe(LNG,cid),current:curVal(cid),glossary:gl.slice(0,60)})})
   .then(function(r){return r.json().catch(function(){return {};}).then(function(d){
      if(!r.ok)throw new Error((d&&d.message)||('HTTP '+r.status));return d;});})
   .then(function(d){
      var t=(d.answer||'').trim();
      if(!t)throw new Error('leerer Vorschlag');
      ta.value=t;
      ta.dispatchEvent(new Event('input',{bubbles:true}));
      autosize(ta);ta.focus();
      statusEl.textContent='KI-Vorschlag eingesetzt – bitte prüfen/anpassen, dann «Speichern». («Rückgängig» stellt den alten Text wieder her.)';
   })
   .catch(function(e){
      statusEl.textContent='KI-Vorschlag nicht verfügbar: '+e.message
        +(location.protocol==='file:'?' – funktioniert nur auf der veröffentlichten Admin-Seite.':'');
   })
   .then(function(){dot.textContent='Ü';btn.disabled=false;});
}
function markReviewed(cid){
  if(LNG==='de')return;
  var t=curDe(cid);
  reviewed[LNG]=reviewed[LNG]||{}; reviewed[LNG][cid]=t;
  revTipHide(); updateReview();
  if(SUPA_URL&&SUPA_KEY){
    admWrite([{cid:'rev|'+cid+'|'+LNG,txt:t}]).catch(function(){});
  }
}
// Wort-Diff (LCS) -> markiert Ergaenzungen/Aenderungen im neuen Text
function _tok(s){return String(s==null?'':s).split(/(\s+)/);}
function wordDiff(oldS,newS){
  var a=_tok(oldS),b=_tok(newS),n=a.length,m=b.length;
  var dp=[];for(var i=0;i<=n;i++){dp[i]=new Array(m+1).fill(0);}
  for(var i=n-1;i>=0;i--)for(var j=m-1;j>=0;j--)dp[i][j]=a[i]===b[j]?dp[i+1][j+1]+1:Math.max(dp[i+1][j],dp[i][j+1]);
  var oh='',nh='',i2=0,j2=0;
  function esc2(s){return s.replace(/[&<>]/g,function(c){return {'&':'&amp;','<':'&lt;','>':'&gt;'}[c];});}
  while(i2<n&&j2<m){
    if(a[i2]===b[j2]){oh+=esc2(a[i2]);nh+=esc2(b[j2]);i2++;j2++;}
    else if(dp[i2+1][j2]>=dp[i2][j2+1]){oh+='<del>'+esc2(a[i2])+'</del>';i2++;}
    else{nh+='<ins>'+esc2(b[j2])+'</ins>';j2++;}
  }
  while(i2<n){oh+='<del>'+esc2(a[i2])+'</del>';i2++;}
  while(j2<m){nh+='<ins>'+esc2(b[j2])+'</ins>';j2++;}
  return {oldHtml:oh,newHtml:nh};
}
var _revTip=null;
function _revTipEl(){if(!_revTip){_revTip=document.createElement('div');_revTip.className='revtip';document.body.appendChild(_revTip);}return _revTip;}
function revTipShow(b){
  var cid=b.__cid,l=LNG;
  var oldDe=reviewedDe(l,cid),newDe=curDe(cid);
  var d=wordDiff(oldDe,newDe);
  var t=_revTipEl();
  t.innerHTML='<b>Im Deutschen wurde dieser Inhalt geändert – bitte Übersetzung prüfen.</b>'
    +'<div class="rt-sec"><span class="rt-lb">Deutsch jetzt</span><div class="rt-tx">'+(d.newHtml||'—')+'</div></div>'
    +(oldDe&&oldDe!==newDe?'<div class="rt-sec"><span class="rt-lb">Deutsch vorher</span><div class="rt-tx rt-old">'+(d.oldHtml||'—')+'</div></div>':'')
    +'<div class="rt-hint">Klick auf das Zeichen = ohne Änderung als geprüft markieren.</div>';
  t.style.display='block';
  var r=b.getBoundingClientRect(),tw=t.offsetWidth,th=t.offsetHeight;
  var left=r.right-tw;if(left<8)left=8;if(left+tw>window.innerWidth-8)left=window.innerWidth-8-tw;
  var top=r.bottom+7;if(top+th>window.innerHeight-8)top=r.top-th-7;if(top<8)top=8;
  t.style.left=left+'px';t.style.top=top+'px';
}
function revTipHide(){if(_revTip)_revTip.style.display='none';}
function curVal(cid){return edits[LNG][cid]!==undefined?edits[LNG][cid]:(base[LNG][cid]||'');}
function refreshValues(){
  app.querySelectorAll('.cedit[data-cid]').forEach(function(ta){
    ta.value=curVal(ta.dataset.cid);
  });
  const vis=app.querySelector('section.sport:not([hidden])');
  if(vis)vis.querySelectorAll('.cedit').forEach(autosize);
}
function autosize(ta){ta.style.height='auto';ta.style.height=(ta.scrollHeight+2)+'px';}
// Spruch des Tages (nach Kalendertag rotierend)
var FTEM_QUOTES=[
 {t:"Erfolg ist die Summe kleiner Anstrengungen, Tag für Tag wiederholt.",b:""},
 {t:"Wer aufhört besser zu werden, hat aufgehört gut zu sein.",b:""},
 {t:"Fällst du siebenmal, steh achtmal auf.",b:"Japanisches Sprichwort"},
 {t:"Der Weg ist das Ziel.",b:"Konfuzius"},
 {t:"Was du heute trainierst, bist du morgen.",b:""},
 {t:"Die härtesten Trainings machen die leichtesten Wettkämpfe.",b:""},
 {t:"Jeder Champion war einmal ein Anfänger, der nicht aufgegeben hat.",b:""},
 {t:"Kleine Fortschritte sind auch Fortschritte.",b:""},
 {t:"Talent eröffnet die Tür – Disziplin geht hindurch.",b:""},
 {t:"Nicht die Stärke entscheidet, sondern die Ausdauer.",b:""},
 {t:"Form ist vergänglich, Klasse bleibt bestehen.",b:""},
 {t:"Motivation bringt dich in Gang, Gewohnheit hält dich am Laufen.",b:""},
 {t:"Der beste Athlet ist der, der mit dem Gestern nie zufrieden ist.",b:""},
 {t:"Gib niemals auf, denn genau hier und jetzt beginnt der Wandel.",b:""},
 {t:"Ein Ziel ohne Plan ist nur ein Wunsch.",b:""},
 {t:"Aus jedem Sturz im Schnee wächst die nächste sichere Kurve.",b:""},
 {t:"Vertraue dem Prozess – grosse Wege beginnen mit kleinen Schritten.",b:""},
 {t:"Wer die Grundlagen liebt, meistert das Schwere.",b:""}
];
(function(){
  var el=document.getElementById('gqtext'); if(!el)return;
  var now=new Date();
  var doy=Math.floor((now-new Date(now.getFullYear(),0,0))/864e5);
  var q=FTEM_QUOTES[doy%FTEM_QUOTES.length];
  el.textContent='«'+q.t+'»';
  if(q.b){var by=document.createElement('span');by.className='gqby';by.textContent='— '+q.b;el.appendChild(by);}
})();
document.getElementById('gateform').addEventListener('submit',function(e){
  e.preventDefault();
  if(document.getElementById('gatepw').value===PW){window.__admkey=document.getElementById('gatepw').value;gate.style.display='none';app.hidden=false;init();}
  else document.getElementById('gateerr').textContent='Falsches Passwort.';
});
function showSport(id){
  app.querySelectorAll('section.sport').forEach(function(s){s.hidden=s.dataset.sport!==id;});
  app.querySelectorAll('section.sport[data-sport="'+id+'"] .cedit').forEach(autosize);
  window.scrollTo(0,0);
}
function changed(){
  // Alle ungespeicherten Aenderungen ueber ALLE Sprachen (fuer Speichern/Zaehler).
  // Deutsche Overrides ohne Suffix, andere Sprachen mit "|fr"/"|it"/"|en".
  const out=[];
  ALANGS.forEach(function(l){
    Object.keys(edits[l]).forEach(function(cid){
      if((base[l][cid]||'')!==edits[l][cid])out.push({cid:(l==='de'?cid:cid+'|'+l),txt:edits[l][cid]});
    });
  });
  return out;
}
function changedTas(){
  // Nur Felder der AKTUELL angezeigten Sprache (fuer die Sprung-Navigation)
  return Array.prototype.filter.call(app.querySelectorAll('.cedit[data-cid]'),function(ta){
    const cid=ta.dataset.cid;
    return edits[LNG][cid]!==undefined&&(base[LNG][cid]||'')!==edits[LNG][cid];
  });
}
let chgIdx=-1;
const chgNav=document.getElementById('chgnav'),chgPos=document.getElementById('chgpos');
function updateCount(){
  // Markierung mit dem echten Zustand synchronisieren (aktuelle Sprache)
  app.querySelectorAll('.cedit[data-cid]').forEach(function(ta){
    const cid=ta.dataset.cid;
    ta.classList.toggle('changed',edits[LNG][cid]!==undefined&&(base[LNG][cid]||'')!==edits[LNG][cid]);
  });
  const n=changed().length;saveBtn.disabled=n===0;
  // Aufschluesselung pro Sprache, falls Aenderungen in mehreren Sprachen offen sind
  const parts=[];
  ALANGS.forEach(function(l){
    let c=0;Object.keys(edits[l]).forEach(function(cid){if((base[l][cid]||'')!==edits[l][cid])c++;});
    if(c)parts.push(ALABEL[l]+' '+c);
  });
  statusEl.textContent=n?(n+' ungespeichert'+(parts.length>1?' ('+parts.join(' · ')+')':'')):'Alles gespeichert';
  chgNav.hidden=changedTas().length===0;
  const tas=changedTas();
  if(chgIdx>=tas.length)chgIdx=tas.length-1;
  chgPos.textContent=tas.length?((chgIdx>=0?(chgIdx+1):'–')+' / '+tas.length):'';
  updateReview();
}
function gotoChg(step){
  const tas=changedTas();if(!tas.length)return;
  chgIdx=(chgIdx+step+tas.length*99)%tas.length;
  const ta=tas[chgIdx];
  // Sportart der Aenderung einblenden (cid beginnt mit "<sportid>|...")
  const sec=ta.closest('section.sport');
  if(sec&&sec.hidden){sel.value=sec.dataset.sport;showSport(sec.dataset.sport);}
  // Thema der Aenderung aufklappen (Themen starten eingeklappt)
  const dth=ta.closest('details.theme');
  if(dth&&!dth.open){dth.open=true;dth.querySelectorAll('.cedit').forEach(autosize);}
  app.querySelectorAll('.cedit.curchg').forEach(function(t){t.classList.remove('curchg');});
  ta.classList.add('curchg');
  ta.scrollIntoView({block:'center',behavior:'smooth'});
  chgPos.textContent=(chgIdx+1)+' / '+tas.length;
}
function undoCur(){
  const tas=changedTas();if(!tas.length)return;
  if(chgIdx<0||chgIdx>=tas.length)chgIdx=0;
  const ta=tas[chgIdx];
  delete edits[LNG][ta.dataset.cid];
  ta.value=base[LNG][ta.dataset.cid]||'';
  ta.classList.remove('changed','curchg');
  autosize(ta);
  updateCount();
  // zur naechsten verbleibenden Aenderung springen
  if(changedTas().length){chgIdx=chgIdx%changedTas().length;gotoChg(0);}else{chgIdx=-1;}
}
function init(){
  sel.addEventListener('change',function(){showSport(sel.value);});
  // Beim Aufklappen eines Themas die Textfelder korrekt dimensionieren
  app.addEventListener('toggle',function(e){
    const d=e.target;
    if(d&&d.matches&&d.matches('details.theme')&&d.open)d.querySelectorAll('.cedit').forEach(autosize);
  },true);
  app.querySelectorAll('.cedit[data-cid]').forEach(setupTa);
  layInit();
  langSel.addEventListener('change',function(){
    LNG=langSel.value;chgIdx=-1;
    refreshValues();updateCount();
  });
  saveBtn.addEventListener('click',save);
  document.getElementById('chgprev').addEventListener('click',function(){gotoChg(-1);});
  document.getElementById('chgnext').addEventListener('click',function(){gotoChg(1);});
  document.getElementById('chgundo').addEventListener('click',undoCur);
  document.getElementById('glossbtn').addEventListener('click',toggleGloss);
  document.getElementById('pendbtn').addEventListener('click',togglePend);
  document.getElementById('statbtn').addEventListener('click',toggleStats);
  fbInit();
  if(SUPA_URL&&SUPA_KEY){
    ovAll('&cid=not.like.chatq%7C*')
      .then(function(rows){
        (rows||[]).forEach(function(x){
          if(x.cid.indexOf('gloss|')===0)return;
          if(x.cid.indexOf('lay|')===0){LAYS[x.cid.slice(4)]=x.txt;return;}
          var mr=x.cid.match(/^rev\|(.*)\|(fr|it|en)$/);
          if(mr){reviewed[mr[2]][mr[1]]=x.txt;return;}
          const m2=x.cid.match(/^(.*)\|(fr|it|en)$/);
          if(m2){base[m2[2]][m2[1]]=x.txt;}else{base.de[x.cid]=x.txt;}
        });
        layApplyAll();
        refreshValues();
        showSport(sel.value);updateCount();
      }).catch(function(){});
  }else{
    document.getElementById('note').textContent='Hinweis: Cloud-Speicher (Supabase) ist noch nicht eingerichtet – Änderungen können bearbeitet und als Datei heruntergeladen, aber noch nicht direkt live gespeichert werden. Siehe SETUP-ADMIN.md.';
    saveBtn.textContent='Herunterladen';
  }
  showSport(sel.value||(sel.options[0]&&sel.options[0].value));
  updateCount();
}
function setupTa(ta){
    // Wrapper + Prüf-Markierung (Info bei geänderter deutscher Quelle)
    var w=document.createElement('div'); w.className='cedit-wrap';
    ta.parentNode.insertBefore(w,ta); w.appendChild(ta);
    var b=document.createElement('button'); b.type='button'; b.className='revflag'; b.hidden=true;
    b.setAttribute('aria-label','Übersetzung prüfen');
    b.innerHTML='<span class="revdot">!</span>';
    b.__cid=ta.dataset.cid;
    b.addEventListener('click',function(e){e.preventDefault();markReviewed(ta.dataset.cid);});
    b.addEventListener('mouseenter',function(){revTipShow(b);});
    b.addEventListener('mouseleave',revTipHide);
    b.addEventListener('focus',function(){revTipShow(b);});
    b.addEventListener('blur',revTipHide);
    w.appendChild(b); ta.__revflag=b;
    // Zweiter Knopf: KI-Uebersetzungsvorschlag (nur bei "Uebersetzung pruefen" sichtbar)
    var tb=document.createElement('button'); tb.type='button'; tb.className='revflag aisugg'; tb.hidden=true;
    tb.setAttribute('aria-label','KI-Vorschlag für die Übersetzung');
    tb.title='KI-Vorschlag: neuen deutschen Text automatisch übersetzen (Glossar wird berücksichtigt)';
    tb.innerHTML='<span class="revdot ai">Ü</span>';
    tb.addEventListener('click',function(e){e.preventDefault();aiSuggest(ta,tb);});
    w.appendChild(tb); ta.__aisugg=tb;
    ta.addEventListener('input',function(){
      autosize(ta);
      const cid=ta.dataset.cid;
      if(ta.value===(base[LNG][cid]||''))delete edits[LNG][cid];else edits[LNG][cid]=ta.value;
      updateCount();
    });
}
// ---- Spalten trennen / verbinden (Layout-Override "lay|<rid>", siehe layApply) ----
// Wirkt sofort live (eigener Speichervorgang, kein Push noetig). Neue Teil-Zellen
// starten mit dem Text der bisherigen Zelle in allen 4 Sprachen (inkl. Pruefstand),
// beim Verbinden gilt der Text der linken Zelle.
const LAYS={}, LAY0={};
const LAY_STN=['F1','F2','F3','T1','T2','T3','T4','E1','E2','M'];
var _layMenu=null;
function layRows(){return app.querySelectorAll('.r[data-rid]');}
function layName(i){return LAY_STN[i]||String(i);}
function layRange(a,b){return a===b?layName(a):layName(a)+'–'+layName(b);}
function layInit(){
  layRows().forEach(function(row){
    if(!(row.dataset.rid in LAY0))LAY0[row.dataset.rid]=JSON.stringify(layOf(row));
    layBars(row);
  });
  document.addEventListener('click',function(e){
    if(_layMenu&&!_layMenu.contains(e.target)&&!(e.target.classList&&e.target.classList.contains('adm-cb')))layMenuClose();
  });
  // Beim Scrollen schliessen - aber nur, wenn sich der Knopf wirklich verschoben hat
  window.addEventListener('scroll',function(){
    if(_layMenu&&_layMenu.__btn&&Math.abs(_layMenu.__btn.getBoundingClientRect().top-_layMenu.__top)>30)layMenuClose();
  },true);
}
function layMk(src,key){
  var row=src.closest('.r'),rid=row.dataset.rid;
  var c=document.createElement('div');c.className='c cell';
  var w=document.createElement('div');w.className='cwrap';
  var ta=document.createElement('textarea');ta.className='cedit';ta.dataset.cid=rid+'|'+key;
  w.appendChild(ta);c.appendChild(w);setupTa(ta);
  return c;
}
function layApplyAll(){
  Object.keys(LAYS).forEach(function(rid){
    var lay=layParse(LAYS[rid]);if(!lay)return;
    layRows().forEach(function(row){if(row.dataset.rid===rid&&layApply(row,lay,layMk))layBars(row);});
  });
}
function layBars(row){
  var cells=layCells(row);
  cells.forEach(function(c,i){
    var old=c.querySelector(':scope > .adm-cbar');if(old)old.remove();
    var a=+c.dataset.from,b=+c.dataset.to;
    var bar=document.createElement('div');bar.className='adm-cbar';
    if(b>a){
      var bt=document.createElement('button');bt.type='button';bt.className='adm-cb';
      bt.textContent='Trennen';bt.title='Zelle '+layRange(a,b)+' in zwei Spalten trennen';
      bt.addEventListener('click',function(e){e.preventDefault();layMenu(c,bt);});
      bar.appendChild(bt);
    }
    if(i<cells.length-1){
      var n=cells[i+1],bj=document.createElement('button');bj.type='button';bj.className='adm-cb';
      bj.textContent='Verbinden →';bj.title='Mit der Zelle rechts ('+layRange(+n.dataset.from,+n.dataset.to)+') zu einer Zelle '+layRange(a,+n.dataset.to)+' verbinden';
      bj.addEventListener('click',function(e){e.preventDefault();layMenuClose();layJoin(c,n);});
      bar.appendChild(bj);
    }
    if(bar.children.length)c.insertBefore(bar,c.firstChild);
  });
}
function layMenuClose(){if(_layMenu){_layMenu.remove();_layMenu=null;}}
function layMenu(c,btn){
  layMenuClose();
  var a=+c.dataset.from,b=+c.dataset.to;
  var m=document.createElement('div');m.className='adm-cmenu';
  m.innerHTML='<div class="adm-cmh">Wo trennen?</div>';
  for(var at=a+1;at<=b;at++){(function(at){
    var o=document.createElement('button');o.type='button';o.className='adm-cmo';
    o.innerHTML='<b>'+layRange(a,at-1)+'</b> <span>|</span> <b>'+layRange(at,b)+'</b>';
    o.addEventListener('click',function(e){e.preventDefault();layMenuClose();laySplit(c,at);});
    m.appendChild(o);})(at);}
  var x=document.createElement('button');x.type='button';x.className='adm-cmx';x.textContent='Abbrechen';
  x.addEventListener('click',function(e){e.preventDefault();layMenuClose();});
  m.appendChild(x);
  document.body.appendChild(m);_layMenu=m;
  var r=btn.getBoundingClientRect();m.__btn=btn;m.__top=r.top;
  var mw=m.offsetWidth,mh=m.offsetHeight;
  var left=Math.min(Math.max(8,r.right-mw),window.innerWidth-mw-8),top=r.bottom+5;
  if(top+mh>window.innerHeight-8)top=Math.max(8,r.top-mh-5);
  m.style.left=left+'px';m.style.top=top+'px';
}
function layBlocked(){
  if(!SUPA_URL||!SUPA_KEY){statusEl.textContent='Spalten trennen/verbinden braucht den Cloud-Speicher (Supabase).';return true;}
  if(changed().length){statusEl.textContent='Bitte zuerst die offenen Änderungen speichern (oder rückgängig machen) – danach Spalten trennen/verbinden.';return true;}
  return false;
}
function layKey(at){return 's'+at+'-'+Date.now().toString(36).slice(-5);}
function laySplit(c,at){
  if(layBlocked())return;
  var row=c.closest('.r'),rid=row.dataset.rid,k=c.dataset.k,src=c.dataset.src||k;
  var a=+c.dataset.from,b=+c.dataset.to;
  var nk=layKey(at),scid=rid+'|'+k,ncid=rid+'|'+nk;
  var lay=[];
  layOf(row).forEach(function(e){
    if(e[2]!==k){lay.push(e);return;}
    var l=[e[0],at-1,k];if(e[3])l.push(e[3]);lay.push(l);
    lay.push([at,e[1],nk,src]);
  });
  var rows=[{cid:'lay|'+rid,txt:JSON.stringify(lay)}];
  ALANGS.forEach(function(l){var v=base[l][scid];if(v!=null&&v!=='')rows.push({cid:l==='de'?ncid:ncid+'|'+l,txt:v});});
  ['fr','it','en'].forEach(function(l){if(reviewed[l]&&reviewed[l][scid]!==undefined)rows.push({cid:'rev|'+ncid+'|'+l,txt:reviewed[l][scid]});});
  layCommit(row,lay,rows,[],'Zelle getrennt: '+layRange(a,at-1)+' | '+layRange(at,b)+' – beide Teile haben den bisherigen Text und sind jetzt live.');
}
function layJoin(c,n){
  if(layBlocked())return;
  var row=c.closest('.r'),rid=row.dataset.rid,k=c.dataset.k,nk=n.dataset.k;
  var a=+c.dataset.from,b=+n.dataset.to;
  var lt=(base.de[rid+'|'+k]||'').trim(),rt=(base.de[rid+'|'+nk]||'').trim();
  if(rt&&rt!==lt&&!window.confirm('Zellen '+layRange(a,+c.dataset.to)+' und '+layRange(+n.dataset.from,b)+' verbinden?\n\n'
      +'Die verbundene Zelle '+layRange(a,b)+' übernimmt den Text der LINKEN Zelle. Der Text der rechten Zelle wird gelöscht:\n\n«'
      +(rt.length>220?rt.slice(0,220)+'…':rt)+'»'))return;
  var lay=[];
  layOf(row).forEach(function(e){
    if(e[2]===nk)return;
    if(e[2]===k){var l=[e[0],b,k];if(e[3])l.push(e[3]);lay.push(l);}else lay.push(e);
  });
  var rc=rid+'|'+nk,del=[rc];
  ['fr','it','en'].forEach(function(l){del.push(rc+'|'+l);del.push('rev|'+rc+'|'+l);});
  var rows=[];
  if(JSON.stringify(lay)===LAY0[rid])del.push('lay|'+rid);   // wieder wie im Original
  else rows.push({cid:'lay|'+rid,txt:JSON.stringify(lay)});
  layCommit(row,lay,rows,del,'Zellen verbunden: '+layRange(a,b)+' – jetzt live.');
}
function layCommit(row,lay,rows,del,msg){
  statusEl.textContent='Speichere Spalten …';
  admWrite(rows,del).then(function(r){
    if(!r.ok)throw new Error('HTTP '+r.status);
    del.forEach(function(cid){
      if(cid.indexOf('lay|')===0){delete LAYS[cid.slice(4)];return;}
      var m=cid.match(/^rev\|(.*)\|(fr|it|en)$/);
      if(m){if(reviewed[m[2]])delete reviewed[m[2]][m[1]];return;}
      var m2=cid.match(/^(.*)\|(fr|it|en)$/),l=m2?m2[2]:'de',c=m2?m2[1]:cid;
      if(ORIGS[l][c]!==undefined)base[l][c]=ORIGS[l][c];else delete base[l][c];
    });
    rows.forEach(function(x){
      if(x.cid.indexOf('lay|')===0){LAYS[x.cid.slice(4)]=x.txt;return;}
      var m=x.cid.match(/^rev\|(.*)\|(fr|it|en)$/);
      if(m){reviewed[m[2]][m[1]]=x.txt;return;}
      var m2=x.cid.match(/^(.*)\|(fr|it|en)$/);
      if(m2)base[m2[2]][m2[1]]=x.txt;else base.de[x.cid]=x.txt;
    });
    layApply(row,lay,layMk);layBars(row);
    refreshValues();updateCount();
    statusEl.textContent=msg;
  }).catch(function(e){statusEl.textContent='Fehler beim Speichern der Spalten: '+e.message;});
}
// ---- Live-Vorschau + ausklappbare Formatierungshilfe an der fokussierten Zelle ----
var _prevBox=null,_prevTa=null,_fmtBox=null,_fmtT=null;
function fmtBox(){
  if(_fmtBox)return _fmtBox;
  function row(k,v){return '<span class="k">'+k+'</span><span>'+v+'</span>';}
  _fmtBox=document.createElement('details');_fmtBox.className='cfmt';
  _fmtBox.innerHTML='<summary>Formatierungshilfe</summary>';
  // Das aufgeklappte Panel haengt am <body> (position:fixed funktioniert nicht
  // zuverlaessig innerhalb transformierter Container) und schwebt NEBEN der Zelle.
  _fmtT=document.createElement('div');_fmtT.className='cfmt-t';
  _fmtT.innerHTML=row('Leerzeile','neuer Abschnitt')
    +row('Titel:','Überschrift, Text auf den Zeilen darunter (Trennstrich ab dem 2. Abschnitt automatisch)')
    +row('Kurze Zeile','ohne Satzzeichen, max. 6 Wörter, gross beginnend = Überschrift für die Zeilen darunter')
    +row('Ziele: Wert','Überschrift «Ziele», Wert darunter (mehrere solche Zeilen = je Titel + Wert)')
    +row('• Text oder - Text','Aufzählung (Bindestrich mit Leerzeichen)')
    +row('Satz. Satz.','mehrere Sätze oder Komma-Aufzählung in einer Zeile = automatisch Stichpunkte')
    +row('---','Trennstrich (eigene Zeile)')
    +row('[[SC 1]] Text','Badge-Etikett')
    +row('SC 1: … / LT: … / LT 2: …','Skills-Check- bzw. Leistungstest-Badge (LT blau)')
    +row('((Sommer))','Zonen-Chip, Inhalt auf den Zeilen darunter')
    +row('On Snow: / Off Snow:','Zonen-Chip (in GROSSBUCHSTABEN = normale Überschrift)')
    +row('[Text](https://…)','eigene Zeile = Link-Knopf genau an dieser Stelle · im Satz = Link im Text')
    +row('*Text …','Geschlechter-Kasten (mit Stichwort Mädchen/Jungen/Adoleszenz)');
  document.body.appendChild(_fmtT);
  _fmtBox.addEventListener('toggle',function(){
    _fmtT.classList.toggle('on',_fmtBox.open);
    placeFmt();
  });
  window.addEventListener('scroll',function(){if(_fmtBox.open)placeFmt();},true);
  window.addEventListener('resize',function(){if(_fmtBox.open)placeFmt();});
  return _fmtBox;
}
function placeFmt(){
  // Panel neben der Zelle platzieren: rechts, wenn Platz - sonst links,
  // bei Feldern ueber die volle Breite rechtsbuendig im Fenster
  if(!_fmtBox||!_fmtBox.open||!_fmtT)return;
  var w=_fmtBox.parentElement;if(!w)return;
  // Breite ohne Scrollleiste (clientWidth), sonst ragt das Panel rechts hinaus
  var r=w.getBoundingClientRect(),VW=document.documentElement.clientWidth||window.innerWidth,PW=Math.min(340,VW-16);
  var x=r.right+10;
  if(x+PW>VW-8)x=r.left-PW-10;
  if(x<8||x+PW>VW-8)x=VW-PW-8;
  if(x<8)x=8;
  _fmtT.style.left=Math.round(x)+'px';
  _fmtT.style.top=Math.round(Math.max(8,Math.min(r.top,window.innerHeight-Math.min(_fmtT.offsetHeight||300,window.innerHeight*0.72)-12)))+'px';
}
function renderPrev(ta){
  if(!_prevBox){
    _prevBox=document.createElement('div');_prevBox.className='cprev';
    _prevBox.innerHTML='<div class="cprev-h">Vorschau<small>nicht bearbeitbar – Klick springt ins Eingabefeld</small></div>'
      +'<div class="cprev-cell"><div class="cwrap"><div class="ctext"></div></div></div>';
    _prevBox.title='Das ist nur die Vorschau – bearbeitet wird im weissen Feld. Klick springt dorthin.';
    // Versehentlicher Klick in die Vorschau: zurueck ins Eingabefeld springen
    _prevBox.addEventListener('mousedown',function(e){
      if(_prevTa){e.preventDefault();_prevTa.focus();}
    });
  }
  var w=ta.closest('.cedit-wrap')||ta.parentElement;
  if(_prevBox.parentElement!==w){w.appendChild(fmtBox());w.appendChild(_prevBox);placeFmt();}
  _prevBox.querySelector('.ctext').innerHTML=structCell(ta.value);
  _prevTa=ta;
}
app.addEventListener('focusin',function(e){
  var t=e.target;
  if(t&&t.classList&&t.classList.contains('cedit'))renderPrev(t);
});
app.addEventListener('input',function(e){if(_prevTa&&e.target===_prevTa)renderPrev(_prevTa);});
function save(){
  const ch=changed();if(!ch.length)return;
  // Review-Zeilen bestimmen: geänderte Übersetzungen = geprüft ggü. aktuellem Deutsch;
  // geändertes Deutsch = alte Fassung als Prüf-Baseline einfrieren (nur wo noch keine da ist),
  // damit die Übersetzungen als "zu prüfen" markiert werden.
  var revMap={};
  ch.forEach(function(x){var mt=x.cid.match(/^(.*)\|(fr|it|en)$/);if(mt){revMap['rev|'+mt[1]+'|'+mt[2]]=curDe(mt[1]);}});
  ch.forEach(function(x){
    if(/\|(fr|it|en)$/.test(x.cid))return;
    var oldde=base.de[x.cid]||'';
    ['fr','it','en'].forEach(function(l){
      var rc='rev|'+x.cid+'|'+l;
      if(revMap[rc]!==undefined)return;
      if(reviewed[l]&&reviewed[l][x.cid]!==undefined)return;
      revMap[rc]=oldde;
    });
  });
  var revs=Object.keys(revMap).map(function(k){return {cid:k,txt:revMap[k]};});
  const payload=ch.concat(revs);
  if(!SUPA_URL||!SUPA_KEY){
    const blob=new Blob([JSON.stringify(ch,null,2)],{type:'application/json'});
    const a=document.createElement('a');a.href=URL.createObjectURL(blob);a.download='ftem-aenderungen.json';a.click();return;
  }
  saveBtn.disabled=true;statusEl.textContent='Speichere …';
  admWrite(payload)
   .then(function(r){if(!r.ok)throw new Error('HTTP '+r.status);
     ch.forEach(function(x){
       const m2=x.cid.match(/^(.*)\|(fr|it|en)$/);
       if(m2){base[m2[2]][m2[1]]=x.txt;}else{base.de[x.cid]=x.txt;}
     });
     revs.forEach(function(rv){var m=rv.cid.match(/^rev\|(.*)\|(fr|it|en)$/);if(m){reviewed[m[2]]=reviewed[m[2]]||{};reviewed[m[2]][m[1]]=rv.txt;}});
     ALANGS.forEach(function(l){edits[l]={};});
     app.querySelectorAll('.cedit.changed').forEach(function(t){t.classList.remove('changed');});
     updateReview();
     try{sessionStorage.removeItem('ftem-ovr');}catch(_){}   // "Zur Seite" zeigt sofort den neuen Stand
     statusEl.textContent='Gespeichert ✓ – Änderungen sind jetzt live (offene Seiten: nach max. 1 Min. neu laden).';saveBtn.disabled=true;
   }).catch(function(err){statusEl.textContent='Fehler beim Speichern: '+err.message;saveBtn.disabled=false;});
}
</script></body></html>'''

# --- Startseiten-Inhalte im Admin -------------------------------------------
# Gleiche Mechanik wie der Athlet:innen-Weg: nur TEXTE sind editierbar (textarea
# mit data-cid), die Struktur (Abschnitte, Links, Reihenfolge) bleibt fix.
PH_STAGES_ADM = {"f": ["F1","F2","F3"], "t": ["T1","T2","T3","T4"], "e": ["E1","E2"], "m": ["M"]}

def _adm_field(label, cid, val, hint=""):
    return ('<div class="adm-field"><label>'+esc(label)
            + ('<i class="adm-hint">'+esc(hint)+'</i>' if hint else '')
            + '</label><textarea class="cedit" data-cid="'+esc(cid)+'">'+esc(val or "")+'</textarea></div>')

def home_edit_html(sport, d):
    """Editierbare Startseiten-Popups (Stufen-Überblick F/T/E/M) einer Sportart."""
    hm = (d or {}).get("home")
    if not hm:
        return ""
    info = FTEM_INFO["de"]
    out = ('<h2 class="grp" style="--gc:#1f8fa6">Startseite &ndash; Stufen-Überblick '
           '<span class="adm-tag">Popups der FTEM-Knöpfe</span></h2>')
    # Abschnitts-Titel: gelten fuer alle Stufen, darum nur EINMAL editierbar
    # (doppelte cids wuerden die Aenderungs-Anzeige durcheinanderbringen)
    tblocks = ""
    for si, sec in enumerate(hm.get("sections", [])):
        tblocks += _adm_field("Abschnitt "+str(si+1), "home|"+sport["id"]+"|"+str(si)+"|title", sec["title"])
    if tblocks:
        out += ('<details class="theme"><summary>'
                '<span class="ticon" style="color:#4a5563;background:rgba(74,85,99,.13)">✎</span>'
                '<span class="tt">Abschnitts-Titel <span class="adm-tag">gelten für alle Stufen F&ndash;M</span></span>'
                '<span class="tchev"></span></summary>'
                '<div class="adm-home">'+tblocks+'</div></details>')
    for k, (letter, pname, prng, pdesc) in zip(["f","t","e","m"], info["phases"]):
        intro = (hm.get("intro") or {}).get(k) or pdesc
        blocks = _adm_field("Titel der Stufe", "home|"+sport["id"]+"|"+k+"|ptitle", pname,
                            "Der Stufen-Bereich ("+prng+") bleibt automatisch stehen")
        blocks += _adm_field("Einleitung", "home|"+sport["id"]+"|"+k+"|intro", intro)
        _has_ts = any(t and not t.get("removed") and "trainingsstunden" in (t.get("title") or "").lower() for t in (d.get("themes") or []))
        for si, sec in enumerate(hm.get("sections", [])):
            cols = ""
            if _has_ts and "viel" in (sec.get("title") or "").lower():
                # automatisch aus "Trainingsstunden" (siehe autoWV) - hier nicht bearbeiten
                blocks += ('<div class="adm-sec"><div class="adm-sect">'+esc(sec["title"])+'</div>'
                           '<p class="glosnote">Wird automatisch aus dem Thema «Trainingsstunden» im Athlet:innen-Weg übernommen '
                           '(alle Sprachen). Änderungen bitte dort vornehmen.</p></div>')
                continue
            for ulbl, ust in home_units(hm, PH_STAGES_ADM[k]):
                st = ust[0]
                if st not in PH_STAGES_ADM[k]:
                    continue   # phasenuebergreifende Gruppe: nur einmal (bei ihrer ersten Stufe) editierbar
                cell = (sec.get("cells") or {}).get(st)
                if not cell or not (cell.get("v") or cell.get("l")):
                    continue
                cols += _adm_field(ulbl, "home|"+sport["id"]+"|"+str(si)+"|"+st, cell.get("v") or "")
            if cols:
                blocks += '<div class="adm-sec"><div class="adm-sect">'+esc(sec["title"])+'</div>'+cols+'</div>'
        out += ('<details class="theme"><summary>'
                '<span class="ticon" style="color:#4a5563;background:rgba(74,85,99,.13)">'+letter+'</span>'
                '<span class="tt">'+esc(pname)+' &middot; '+esc(prng)+'</span><span class="tchev"></span></summary>'
                '<div class="adm-home">'+blocks+'</div></details>')
    return out

def _shared_admin_section(datamap):
    """Zentrale Admin-Maske: jeder sportartuebergreifende Block genau EINMAL."""
    used = []
    for s in SPORTS:
        d = datamap.get(s["id"])
        for t in (d or {}).get("themes", []):
            if t.get("_sh") and t["_sh"] not in used:
                used.append(t["_sh"])
    if not used:
        return "", {}, {}
    stages = ["F1","F2","F3","T1","T2","T3","T4","E1","E2","M"]
    ages = {k: v for k, v in AGE.items() if v}
    sportname = {s["id"]: s["name"] for s in SPORTS}
    html = ('<section class="sport" data-sport="__shared" hidden><div class="wrap">'
            '<h2 class="grp" style="--gc:#1f8fa6">Sportartübergreifende Inhalte '
            '<span class="adm-tag">eine Änderung wirkt in allen aufgeführten Sportarten (alle Sprachen wie gewohnt)</span></h2>')
    orig = {}; origl = {}
    # Gleiche Themen zusammen gruppieren (alphabetisch, Varianten direkt untereinander)
    used.sort(key=lambda bid: (SHARED_BLOCKS[bid]["title"].lower(), SHARED_BLOCKS[bid].get("label", "")))
    _last_title = None
    for i, bid in enumerate(used):
        b = SHARED_BLOCKS[bid]
        if b["title"] != _last_title:
            # kleine Unterteilung zwischen den Themen-Bloecken
            html += '<div class="adm-shsep"><span>'+esc(b["title"])+'</span></div>'
            _last_title = b["title"]
        who = ", ".join(sportname.get(x, x) for x in b.get("sports", []))
        # Sportarten direkt im Titel ausschreiben (uebersichtlicher als Kurz-Label);
        # bei allen 10 genuegt "alle Sportarten"
        lbl = "alle Sportarten" if len(b.get("sports", [])) >= len(SPORTS) else " · ".join(
            sportname.get(x, x) for x in b.get("sports", []))
        t = {"title": b["title"], "group": b["group"], "rows": b["rows"], "_sh": bid,
             "_shlbl": lbl, "_shwho": who, "note": b.get("note") or ""}
        html += theme_html(t, i, stages, "shared-adm", "de", ages, edit=True, group=b["group"])
        orig["shared|"+bid+"|title"] = b["title"] or ""
        orig["shared|"+bid+"|note"] = b.get("note") or ""
        for ri, r in enumerate(b["rows"]):
            for si, seg in enumerate(merge_same_segs(r["segs"])):
                orig["shared|"+bid+"|"+str(ri)+"|"+str(si)] = seg.get("v") or ""
                if seg.get("l"): origl["shared|"+bid+"|"+str(ri)+"|"+str(si)] = seg["l"]
    return html + "</div></section>", orig, origl

def admin_html(datamap):
    secs = ""; opts = ""; orig = {}; origl = {}
    sh_html, sh_orig, sh_origl = _shared_admin_section(datamap)
    if sh_html:
        secs += sh_html
        opts += '<option value="__shared">★ Sportartübergreifend</option>'
        orig.update(sh_orig); origl.update(sh_origl)
    for s in SPORTS:
        d = datamap[s["id"]]
        if not d: continue
        secs += sport_section(s, d, "de", edit=True)
        opts += '<option value="'+esc(s["id"])+'">'+esc(tr(s["name"], "de"))+'</option>'
        for ti, t in enumerate(d["themes"]):
            if t.get("_sh") or t.get("removed"):
                continue  # zentral erfasst (siehe _shared_admin_section)
            orig[s["id"]+"|"+str(ti)+"|title"] = t["title"] or ""
            orig[s["id"]+"|"+str(ti)+"|note"] = t.get("note") or ""
            for ri, r in enumerate(t["rows"]):
                # WICHTIG: gleiche Nummerierung wie theme_html (zusammengefuehrte
                # Segmente) – sonst zeigen Zellen nach Verschmelzungen faelschlich
                # "ungespeichert" an (Index-Verschiebung).
                for si, seg in enumerate(merge_same_segs(r["segs"])):
                    orig[s["id"]+"|"+str(ti)+"|"+str(ri)+"|"+str(si)] = seg.get("v") or ""
                    if seg.get("l"): origl[s["id"]+"|"+str(ti)+"|"+str(ri)+"|"+str(si)] = seg["l"]
        # Startseiten-Popup-Inhalte dieser Sportart (Stufen-Überblick)
        hm = d.get("home")
        if hm:
            for k, (letter, pname, prng, pdesc) in zip(["f","t","e","m"], FTEM_INFO["de"]["phases"]):
                orig["home|"+s["id"]+"|"+k+"|ptitle"] = pname
                orig["home|"+s["id"]+"|"+k+"|intro"] = (hm.get("intro") or {}).get(k) or pdesc
            for si, sec in enumerate(hm.get("sections", [])):
                orig["home|"+s["id"]+"|"+str(si)+"|title"] = sec["title"] or ""
                for st, cell in (sec.get("cells") or {}).items():
                    if cell and (cell.get("v") or cell.get("l")):
                        orig["home|"+s["id"]+"|"+str(si)+"|"+st] = cell.get("v") or ""
                        if cell.get("l"): origl["home|"+s["id"]+"|"+str(si)+"|"+st] = cell["l"]
    # Basiswerte pro Sprache: DE = Quelltext, FR/IT/EN = dessen Uebersetzung
    # (gleiche Logik wie auf den Live-Seiten: tr() ganzer Zellen).
    # Bestehende Links haengen als "[Text](URL)"-Zeilen an - im gleichen Format,
    # in dem Admins Links neu erfassen (siehe edit_text_with_links).
    origs = {"de": {c: edit_text_with_links(v, origl.get(c)) for c, v in orig.items()}}
    for _L in ("fr", "it", "en"):
        origs[_L] = {c: edit_text_with_links(tr(v, _L), origl.get(c), _L) for c, v in orig.items()}
    orig_js = json.dumps(origs, ensure_ascii=False).replace("</", "<\\/")
    gloss = []
    gpath = os.path.join(BASE, "glossary.json")
    if os.path.exists(gpath):
        gloss = json.load(open(gpath, encoding="utf-8"))
    gloss_js = json.dumps(gloss, ensure_ascii=False).replace("</", "<\\/")
    render_js = (RENDER_JS.replace("__GSD_ICON__", asset_v("assets/gsd-icon.png"))
                          .replace("__GSD_CAP__", GSD_CAP["de"]))
    return (ADMIN_TMPL.replace("__MAINCSS__", CSS)
                      .replace("__RENDER_JS__", render_js)
                      .replace("__ADMIN_SECTIONS__", secs)
                      .replace("__SPORT_OPTIONS__", opts)
                      .replace("__ADMIN_ORIG__", orig_js)
                      .replace("__GLOSSARY__", gloss_js)
                      .replace("__ADMIN_PW__", ADMIN_PW)
                      .replace("__SUPA_URL__", SUPABASE_URL)
                      .replace("__SUPA_KEY__", SUPABASE_ANON_KEY)
                      .replace("__GEO_URL__", asset_v("assets/geo/ftem_geo.json"))
                      .replace("__LINK_REV__", json.dumps({v: k for k, d in LINK_TR.items() if isinstance(d, dict) for v in d.values() if isinstance(v, str) and v != k}, ensure_ascii=False).replace("</", "<\\/")))

datamap = {s["id"]: sport_data(s) for s in SPORTS}
ids_with_data = [s["id"] for s in SPORTS if datamap[s["id"]] is not None]

for lang in LANGS:
    open_ext = {"de": "Im neuen Tab öffnen", "fr": "Ouvrir dans un nouvel onglet", "it": "Aprire in una nuova scheda", "en": "Open in new tab"}[lang]
    mmodal = ('<div class="mmodal" hidden><div class="mm-box">'
              '<div class="mm-bar"><span class="mm-t"></span>'
              '<a class="mm-ext" href="#" target="_blank" rel="noopener">'+esc(open_ext)+' ↗</a>'
              '<button class="mm-x" type="button" aria-label="'+esc(CLOSE_W[lang])+'">✕</button></div>'
              '<iframe class="mm-frame" src="about:blank" title="Mission Swiss-Ski"></iframe>'
              '</div></div>')
    imodal = ('<div class="imodal" hidden><div class="im-box">'
              '<div class="im-bar"><span class="im-t"></span>'
              '<button class="im-x" type="button" aria-label="'+esc(CLOSE_W[lang])+'">✕</button></div>'
              '<div class="im-body"></div></div></div>')
    assist_lbl = {"de": "FTEM-Coach", "fr": "Coach FTEM", "it": "Coach FTEM", "en": "FTEM Coach"}[lang]
    steady_btn = '<button class="steady" type="button" hidden>💬 '+esc(assist_lbl)+'</button>'
    body = home_html(datamap, lang) + "".join(sport_section(s, datamap[s["id"]], lang) for s in SPORTS) + mmodal + imodal + steady_btn
    i18n = {"more": tr("mehr ▾", lang), "less": tr("weniger ▴", lang),
            "fltTitle": FILTER_LBL[lang],
            "fltStage": {"de": "Stufe (eine oder mehrere)", "fr": "Niveau (un ou plusieurs)", "it": "Livello (uno o più)", "en": "Stage (one or more)"}[lang],
            "fltTheme": {"de": "Thema (eines oder mehrere)", "fr": "Thème (un ou plusieurs)", "it": "Tema (uno o più)", "en": "Topic (one or more)"}[lang],
            "fltApply": {"de": "Anwenden", "fr": "Appliquer", "it": "Applica", "en": "Apply"}[lang],
            "fltReset": {"de": "Zurücksetzen", "fr": "Réinitialiser", "it": "Reimposta", "en": "Reset"}[lang],
            "fltActive": {"de": "Filter aktiv:", "fr": "Filtre actif :", "it": "Filtro attivo:", "en": "Filter active:"}[lang],
            "fltClear": {"de": "Filter aufheben", "fr": "Supprimer le filtre", "it": "Rimuovi il filtro", "en": "Clear filter"}[lang],
            "fltAllS": {"de": "alle Stufen", "fr": "tous les niveaux", "it": "tutti i livelli", "en": "all stages"}[lang],
            "fltAllT": {"de": "alle Themen", "fr": "tous les thèmes", "it": "tutti i temi", "en": "all topics"}[lang],
            "themes": tr("Themen · F1–M", lang), "hits": tr("Themen mit Treffern", lang),
            "hitsWord": {"de": "Treffer", "fr": "résultats", "it": "risultati", "en": "hits"}[lang],
            "noHits": {"de": "keine Treffer", "fr": "aucun résultat", "it": "nessun risultato", "en": "no hits"}[lang],
            "printPick": {"de": "Stufe für das Dossier wählen", "fr": "Choisir le niveau pour le dossier", "it": "Scegli il livello per il dossier", "en": "Choose the stage for the dossier"}[lang],
            "printAll": {"de": "Ganze Sportart (Querformat)", "fr": "Tout le sport (paysage)", "it": "Tutto lo sport (orizzontale)", "en": "Entire sport (landscape)"}[lang],
            "printClose": {"de": "Schliessen", "fr": "Fermer", "it": "Chiudi", "en": "Close"}[lang],
            "dossier": {"de": "Stufendossier", "fr": "Dossier de niveau", "it": "Dossier di livello", "en": "Stage dossier"}[lang],
            "popupBlocked": {"de": "Bitte Pop-ups für diese Seite erlauben, um das Dossier zu drucken.", "fr": "Veuillez autoriser les pop-ups pour imprimer le dossier.", "it": "Consenti i pop-up per stampare il dossier.", "en": "Please allow pop-ups for this page to print the dossier."}[lang],
            "send": {"de": "Senden", "fr": "Envoyer", "it": "Invia", "en": "Send"}[lang],
            "navPrev": {"de": "zurück", "fr": "précédent", "it": "indietro", "en": "back"}[lang],
            "navNext": {"de": "weiter", "fr": "suivant", "it": "avanti", "en": "next"}[lang],
            "chatTitle": {"de": "FTEM-Coach", "fr": "Coach FTEM", "it": "Coach FTEM", "en": "FTEM Coach"}[lang],
            "chatPh": {"de": "Frage zum Athlet:innen-Weg…", "fr": "Question sur le parcours…", "it": "Domanda sul percorso…", "en": "Question about the pathway…"}[lang],
            "chatWelcome": {"de": "Hallo! Frag mich alles zum Athlet:innen-Weg dieser Sportart – zum Beispiel:", "fr": "Bonjour ! Pose-moi toutes tes questions sur le parcours de ce sport – par exemple :", "it": "Ciao! Chiedimi tutto sul percorso di questo sport – per esempio:", "en": "Hi! Ask me anything about this sport's athlete pathway – for example:"}[lang],
            "chatExamples": {"de": ["Welches Material brauche ich in F3?", "Kraft-Ziele in Stufe T2?", "Welche Kader gibt es?", "Trainingsphasen im Überblick"], "fr": ["Quel matériel en F3 ?", "Objectifs de force en T2 ?", "Quels cadres existe-t-il ?", "Aperçu des phases d'entraînement"], "it": ["Quale materiale in F3?", "Obiettivi di forza in T2?", "Quali quadri esistono?", "Panoramica delle fasi"], "en": ["What gear do I need in F3?", "Strength goals in T2?", "Which squads exist?", "Overview of training phases"]}[lang],
            "chatErr": {"de": "Es gab ein Problem beim Beantworten. Bitte später erneut versuchen.", "fr": "Un problème est survenu. Veuillez réessayer plus tard.", "it": "Si è verificato un problema. Riprova più tardi.", "en": "Something went wrong. Please try again later."}[lang],
            "chatLimit": {"de": "Tageslimite erreicht: Der FTEM-Coach beantwortet pro Tag maximal 10 Fragen. Morgen geht es weiter – die Inhalte findest du jederzeit direkt auf dieser Seite.", "fr": "Limite quotidienne atteinte : le coach FTEM répond à 10 questions par jour au maximum. À demain – les contenus restent disponibles directement sur cette page.", "it": "Limite giornaliero raggiunto: il coach FTEM risponde al massimo a 10 domande al giorno. A domani – i contenuti restano disponibili direttamente su questa pagina.", "en": "Daily limit reached: the FTEM coach answers up to 10 questions per day. See you tomorrow – all content remains available right on this page."}[lang],
            "chatNote": {"de": "Antworten basieren auf den FTEM-Inhalten dieser Sportart und den verlinkten Dokumenten. Max. 10 Fragen pro Tag.", "fr": "Les réponses se basent sur les contenus FTEM de ce sport et les documents liés. Max. 10 questions par jour.", "it": "Le risposte si basano sui contenuti FTEM di questo sport e sui documenti collegati. Max. 10 domande al giorno.", "en": "Answers are based on this sport's FTEM content and the linked documents. Max. 10 questions per day."}[lang],
            "updTitle": APP_UPDATE.get(lang, APP_UPDATE["de"])["t"],
            "updBody": APP_UPDATE.get(lang, APP_UPDATE["de"])["b"]}
    js = ((RENDER_JS + JS).replace("__GSD_ICON__", asset_v("assets/gsd-icon.png"))
            .replace("__GSD_CAP__", GSD_CAP.get(lang, GSD_CAP["de"]))
            .replace("__SPORT_IDS__", json.dumps([s["id"] for s in SPORTS]))
            .replace("__SPORT_MISSIONS__", json.dumps({s["id"]: (mission_url(s, lang) or "") for s in SPORTS}))
            .replace("__SPORT_NAMES__", json.dumps({s["id"]: tr(s["name"], lang) for s in SPORTS}, ensure_ascii=False))
            .replace("__PDLBL__", json.dumps({
                "de": {"concept": "Das Konzept FTEM", "web": "Die Website", "aw": "Athlet:innen-Weg",
                       "awhint": "Weiter (→) öffnet die Themen des Athlet:innen-Wegs – Navigation mit den Pfeiltasten, Esc beendet.",
                       "sport": "Sportart"},
                "fr": {"concept": "Le concept FTEM", "web": "Le site web", "aw": "Chemin des athlètes",
                       "awhint": "Continuer (→) ouvre les thèmes du parcours – navigation avec les flèches, Esc pour terminer.",
                       "sport": "Sport"},
                "it": {"concept": "Il concetto FTEM", "web": "Il sito web", "aw": "Percorso dell'atleta",
                       "awhint": "Avanti (→) apre i temi del percorso – navigazione con le frecce, Esc per terminare.",
                       "sport": "Sport"},
                "en": {"concept": "The FTEM framework", "web": "The website", "aw": "Athlete pathway",
                       "awhint": "Next (→) opens the pathway topics – navigate with the arrow keys, Esc to end.",
                       "sport": "Sport"},
            }[lang], ensure_ascii=False))
            .replace("__I18N__", json.dumps(i18n, ensure_ascii=False))
            .replace("__PAGELANG__", lang)
            .replace("__SUPA_URL__", SUPABASE_URL).replace("__SUPA_KEY__", SUPABASE_ANON_KEY)
            .replace("__SHELL_V__", str(SHELL_V)).replace("__NEED_SHELL__", str(NEED_SHELL))
            .replace("__PRES_PW__", PRES_PW))
    og_title = "FTEM – "+tr("Athlet:innen-Weg", lang)+" · Swiss-Ski"
    og_desc = {"de":"Der Athlet:innen-Weg von Swiss-Ski: alle Schneesportarten über die zehn FTEM-Entwicklungsstufen F1–M.",
               "fr":"Le parcours des athlètes de Swiss-Ski : tous les sports de neige à travers les dix niveaux de développement FTEM (F1–M).",
               "it":"Il percorso degli atleti di Swiss-Ski: tutti gli sport sulla neve lungo i dieci livelli di sviluppo FTEM (F1–M).",
               "en":"The Swiss-Ski athlete pathway: all snow sports across the ten FTEM development stages (F1–M)."}[lang]
    og_img = (SITE_URL.rstrip("/")+"/assets/og-image.jpg") if SITE_URL else "assets/og-image.jpg"
    og_locales = {"de":"de_CH","fr":"fr_CH","it":"it_CH","en":"en_GB"}
    base = SITE_URL.rstrip("/") if SITE_URL else ""
    # hreflang: verlinkt die drei Sprachvarianten gegenseitig (+ x-default)
    alt_links = ""
    for lg, fn in FILES.items():
        href = (base+"/"+fn) if base else fn
        alt_links += '<link rel="alternate" hreflang="'+lg+'" href="'+esc(href)+'">'
    alt_links += '<link rel="alternate" hreflang="x-default" href="'+esc((base+"/index.html") if base else "index.html")+'">'
    og_alt = "".join('<meta property="og:locale:alternate" content="'+og_locales[lg]+'">'
                     for lg in FILES if lg != lang)
    head_meta = ('<link rel="icon" href="assets/favicon.svg" type="image/svg+xml">'
        '<link rel="icon" type="image/png" sizes="192x192" href="assets/icon-192.png">'
        '<link rel="apple-touch-icon" href="assets/icon-180.png">'
        '<link rel="manifest" href="manifest.webmanifest">'
        +alt_links+
        '<meta name="theme-color" content="#0f1622">'
        '<meta name="description" content="'+esc(og_desc)+'">'
        '<meta property="og:type" content="website">'
        '<meta property="og:site_name" content="Swiss-Ski FTEM">'
        '<meta property="og:locale" content="'+og_locales[lang]+'">'
        +og_alt+
        '<meta property="og:title" content="'+esc(og_title)+'">'
        '<meta property="og:description" content="'+esc(og_desc)+'">'
        '<meta property="og:image" content="'+esc(og_img)+'">'
        '<meta property="og:image:width" content="1200"><meta property="og:image:height" content="630">'
        +('<meta property="og:url" content="'+esc((base+"/"+FILES[lang]) if base else FILES[lang])+'">' if SITE_URL else '')+
        '<meta name="twitter:card" content="summary_large_image">'
        '<meta name="twitter:title" content="'+esc(og_title)+'">'
        '<meta name="twitter:description" content="'+esc(og_desc)+'">'
        '<meta name="twitter:image" content="'+esc(og_img)+'">')
    page = ('<!DOCTYPE html><html lang="'+lang+'"><head><meta charset="utf-8">'
        '<meta name="viewport" content="width=device-width,initial-scale=1,viewport-fit=cover">'
        # Installierte App (iPhone): Inhalt darf hinter die Statusleiste reichen,
        # damit der Bildschirm voll genutzt wird (Wunsch Michael).
        '<meta name="apple-mobile-web-app-capable" content="yes">'
        '<meta name="apple-mobile-web-app-status-bar-style" content="black-translucent">'
        '<link rel="preconnect" href="https://fonts.googleapis.com">'
        '<link rel="preconnect" href="https://fonts.gstatic.com" crossorigin>'
        '<link rel="stylesheet" href="https://fonts.googleapis.com/css2?family=Inter:wght@400;500;600;700;800&display=swap">'
        '<title>FTEM – '+esc(tr("Athlet:innen-Weg", lang))+'</title>'
        +head_meta+
        # setzt Theme früh (gespeicherte Wahl oder Systemeinstellung) + verhindert Aufblitzen
        '<script>try{document.documentElement.setAttribute("data-theme",localStorage.getItem("ftem-theme")||(matchMedia("(prefers-color-scheme:dark)").matches?"dark":"light"))}catch(e){}'
        'if(location.hash)document.documentElement.classList.add("h");'
        'try{if(sessionStorage.ftemSeen)document.documentElement.classList.add("noanim");sessionStorage.ftemSeen=1}catch(e){}</script>'
        '<style>'+CSS+'</style></head>'
        '<body>'+body+'<script>'+js+'</script>'
        '<script>if("serviceWorker"in navigator){addEventListener("load",function(){navigator.serviceWorker.register("sw.js").catch(function(){})})}</script>'
        '</body></html>')
    out = os.path.join(BASE, FILES[lang])
    open(out,"w",encoding="utf-8").write(page)
    print("written", FILES[lang], len(page.encode("utf-8")), "bytes")

open(os.path.join(BASE, "admin.html"), "w", encoding="utf-8").write(admin_html(datamap))
print("written admin.html")

# ---- PWA Service Worker (Offline) + SEO-Dateien ----
def _write_pwa_seo():
    import hashlib, glob as _glob
    # Cache-Version aus Inhalts-Hash -> bricht Cache bei jedem echten Deploy
    h = hashlib.sha1()
    for f in ["index.html","fr.html","it.html","en.html"]:
        p = os.path.join(BASE, f)
        if os.path.exists(p): h.update(open(p,"rb").read())
    # Auch Assets einrechnen: sonst bleibt der Cache-Name bei reinen Bild-Updates
    # gleich und der Service Worker liefert alte Bilder aus (z. B. Sport-Icons)
    for p in sorted(_glob.glob(os.path.join(BASE, "assets", "sporticons", "*.png"))) + \
             [os.path.join(BASE, "assets", x) for x in
              ("hero.jpg","swiss-ski-logo.svg","favicon.svg","og-image.jpg")]:
        if os.path.exists(p): h.update(open(p,"rb").read())
    ver = h.hexdigest()[:10]
    core = ["./","./index.html","./fr.html","./it.html","./en.html","./admin.html",
            "./manifest.webmanifest","./assets/favicon.svg","./assets/icon-192.png",
            "./assets/icon-512.png","./assets/icon-180.png","./assets/hero.jpg",
            "./assets/og-image.jpg","./assets/swiss-ski-logo.svg"]
    core += ["./"+asset_v(p.replace("\\","/")) for p in _glob.glob("assets/sporticons/*.png")]
    sw = (
        'const CACHE="ftem-'+ver+'";\n'
        'const CORE='+json.dumps(core)+';\n'
        'self.addEventListener("install",e=>{e.waitUntil(caches.open(CACHE).then(c=>c.addAll(CORE)).then(()=>self.skipWaiting()));});\n'
        'self.addEventListener("activate",e=>{e.waitUntil(caches.keys().then(ks=>Promise.all(ks.filter(k=>k!==CACHE).map(k=>caches.delete(k)))).then(()=>self.clients.claim()));});\n'
        'self.addEventListener("fetch",e=>{const req=e.request;if(req.method!=="GET")return;const url=new URL(req.url);if(url.origin!==location.origin)return;\n'
        '  const isPage=req.mode==="navigate"||url.pathname.endsWith(".html")||url.pathname.endsWith("/");\n'
        '  if(isPage){\n'
        '    // Seiten: immer zuerst frisch vom Netz (kein "alte Version"-Problem mehr), Cache nur offline\n'
        '    e.respondWith(caches.open(CACHE).then(async c=>{try{const res=await fetch(req);if(res&&res.status===200)c.put(req,res.clone());return res;}catch(_){const cached=await c.match(req);return cached||Response.error();}}));\n'
        '    return;\n'
        '  }\n'
        '  e.respondWith(caches.open(CACHE).then(async c=>{const cached=await c.match(req);const net=fetch(req).then(res=>{if(res&&res.status===200)c.put(req,res.clone());return res;}).catch(()=>cached);return cached||net;}));});\n'
    )
    open(os.path.join(BASE,"sw.js"),"w",encoding="utf-8").write(sw)
    print("written sw.js (cache ftem-"+ver+")")

    base = SITE_URL.rstrip("/") if SITE_URL else ""
    urls = ""
    for fn in FILES.values():
        loc = (base+"/"+fn) if base else fn
        alts = "".join('<xhtml:link rel="alternate" hreflang="'+lg+'" href="'+((base+"/"+f2) if base else f2)+'"/>'
                       for lg,f2 in FILES.items())
        urls += ('<url><loc>'+loc+'</loc>'+alts+
                 '<xhtml:link rel="alternate" hreflang="x-default" href="'+((base+"/index.html") if base else "index.html")+'"/>'
                 '<changefreq>monthly</changefreq></url>')
    sitemap = ('<?xml version="1.0" encoding="UTF-8"?>'
               '<urlset xmlns="http://www.sitemaps.org/schemas/sitemap/0.9" '
               'xmlns:xhtml="http://www.w3.org/1999/xhtml">'+urls+'</urlset>')
    open(os.path.join(BASE,"sitemap.xml"),"w",encoding="utf-8").write(sitemap)
    robots = ("User-agent: *\nAllow: /\nDisallow: /admin.html\n"
              + (("Sitemap: "+base+"/sitemap.xml\n") if base else ""))
    open(os.path.join(BASE,"robots.txt"),"w",encoding="utf-8").write(robots)
    print("written sitemap.xml, robots.txt")

_write_pwa_seo()

print("Sportarten mit Inhalt:", ", ".join(ids_with_data) or "-")
