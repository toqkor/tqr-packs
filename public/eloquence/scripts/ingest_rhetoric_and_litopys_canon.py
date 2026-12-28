"""Ingest Quintilian (LA-UK-EN), Kyiv-Mohyla Baroque rhetoric (litopys.org.ua), and Izbornyk linguistics."""

from __future__ import annotations

import argparse
import hashlib
import json
import os
import re
import subprocess
from collections.abc import Sequence
from pathlib import Path
from typing import Any

try:
    import fitz  # type: ignore[import-untyped]
except ImportError:  # optional dependency
    fitz = None
import requests

try:
    from bs4 import BeautifulSoup
except ImportError:  # optional dependency
    BeautifulSoup = None


try:
    from .ingest_target_resources import HEADERS, REQUEST_TIMEOUT_S
except ImportError:
    from ingest_target_resources import HEADERS, REQUEST_TIMEOUT_S
try:
    from ._tqr_compat import create_quipu_attestation, pack_root
except ImportError:
    from _tqr_compat import create_quipu_attestation, pack_root

RHETORIC_DIR = Path("${USER_HOME}/ideation/literatura/rytoryka")
DJVUTXT_BIN = Path("/tmp/djvu_tools/root/usr/bin/djvutxt")
DJVU_LIB_DIR = Path("/tmp/djvu_tools/root/usr/lib/x86_64-linux-gnu")
_WS_COLLAPSE_RE = re.compile(r"\s+")


def _q(latin: str, ukrainian: str, english: str, book_ref: str, application: str) -> dict[str, str]:
    return {
        "latin": latin,
        "ukrainian": ukrainian,
        "english": english,
        "book_ref": book_ref,
        "application": application,
    }


QUINTILIAN_LEXICON: dict[str, dict[str, str]] = {
    # Five Canons & General Foundations
    "inventio": _q("Inventio", "Vynaydennya (poshuk arhumentiv i materialu)", "Invention (discovery of arguments)", "III.3, V", "Identify stasis, topoi, and empirical proofs before drafting."),
    "dispositio": _q("Dispositio", "Roztashuvannya (kompozytsiya i poryadok chastyn)", "Arrangement (structure & ordering)", "III.3, VII", "Order arguments using 6-part speech architecture or Nestorian order."),
    "elocutio": _q("Elocutio", "Slovesne vyrazhennya (styl, tropy, fihury)", "Style (word choice, tropes & figures)", "III.3, VIII-IX", "Apply Latinitas, clarity, ornament, and propriety to fit target."),
    "memoria": _q("Memoria", "Pam'yat (mystetstvo zapam'yatovuvannya promovy)", "Memory (loci, images & retention)", "III.3, XI.2", "Encode beats into Memory Palace loci (memoria rerum) instead of rote script."),
    "pronuntiatio": _q("Pronuntiatio / Actio", "Vyholoshennya i diya (holos, pauza, zhest)", "Delivery (voice, prosody & gesture)", "III.3, XI.3", "Score pauses, pitch, gaze, and hand gestures (chironomia) for stage/camera."),
    "orator": _q("Orator (Vir bonus dicendi peritus)", "Orator (hidna lyudyna, vpravna u movlenni)", "Orator (good person skilled in speaking)", "I.Pr, XII.1", "Anchor persuasion in ethical credibility and factual integrity."),
    "institutio": _q("Institutio oratoria", "Navchannya oratora / Rytorychni nastanovy", "Education of the Orator", "I-XII", "Lifelong curriculum uniting grammar, logic, rhetoric, and ethics."),
    "kairos": _q("Kairos / Opportunitas", "Kayros (dorechnyy moment i sytuatyvnist)", "Kairos (timely fitness to occasion)", "II.13, XI.1", "Adapt argument, register, and length to the exact audience and moment."),
    "imitatio": _q("Imitatio", "Nasliduvannya vzirtsiv (tvorche pereymannya)", "Imitation of canonical models", "X.2", "Analyze pre-2022 masters structurally, never copy verbatim cliches."),
    "facilitas": _q("Facilitas", "Spontanna lehkist (hotovnist do improvizatsiyi)", "Fluency / readiness for extempore speech", "X.7", "Build rapid retrieval for live Q&A and unplanned rebuttals."),
    # Three Genera & Stasis Theory
    "genus_iudiciale": _q("Genus iudiciale", "Sudove krasnomovstvo (obvynuvachennya y zakhyst)", "Judicial / Forensic oratory", "III.4, III.9", "Establish past facts, legal definition, and culpability."),
    "genus_deliberativum": _q("Genus deliberativum", "Doradche / politychne krasnomovstvo (koryst i shkoda)", "Deliberative / Political oratory", "III.4, III.8", "Argue future utility, feasibility, and strategic trade-offs (RFCs, pitches)."),
    "genus_demonstrativum": _q("Genus demonstrativum (Epideicticum)", "Urochyste / pokazove krasnomovstvo (khvala y osud)", "Epideictic / Ceremonial oratory", "III.4, III.7", "Celebrate shared values or critique norms in keynotes and tributes."),
    "status": _q("Status causae", "Status spravy (vuzol rozbizhnosti)", "Stasis / Issue at stake", "III.6", "Pinpoint the exact point of disagreement before debating."),
    "status_coniecturalis": _q("Status coniecturalis", "Status faktu ([chy bulo tse?])", "Stasis of fact / conjecture", "III.6, VII.2", "Verify empirical evidence and logs before arguing motives."),
    "status_finitivus": _q("Status finitivus", "Status vyznachennya ([yak tse nazvaty?])", "Stasis of definition", "III.6, VII.3", "Lock canonical definition (editorial_corpus / lexicon) so terms do not drift."),
    "status_qualitatis": _q("Status qualitatis", "Status yakosti / otsinky ([naskilky tse vypravdano?])", "Stasis of quality / value", "III.6, VII.4", "Weigh trade-offs, mitigating context, and proportionality."),
    "status_translationis": _q("Status translationis", "Status yurysdyktsiyi / protsedury ([khto y koly maye sudyty?])", "Stasis of jurisdiction / procedure", "III.6, VII.1", "Challenge scope, authority, or forum before engaging substance."),
    # Six Parts of Speech (Dispositio)
    "exordium": _q("Exordium", "Vstup (zachyn promovy)", "Introduction / Exordium", "IV.1", "Win benevolence, attention, and docility in the first 30 seconds."),
    "principium": _q("Principium", "Pryamyy vidkrytyy vstup", "Direct opening", "IV.1.42", "Use when audience is neutral or receptive (standard BLUF / hook)."),
    "insinuatio": _q("Insinuatio", "Nepryamyy obkhidnyy vstup (dlya vorozhoyi audytoriyi)", "Indirect / subtle opening", "IV.1.42", "Disarm hostility with shared premise or gentle irony before thesis."),
    "narratio": _q("Narratio", "Vyklad obstavyn (opovid faktiv)", "Statement of facts / Narration", "IV.2", "Keep narration brief, lucid, and plausible--plant proof seeds."),
    "partitio": _q("Partitio / Propositio", "Podil temy (plan vykladu)", "Partition / Roadmap", "IV.4-5", "State 3-5 clear pillars (<= 7 chunks) so listeners track structure."),
    "confirmatio": _q("Confirmatio", "Dovedennya (systema arhumentiv)", "Confirmation / Proof", "V.1-14", "Place strongest proofs first and last (Nestorian order)."),
    "refutatio": _q("Refutatio", "Sprostuvannya (kontrarhumentatsiya)", "Refutation / Rebuttal", "V.13", "Steelman and dismantle opposing premises systematically."),
    "peroratio": _q("Peroratio", "Zavershennya / epiloh (pidsumok i emotsiynyy final)", "Peroration / Conclusion", "VI.1", "Combine crisp recap (enumeratio) with resonant emotional call (affectus)."),
    "enumeratio": _q("Enumeratio", "Styslyy pidsumok holovnykh tez", "Recapitulation", "VI.1.1", "Restate 3 core takeaways without introducing new claims."),
    # Proofs, Topoi & Affectus
    "probationes_inartificiales": _q("Probationes inartificiales", "Pozatekhnichni (hotovi) dokazy", "Extrinsic / non-artistic proofs", "V.1-7", "Cite logs, documents, witnesses, contracts, and benchmark data."),
    "probationes_artificiales": _q("Probationes artificiales", "Tekhnichni (skonstruyovani oratorom) dokazy", "Intrinsic / artistic proofs", "V.8-14", "Build signs, enthymemes, and historical/technical examples."),
    "enthymema": _q("Enthymema", "Entymema (skorochenyy rytorychnyy sylohizm)", "Enthymeme (rhetorical syllogism)", "V.10.1", "Omit obvious premise so listener supplies it and owns conclusion."),
    "epicheirema": _q("Epicheirema", "Epikheyrema (rozhornutyy sylohizm iz dovedennyam zasnovkiv)", "Epicheireme (expanded argument)", "V.14.5", "Back each premise with brief evidence in technical RFCs and briefs."),
    "exemplum": _q("Exemplum", "Pryklad / pretsedent", "Example / Inductive precedent", "V.11", "Anchor abstract architecture in one concrete war story or case."),
    "loci_argumentorum": _q("Loci argumentorum (Topica)", "Topy / mistsya arhumentiv", "Topics of invention", "V.10.20", "Generate arguments systematically from person, cause, time, place, analogy."),
    "ethos": _q("Ethos (Mores)", "Etos (vdacha, dobrozychlyvist i dovira)", "Ethos (character & gentle goodwill)", "VI.2.8", "Project calm competence, fairness, and humility."),
    "pathos": _q("Pathos (Adfectus)", "Patos (sylne pochuttya i zvorushennya)", "Pathos (intense emotion)", "VI.2.8", "Evoke urgency or empathy via concrete human stakes, never melodrama."),
    "urbanitas": _q("Urbanitas / Ridiculum", "Dotepnist i shlyakhetna ironiya", "Wit, urbanity & humor", "VI.3", "Use self-irony to release tension; ban crude mockery."),
    # Elocutio: Virtues, Tropes & Figures
    "latinitas": _q("Latinitas / Emendata oratio", "Chystota i pravylnist movy", "Purity / Correctness of language", "I.5, VIII.1", "Eliminate Russianisms, calques, and grammatical drift."),
    "perspicuitas": _q("Perspicuitas", "Yasnist i prozorist vykladu", "Clarity / Perspicuity", "VIII.2", "Use direct actors and familiar words; ban opaque jargon."),
    "ornatus": _q("Ornatus", "Khudozhnya vyraznist (tropy i fihury)", "Ornament / Expressive force", "VIII.3", "Deploy vivid metaphors and rhythm only where they sharpen meaning."),
    "aptum": _q("Aptum / Decorum", "Dorechnist stylyu do temy y audytoriyi", "Propriety / Decorum", "XI.1", "Match register strictly to target medium (Slack != keynote)."),
    "enargeia": _q("Enargeia / Evidentia", "Naochnist ([zhyvopys slovamy] pered ochyma)", "Vividness / Putting before the eyes", "VI.2.32, VIII.3.61", "Paint observable motion and sensory detail instead of abstractions."),
    "metaphora": _q("Translatio (Metaphora)", "Metafora (perenesennya znachennya za podibnistyu)", "Metaphor", "VIII.6.4", "Bridge unknown technical concepts via concrete everyday mechanics."),
    "metonymia": _q("Metonymia", "Metonimiya (pereymenuvannya za sumizhnistyu)", "Metonymy", "VIII.6.23", "Substitute concrete vessel/instrument for abstract institution."),
    "synecdoche": _q("Synecdoche", "Synekdokha (chastyna zamist tsiloho)", "Synecdoche", "VIII.6.19", "Use one vivid representative detail to evoke the whole system."),
    "ironia": _q("Ironia / Illusio", "Ironiya (prykhovana nasmishka chy kontrast)", "Irony", "VIII.6.54, IX.2.44", "Signal incongruity subtly without sarcasm."),
    "hyperbole": _q("Hyperbole", "Hiperbola (navmysne perebilshennya)", "Hyperbole", "VIII.6.67", "Use in Memory Palace images; restrain in technical specs."),
    "antithesis": _q("Antithesis / Contrapositum", "Antyteza (rizke protystavlennya)", "Antithesis", "IX.3.81", "Contrast old failure vs new invariant in crisp parallel clauses."),
    "anaphora": _q("Anaphora / Repetitio", "Anafora (yedynopochatok rechen chy fraz)", "Anaphora", "IX.3.30", "Repeat opening anchor word across 3 beats in speeches."),
    "climax": _q("Gradatio / Climax", "Hradatsiya (skhidchaste narostannya syly)", "Climax / Gradatio", "IX.3.54", "Escalate stakes step by step toward the central insight."),
    "asyndeton": _q("Asyndeton / Dissolutio", "Bezspoluchnykovist (strimkyy rytm)", "Asyndeton", "IX.3.50", "Drop conjunctions to accelerate momentum and urgency."),
    "polysyndeton": _q("Polysyndeton", "Bahatospoluchnykovist (vahome nahromadzhennya)", "Polysyndeton", "IX.3.51", "Repeat 'i / ta / and' to give weight to every item."),
    "aposiopesis": _q("Aposiopesis / Reticentia", "Umovchannya (raptovyy obryv frazy)", "Aposiopesis", "IX.2.54", "Pause abruptly to let the audience complete the implication."),
    "apostrophe": _q("Apostrophe", "Apostrofa (zvertannya do prysutnikh chy uyavnoho adresata)", "Apostrophe", "IX.2.38", "Turn directly to a specific stakeholder or listener."),
    "prosopopoeia": _q("Prosopopoeia / Fictio personae", "Personifikatsiya / uosoblennya", "Personification / Impersonation", "IX.2.29", "Voice the opposing perspective fairly before answering it."),
    "sententia": _q("Sententia", "Sententsiya (aforystychnyy vysnovok)", "Maxim / Sententia", "VIII.5", "Distill the paragraph into one memorable <=12-word takeaway."),
    "genus_subtile": _q("Genus subtile (Atticum)", "Prostyy / tochnyy styl (dlya navchannya y dovedennya)", "Plain style (docere)", "XII.10.58", "Use for reference docs, code explanations, and crisp emails."),
    "genus_medium": _q("Genus medium (Floridum)", "Seredniy styl (dlya pryyemnoho perekonannya)", "Middle style (delectare)", "XII.10.58", "Use for essays, engineering blogs, and LinkedIn stories."),
    "genus_grande": _q("Genus grande (Vehemens)", "Vysokyy / pidnesenyy styl (dlya zvorushennya)", "Grand style (movere)", "XII.10.58", "Reserve for keynotes, perorations, and decisive speeches."),
    "compositio": _q("Compositio", "Mylozvuchna y rytmichna budova frazy", "Prose composition & rhythm", "IX.4", "Balance clause lengths and avoid awkward consonant clashes."),
    "clausula": _q("Clausula", "Klauzula (rytmichne zavershennya periodu)", "Rhythmic cadence / sentence ending", "IX.4.61", "Land the strongest word at the end of the sentence (Stress position)."),
    # Memoria & Pronuntiatio
    "loci": _q("Loci", "Lokusy (oporni prostorovi tochky pam'yati)", "Memory places / loci", "XI.2.17", "Anchor speech beats along a well-lit, ordered physical route."),
    "imagines_agentes": _q("Imagines agentes", "Diyevi obrazy (yaskravi, rukhlyvi, nezvychayni)", "Active memory images", "XI.2.19", "Make images interact physically with each locus."),
    "memoria_rerum": _q("Memoria rerum", "Pam'yat na zmist i vuzlovi ideyi", "Memory for things / ideas", "XI.2.25", "Memorize idea beats, not verbatim sentences, for natural delivery."),
    "memoria_verborum": _q("Memoria verborum", "Doslivne zapam'yatovuvannya tekstu", "Memory for exact words", "XI.2.25", "Reserve only for exact quotes, laws, or short formulas."),
    "vox": _q("Vox", "Holos (syla, tembr, temp, intonatsiya)", "Voice quality & prosody", "XI.3.14", "Vary pitch and pace; lower volume slightly to pull attention."),
    "chironomia": _q("Chironomia / Gestus", "Khironomiya (mystetstvo zhestiv ruk i postavy)", "Law of gesture & posture", "XI.3.65", "Keep hands in the open power zone; match gesture to clause boundary."),
    "vultus": _q("Vultus / Oculi", "Mimika ta zorovyy kontakt", "Facial expression & eye contact", "XI.3.72", "Hold steady gaze per thought unit; avoid darting eyes."),
    # Kyiv-Mohyla Baroque Additions
    "acumen": _q("Acumen / Conceptus", "Kontsept / dotepna hostrota dumky (baroko)", "Baroque wit / conceit (Acumen)", "Dovhalevskyi / Prokopovych", "Join two distant domains via a surprising logical-poetic spark."),
}


def lookup_quintilian_term(query: str) -> dict[str, Any]:
    """Resolve a Latin, Ukrainian, or English Quintilian term to parallel LA-UK-EN equivalents."""
    q_norm = re.sub(r"[^a-za-yaiyiyeg0-9]+", "_", (query or "").strip().lower()).strip("_")
    if q_norm in QUINTILIAN_LEXICON:
        return {"found": True, "key": q_norm, **QUINTILIAN_LEXICON[q_norm]}

    q_low = (query or "").strip().lower()
    for key, entry in QUINTILIAN_LEXICON.items():
        hay = f"{key} {entry['latin']} {entry['ukrainian']} {entry['english']}".lower()
        if q_low and q_low in hay:
            return {"found": True, "key": key, **entry}
    return {"found": False, "query": query}


def _decode_html_bytes(raw: bytes, content_type: str = "") -> str:
    m_ct = re.search(r"charset=([A-Za-z0-9_\-]+)", content_type, re.IGNORECASE)
    head_ascii = raw[:2048].decode("ascii", errors="ignore")
    m_meta = re.search(r"charset=['\"]?([A-Za-z0-9_\-]+)", head_ascii, re.IGNORECASE)
    enc = (m_ct.group(1) if m_ct else (m_meta.group(1) if m_meta else "windows-1251")).lower()
    if "1251" in enc:
        return raw.decode("cp1251", errors="replace")
    try:
        return raw.decode(enc, errors="strict")
    except (LookupError, UnicodeDecodeError):
        return raw.decode("cp1251", errors="replace")


def _fetch_litopys_page(url: str) -> tuple[str, BeautifulSoup]:
    resp = requests.get(url, headers=HEADERS, timeout=REQUEST_TIMEOUT_S)
    resp.raise_for_status()
    html = _decode_html_bytes(resp.content, resp.headers.get("Content-Type", ""))
    soup = BeautifulSoup(html, "html.parser")
    return html, soup


def _html_to_clean_md(soup: BeautifulSoup, title_hint: str, url: str) -> str:
    for tag in soup(["script", "style", "noscript"]):
        tag.decompose()
    lines = [f"# {title_hint}", "", f"Source: {url}", ""]
    body = soup.body or soup
    text = body.get_text("\n")
    for raw_line in text.splitlines():
        clean = _WS_COLLAPSE_RE.sub(" ", raw_line).strip()
        if clean:
            lines.append(clean)
    return "\n".join(lines) + "\n"


def _extract_local_quintilian(q_dir: Path) -> dict[str, Any]:
    q_dir.mkdir(parents=True, exist_ok=True)
    pdf_path = RHETORIC_DIR / "127414342-INSTITUCIONES-ORATORIAS-QUINTILIANO.pdf"
    es_out = q_dir / "quintilian_instituciones_oratorias_es_excerpts.md"

    pdf_pages = 0
    if pdf_path.is_file():
        with fitz.open(pdf_path) as doc:
            pdf_pages = len(doc)
            chunks = [
                "# Quintilian -- Instituciones Oratorias (Local PDF Extract)",
                "",
                f"Source: `{pdf_path}` ({pdf_pages} pages)",
                "",
            ]
            for idx in range(min(18, pdf_pages)):
                txt = _WS_COLLAPSE_RE.sub(" ", doc[idx].get_text("text")).strip()
                if txt:
                    chunks.append(f"## Page {idx + 1}\n\n{txt[:1200]}\n")
            es_out.write_text("\n".join(chunks), encoding="utf-8")
    else:
        es_out.write_text("# Quintilian Local PDF Not Found\n", encoding="utf-8")

    # Inventory all 12 local DjVu volumes + optional djvutxt sample
    djvu_files = sorted(RHETORIC_DIR.glob("Kvintilian*.djvu"))
    djvu_inventory: list[dict[str, Any]] = []
    env = dict(os.environ)
    if DJVU_LIB_DIR.is_dir():
        env["LD_LIBRARY_PATH"] = f"{DJVU_LIB_DIR}:{env.get('LD_LIBRARY_PATH', '')}"

    for djvu in djvu_files:
        sample_txt = ""
        if DJVUTXT_BIN.is_file():
            try:
                proc = subprocess.run(
                    [str(DJVUTXT_BIN), "--page=1-3", str(djvu)],
                    stdin=subprocess.DEVNULL,
                    capture_output=True,
                    text=True,
                    timeout=10,
                    env=env,
                    check=False,
                )
                sample_txt = _WS_COLLAPSE_RE.sub(" ", proc.stdout).strip()[:240]
            except (subprocess.SubprocessError, OSError):
                sample_txt = ""
        djvu_inventory.append(
            {
                "filename": djvu.name,
                "bytes": djvu.stat().st_size,
                "embedded_text_sample": sample_txt,
            }
        )

    inv_md = q_dir / "quintilian_local_volumes_inventory.md"
    inv_lines = [
        "# Local Quintilian Volumes Inventory (`Institutio Oratoria`)",
        "",
        f"- Spanish PDF: `{pdf_path.name}` ({pdf_pages} pages)",
        f"- DjVu Volumes in `{RHETORIC_DIR}`: {len(djvu_inventory)}",
        "",
        "| # | Filename | Bytes | Embedded Text Sample |",
        "| ---: | :--- | ---: | :--- |",
    ]
    for i, item in enumerate(djvu_inventory, start=1):
        samp = item["embedded_text_sample"] or "(scanned image DjVu -- OCR needed for full text)"
        inv_lines.append(f"| {i} | `{item['filename']}` | {item['bytes']} | {samp[:90]} |")
    inv_md.write_text("\n".join(inv_lines) + "\n", encoding="utf-8")

    return {"pdf_pages": pdf_pages, "djvu_count": len(djvu_inventory)}


def ingest_all(root: Path | None = None) -> dict[str, Any]:
    """Ingest Quintilian local artifacts, Kyiv-Mohyla litopys pages, and inmovozn.htm."""
    eloq = pack_root(root)

    # 1. Quintilian
    q_dir = eloq / "rhetoric_canons" / "archive" / "quintilian"
    q_stats = _extract_local_quintilian(q_dir)

    # 2. Kyiv-Mohyla (litopys.org.ua)
    km_dir = eloq / "rhetoric_canons" / "archive" / "kyiv_mohyla"
    km_dir.mkdir(parents=True, exist_ok=True)
    km_targets = [
        ("http://litopys.org.ua/procop/proc1.htm", "prokopovych_tom1_zmist.md", "Feofan Prokopovych -- Filosofski tvory, Tom 1 (Zmist)"),
        ("http://litopys.org.ua/procop/proc106.htm", "prokopovych_pro_rytorychne_mystetstvo.md", "Feofan Prokopovych -- Pro rytorychne mystetstvo (proc106)"),
        ("http://litopys.org.ua/procop/proc2.htm", "prokopovych_tom2_lohika_etyka_zmist.md", "Feofan Prokopovych -- Filosofski tvory, Tom 2 (Zmist)"),
        ("http://litopys.org.ua/procop/proc3.htm", "prokopovych_tom3_promovy_lysty_zmist.md", "Feofan Prokopovych -- Filosofski tvory, Tom 3 (Zmist)"),
        ("http://litopys.org.ua/dovg/dovg06.htm", "dovhalevskyi_sad_poetychnyi_dovg06.md", "Mytrofan Dovhalevskyy -- Sad poetychnyy (dovg06)"),
    ]
    km_files: list[dict[str, Any]] = []
    for url, fname, title in km_targets:
        _html, soup = _fetch_litopys_page(url)
        md_text = _html_to_clean_md(soup, title, url)
        out_p = km_dir / fname
        out_p.write_text(md_text, encoding="utf-8")
        km_files.append(
            {
                "filename": fname,
                "url": url,
                "bytes": out_p.stat().st_size,
                "sha256": hashlib.sha256(out_p.read_bytes()).hexdigest(),
            }
        )

    rh_manifest = {
        "quintilian": q_stats,
        "kyiv_mohyla": km_files,
        "lexicon_count": len(QUINTILIAN_LEXICON),
        "attestation": create_quipu_attestation(
            json.dumps({"q": q_stats, "km": km_files}, sort_keys=True, ensure_ascii=False),
            signer="eloquence.rhetoric_canons",
        ),
    }
    (eloq / "rhetoric_canons" / "archive" / "manifest.json").write_text(
        json.dumps(rh_manifest, indent=2, ensure_ascii=False) + "\n",
        encoding="utf-8",
    )

    # 3. Izbornyk Linguistics (inmovozn.htm)
    lg_dir = eloq / "linguistics" / "archive"
    lg_dir.mkdir(parents=True, exist_ok=True)
    inmovozn_url = "http://litopys.org.ua/links/inmovozn.htm"
    _raw_html, lg_soup = _fetch_litopys_page(inmovozn_url)
    (lg_dir / "izbornyk_inmovozn_raw.md").write_text(
        _html_to_clean_md(lg_soup, "Izbornyk -- Movoznavstvo (links/inmovozn.htm)", inmovozn_url),
        encoding="utf-8",
    )

    entries: list[dict[str, str]] = []
    seen_urls: set[str] = set()
    for a_tag in lg_soup.find_all("a", href=True):
        href = str(a_tag["href"]).strip()
        label = _WS_COLLAPSE_RE.sub(" ", a_tag.get_text()).strip()
        if not label or len(label) < 4 or href.startswith("#"):
            continue
        full_url = href if href.startswith("http") else f"http://litopys.org.ua/links/{href.lstrip('./')}"
        if full_url in seen_urls:
            continue
        seen_urls.add(full_url)
        entries.append({"title": label, "url": full_url})

    catalog_obj = {
        "source_url": inmovozn_url,
        "count": len(entries),
        "entries": entries,
    }
    (lg_dir / "inmovozn_parsed_catalog.json").write_text(
        json.dumps(catalog_obj, indent=2, ensure_ascii=False) + "\n",
        encoding="utf-8",
    )
    lg_manifest = {
        "source_url": inmovozn_url,
        "entries_count": len(entries),
        "raw_md_sha256": hashlib.sha256((lg_dir / "izbornyk_inmovozn_raw.md").read_bytes()).hexdigest(),
        "attestation": create_quipu_attestation(
            json.dumps(catalog_obj, sort_keys=True, ensure_ascii=False),
            signer="eloquence.linguistics",
        ),
    }
    (lg_dir / "manifest.json").write_text(
        json.dumps(lg_manifest, indent=2, ensure_ascii=False) + "\n",
        encoding="utf-8",
    )

    return {
        "passed": True,
        "quintilian": q_stats,
        "kyiv_mohyla_files": len(km_files),
        "inmovozn_entries": len(entries),
        "lexicon_terms": len(QUINTILIAN_LEXICON),
    }


def main(argv: Sequence[str] | None = None) -> int:
    parser = argparse.ArgumentParser(description="Ingest Quintilian, Kyiv-Mohyla, and Izbornyk linguistics.")
    sub = parser.add_subparsers(dest="cmd", required=True)
    sub.add_parser("ingest-all", help="Ingest all local Quintilian and litopys.org.ua corpora.")
    p_term = sub.add_parser("lookup-quintilian-term", help="Resolve Latin/UK/EN Quintilian term.")
    p_term.add_argument("term")

    args = parser.parse_args(list(argv) if argv is not None else None)
    if args.cmd == "ingest-all":
        print(json.dumps(ingest_all(), indent=2, ensure_ascii=False))
        return 0
    if args.cmd == "lookup-quintilian-term":
        res = lookup_quintilian_term(args.term)
        print(json.dumps(res, indent=2, ensure_ascii=False))
        return 0 if res["found"] else 1
    return 1


if __name__ == "__main__":
    raise SystemExit(main())
