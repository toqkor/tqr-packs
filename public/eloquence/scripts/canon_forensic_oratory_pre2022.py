"""World Forensic Orators & Courtroom Advocacy Canon (<= 2022) for domain:eloquence (CAT-11)."""

from __future__ import annotations

import hashlib
import json
import logging
import os
import subprocess
import tempfile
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
    from .sync_communication_library import (
        COMMUNICATION_LIBRARY_DIR,
        PANDOC_BIN,
        validate_book_bytes,
    )
except ImportError:
    from sync_communication_library import (
        COMMUNICATION_LIBRARY_DIR,
        PANDOC_BIN,
        validate_book_bytes,
    )
try:
    from ._tqr_compat import download_verified_book, resolve_tqr_home
except ImportError:
    from _tqr_compat import download_verified_book, resolve_tqr_home

REQUEST_TIMEOUT_S = 25
MIN_BOOK_BYTES = 10_000
MAX_BOOK_BYTES = 80_000_000

HEADERS: dict[str, str] = {
    "User-Agent": (
        "Mozilla/5.0 (X11; Linux x86_64) AppleWebKit/537.36 "
        "(KHTML, like Gecko) Chrome/131.0.0.0 Safari/537.36"
    ),
    "Accept": "application/epub+zip,application/pdf,application/json,text/html,*/*;q=0.8",
    "Accept-Language": "uk-UA,uk;q=0.9,en-US;q=0.8,en;q=0.7",
}

FORENSIC_CATALOG_ENTRIES: list[dict[str, Any]] = [
    # --- OPEN-ACCESS WORLD FORENSIC ORATORS & ADVOCACY CANON (<= 2022) ---
    {
        "id": "fo_wellman_art_of_cross_examination_1903_en",
        "title": "The Art of Cross-Examination",
        "author": "Francis L. Wellman",
        "lang": "en",
        "hearts": 3,
        "pub_year": 1903,
        "in_reading_list": False,
        "category": "CAT-11",
        "targets": ["debate_qa", "speech", "book"],
        "local_rel": "Nauka spilkuvannya/FO_Wellman_Art_of_Cross_Examination_1905_en.pdf",
        "dest_filename": "FO_Wellman_Art_of_Cross_Examination_1905_en.pdf",
        "source_type": "archive",
        "archive_id": "artofcrossexami00well",
        "archive_file": "artofcrossexami00well.pdf",
        "notes": "Klasychnyy traktat Frensisa Vellmana pro mystetstvo perekhresnoho dopytu ta vykryttya falshyvykh svidchen (1903/1905).",
    },
    {
        "id": "fo_wellman_day_in_court_1910_en",
        "title": "Day in Court, or, The Subtle Arts of Great Advocates",
        "author": "Francis L. Wellman",
        "lang": "en",
        "hearts": 2,
        "pub_year": 1910,
        "in_reading_list": False,
        "category": "CAT-11",
        "targets": ["speech", "debate_qa", "book"],
        "local_rel": "Nauka spilkuvannya/FO_Wellman_Day_in_Court_1910_en.epub",
        "dest_filename": "FO_Wellman_Day_in_Court_1910_en.epub",
        "source_type": "archive",
        "archive_id": "cu31924018780738",
        "archive_file": "cu31924018780738.epub",
        "notes": "Anatomiya sudovoho dnya, vyboru prysyazhnykh, vstupnoyi ta zaklyuchnoyi promov velykykh advokativ (1910).",
    },
    {
        "id": "fo_erskine_speeches_at_the_bar_en",
        "title": "Speeches of Thomas Lord Erskine, While at the Bar",
        "author": "Thomas Erskine (Lord Erskine)",
        "lang": "en",
        "hearts": 3,
        "pub_year": 1870,
        "in_reading_list": False,
        "category": "CAT-11",
        "targets": ["speech", "debate_qa", "book"],
        "local_rel": "Nauka spilkuvannya/FO_Erskine_Speeches_at_the_Bar_1870_en.pdf",
        "dest_filename": "FO_Erskine_Speeches_at_the_Bar_1870_en.pdf",
        "source_type": "archive",
        "archive_id": "speechesthomasl00walfgoog",
        "archive_file": "speechesthomasl00walfgoog_text.pdf",
        "notes": "Sudovi promovy lorda Erskina na zakhyst svobody slova, sudu prysyazhnykh ta konstytutsiynykh prav u Brytaniyi.",
    },
    {
        "id": "fo_curran_speeches_en",
        "title": "Speeches of John Philpot Curran, While at the Bar",
        "author": "John Philpot Curran",
        "lang": "en",
        "hearts": 2,
        "pub_year": 1872,
        "in_reading_list": False,
        "category": "CAT-11",
        "targets": ["speech", "debate_qa", "book"],
        "local_rel": "Nauka spilkuvannya/FO_Curran_Speeches_at_the_Bar_1872_en.pdf",
        "dest_filename": "FO_Curran_Speeches_at_the_Bar_1872_en.pdf",
        "source_type": "archive",
        "archive_id": "cu31924024627352",
        "archive_file": "cu31924024627352.pdf",
        "notes": "Znamenyti zakhysni promovy irlandskoho sudovoho oratora Dzhona Filpota Kerrana.",
    },
    {
        "id": "fo_darrow_pleas_and_arguments_en",
        "title": "Plea of Clarence Darrow in His Own Defense to the Jury (Los Angeles, August 1912)",
        "author": "Clarence Darrow",
        "lang": "en",
        "hearts": 3,
        "pub_year": 1912,
        "in_reading_list": False,
        "category": "CAT-11",
        "targets": ["speech", "debate_qa", "article"],
        "local_rel": "Nauka spilkuvannya/FO_Darrow_Plea_in_Own_Defense_1912_en.pdf",
        "dest_filename": "FO_Darrow_Plea_in_Own_Defense_1912_en.pdf",
        "source_type": "archive",
        "archive_id": "2917193.0001.001.umich.edu",
        "archive_file": "2917193.0001.001.umich.edu.pdf",
        "notes": "Klasychna zakhysna promova Klarensa Darrou pered sudom prysyazhnykh u Los-Andzhelesi (1912).",
    },
    {
        "id": "fo_webster_great_speeches_1879_en",
        "title": "The Great Speeches and Orations of Daniel Webster",
        "author": "Daniel Webster",
        "lang": "en",
        "hearts": 3,
        "pub_year": 1879,
        "in_reading_list": False,
        "category": "CAT-11",
        "targets": ["speech", "book", "article"],
        "local_rel": "Nauka spilkuvannya/FO_Webster_Great_Speeches_1879_en.pdf",
        "dest_filename": "FO_Webster_Great_Speeches_1879_en.pdf",
        "source_type": "archive",
        "archive_id": "greatspeechesorat00webs",
        "archive_file": "greatspeechesorat00webs.pdf",
        "notes": "Zibrannya velykykh sudovykh ta parlamentskykh promov Deniela Vebstera (Dartmutska sprava, sprava Vayta, 1879).",
    },
    {
        "id": "fo_choate_addresses_and_orations_1878_en",
        "title": "Addresses and Orations of Rufus Choate",
        "author": "Rufus Choate",
        "lang": "en",
        "hearts": 2,
        "pub_year": 1878,
        "in_reading_list": False,
        "category": "CAT-11",
        "targets": ["speech", "book"],
        "local_rel": "Nauka spilkuvannya/FO_Choate_Addresses_and_Orations_1878_en.pdf",
        "dest_filename": "FO_Choate_Addresses_and_Orations_1878_en.pdf",
        "source_type": "archive",
        "archive_id": "addressesandora04choagoog",
        "archive_file": "addressesandora04choagoog.pdf",
        "notes": "Promovy Rufusa Chouta -- maystra amerykanskoho sudovoho ta urochystoho krasnomovstva XIX st. (1878).",
    },
    {
        "id": "fo_cicero_select_orations_yonge_en",
        "title": "The Orations of Marcus Tullius Cicero (Literally Translated by C. D. Yonge)",
        "author": "Marcus Tullius Cicero (tr. C. D. Yonge)",
        "lang": "en",
        "hearts": 3,
        "pub_year": 1867,
        "in_reading_list": False,
        "category": "CAT-11",
        "targets": ["speech", "debate_qa", "book"],
        "local_rel": "Nauka spilkuvannya/FO_Cicero_Orations_Yonge_1867_en.epub",
        "dest_filename": "FO_Cicero_Orations_Yonge_1867_en.epub",
        "source_type": "archive",
        "archive_id": "orationsofmarcus03cice",
        "archive_file": "orationsofmarcus03cice.epub",
        "notes": "Sudovi ta politychni promovy Tsytserona u klasychnomu perekladi Ch. D. Yonha.",
    },
    {
        "id": "fo_lysias_orations_en",
        "title": "Select Orations of Lysias",
        "author": "Lysias",
        "lang": "en",
        "hearts": 2,
        "pub_year": 1876,
        "in_reading_list": False,
        "category": "CAT-11",
        "targets": ["speech", "debate_qa", "book"],
        "local_rel": "Nauka spilkuvannya/FO_Lysias_Select_Orations_1876_en.pdf",
        "dest_filename": "FO_Lysias_Select_Orations_1876_en.pdf",
        "source_type": "archive",
        "archive_id": "selectorationsl03lysigoog",
        "archive_file": "selectorationsl03lysigoog.pdf",
        "notes": "Vybrani sudovi promovy afinskoho lohohrafa Lisiya -- etalon prostoty, yasnosti ta etopeyi.",
    },
    {
        "id": "fo_forsyth_hortensius_advocate_1879_en",
        "title": "Hortensius: An Historical Essay on the Office and Duties of an Advocate",
        "author": "William Forsyth",
        "lang": "en",
        "hearts": 2,
        "pub_year": 1879,
        "in_reading_list": False,
        "category": "CAT-11",
        "targets": ["speech", "article", "book"],
        "local_rel": "Nauka spilkuvannya/FO_Forsyth_Hortensius_Advocate_1879_en.epub",
        "dest_filename": "FO_Forsyth_Hortensius_Advocate_1879_en.epub",
        "source_type": "archive",
        "archive_id": "hortensiusoradv00forsgoog",
        "archive_file": "hortensiusoradv00forsgoog.epub",
        "notes": "Istoryko-rytorychnyy narys pro poklykannya, etyku ta mystetstvo advokata vid antychnosti do XIX st. (1879).",
    },
    {
        "id": "fo_harris_hints_on_advocacy_1880_en",
        "title": "Hints on Advocacy: Intended for Practitioners in Civil and Criminal Courts",
        "author": "Richard Harris",
        "lang": "en",
        "hearts": 3,
        "pub_year": 1880,
        "in_reading_list": False,
        "category": "CAT-11",
        "targets": ["debate_qa", "speech", "book"],
        "local_rel": "Nauka spilkuvannya/FO_Harris_Hints_on_Advocacy_1880_en.epub",
        "dest_filename": "FO_Harris_Hints_on_Advocacy_1880_en.epub",
        "source_type": "archive",
        "archive_id": "hintsonadvocacy00harrgoog",
        "archive_file": "hintsonadvocacy00harrgoog.epub",
        "notes": "Praktychnyy posibnyk Richarda Harrisa z taktyky dopytu svidkiv, vidkryttya spravy ta finalnoyi promovy (1880).",
    },
    {
        "id": "fo_elliott_work_of_the_advocate_1888_en",
        "title": "The Work of the Advocate: A Practical Treatise",
        "author": "Byron K. Elliott, William F. Elliott",
        "lang": "en",
        "hearts": 2,
        "pub_year": 1888,
        "in_reading_list": False,
        "category": "CAT-11",
        "targets": ["debate_qa", "speech", "book"],
        "local_rel": "Nauka spilkuvannya/FO_Elliott_Work_of_the_Advocate_1888_en.pdf",
        "dest_filename": "FO_Elliott_Work_of_the_Advocate_1888_en.pdf",
        "source_type": "archive",
        "archive_id": "workofadvocatepr00elliuoft",
        "archive_file": "workofadvocatepr00elliuoft.pdf",
        "notes": "Systematychnyy posibnyk z pidhotovky do protsesu, pravyl dopytu svidkiv i arhumentatsiyi faktiv ta prava (1888).",
    },
    {
        "id": "fo_birkenhead_famous_trials_1926_en",
        "title": "Famous Trials of History",
        "author": "Lord Birkenhead (F. E. Smith)",
        "lang": "en",
        "hearts": 2,
        "pub_year": 1926,
        "in_reading_list": False,
        "category": "CAT-11",
        "targets": ["speech", "article", "book"],
        "local_rel": "Nauka spilkuvannya/FO_Birkenhead_Famous_Trials_1926_en.epub",
        "dest_filename": "FO_Birkenhead_Famous_Trials_1926_en.epub",
        "source_type": "archive",
        "archive_id": "famoustrialsofhi00birk",
        "archive_file": "famoustrialsofhi00birk.epub",
        "notes": "Analiz znamenytykh istorychnykh sudovykh protsesiv vid lorda Birkenheda (1926).",
    },
    {
        "id": "fo_spasovich_sudebnye_rechi_ru",
        "title": "Sochynenyya. Tom 5: Sudebnye rechy (1867-1874)",
        "author": "V. D. Spasovych",
        "lang": "ru",
        "hearts": 3,
        "pub_year": 1913,
        "in_reading_list": False,
        "category": "CAT-11",
        "targets": ["speech", "debate_qa", "book"],
        "local_rel": "Nauka spilkuvannya/FO_Spasovich_Sudebnye_Rechi_T5_1913_ru.pdf",
        "dest_filename": "FO_Spasovich_Sudebnye_Rechi_T5_1913_ru.pdf",
        "source_type": "archive",
        "archive_id": "spasovichvdsochinenijaspb1913t549",
        "archive_file": "spasovichvdsochinenijaspb1913t549.pdf",
        "notes": "Zibrannya sudovykh promov V. D. Spasovycha -- [korolya advokatury] ta maystra psykholohichnoyi rekonstruktsiyi (1913).",
    },
    {
        "id": "fo_robert_henri_great_trials_1923",
        "title": "Les Grands Proces de l'Histoire",
        "author": "Henri-Robert",
        "lang": "fr",
        "hearts": 2,
        "pub_year": 1928,
        "in_reading_list": False,
        "category": "CAT-11",
        "targets": ["speech", "article", "book"],
        "local_rel": "Nauka spilkuvannya/FO_Robert_Henri_Les_Grands_Proces_1928_fr.pdf",
        "dest_filename": "FO_Robert_Henri_Les_Grands_Proces_1928_fr.pdf",
        "source_type": "archive",
        "archive_id": "bwb_S0-BSD-549",
        "archive_file": "bwb_S0-BSD-549.pdf",
        "notes": "Istorychni sudovi protsesy ta oratorska maysternist frantsuzkoyi advokatury u vykladi Anri-Robera.",
    },
    {
        "id": "fo_jackson_nuremberg_opening_1946_en",
        "title": "Opening Statement before the International Military Tribunal (Nuremberg, November 21, 1945)",
        "author": "Robert H. Jackson",
        "lang": "en",
        "hearts": 3,
        "pub_year": 1945,
        "in_reading_list": False,
        "category": "CAT-11",
        "targets": ["speech", "rfc_adr_memo", "article"],
        "local_rel": "Nauka spilkuvannya/FO_Jackson_Nuremberg_Opening_Statement_1945_en.epub",
        "dest_filename": "FO_Jackson_Nuremberg_Opening_Statement_1945_en.epub",
        "source_type": "html_pandoc",
        "urls": [
            "https://avalon.law.yale.edu/imt/11-21-45.asp",
            "https://avalon.law.yale.edu/imt/sob2101.asp",
            "https://www.roberthjackson.org/speech-and-writing/opening-statement-before-the-international-military-tribunal/",
        ],
        "notes": "Vstupna promova Roberta H. Dzheksona na Nyurnberzkomu trybunali -- vzirets mizhnarodnoyi sudovoyi arhumentatsiyi (1945).",
    },
    {
        "id": "fo_georgizova_sudova_rytoryka_2015_uk",
        "title": "Navchalno-metodychnyy posibnyk z dystsypliny [Sudova rytoryka]",
        "author": "I. L. Heorhizova",
        "lang": "uk",
        "hearts": 1,
        "pub_year": 2015,
        "in_reading_list": False,
        "category": "CAT-11",
        "targets": ["speech", "debate_qa", "book"],
        "local_rel": "Nauka spilkuvannya/FO_Georgizova_Sudova_Rytoryka_2015_uk.pdf",
        "dest_filename": "FO_Georgizova_Sudova_Rytoryka_2015_uk.pdf",
        "source_type": "direct_pdf",
        "urls": [
            "http://eprints.cdu.edu.ua/431/1/Binder1.pdf",
            "https://eprints.cdu.edu.ua/431/1/Binder1.pdf",
        ],
        "notes": "Ukrayinskyy navchalno-metodychnyy posibnyk z sudovoyi rytoryky (ChNU im. B. Khmelnytskoho, 2015).",
    },
    {
        "id": "fo_ukhach_sudova_rytoryka_uk",
        "title": "Sudova rytoryka: navchalnyy posibnyk (oporni konspekty lektsiy)",
        "author": "V. Z. Ukhach",
        "lang": "uk",
        "hearts": 2,
        "pub_year": 2017,
        "in_reading_list": False,
        "category": "CAT-11",
        "targets": ["speech", "debate_qa", "book"],
        "local_rel": "Nauka spilkuvannya/FO_Ukhach_Sudova_Rytoryka_2017_uk.pdf",
        "dest_filename": "FO_Ukhach_Sudova_Rytoryka_2017_uk.pdf",
        "source_type": "direct_pdf",
        "urls": [
            "https://dspace.wunu.edu.ua/bitstreams/105823ab-e5b6-4194-aa39-acf202d9406c/download",
        ],
        "notes": "Ukrayinskyy navchalnyy posibnyk V. Z. Ukhacha z teoriyi sudovoho krasnomovstva ta promov obvynuvacha y zakhysnyka (ZUNU).",
    },
    # --- CATALOGED WORLD FORENSIC ORATORY CANON (<= 2022, PENDING/REFERENCE) ---
    {
        "id": "fo_andreevskiy_zashchititelnye_rechi_ru",
        "title": "Zashchytytelnye rechy",
        "author": "S. A. Andreevskyy",
        "lang": "ru",
        "hearts": 2,
        "pub_year": 1898,
        "in_reading_list": False,
        "category": "CAT-11",
        "targets": ["speech", "debate_qa", "book"],
        "local_rel": None,
        "dest_filename": "FO_Andreevskiy_Zashchititelnye_Rechi_1898_ru.pdf",
        "source_type": "catalog_only",
        "notes": "Psykholohichnyy portret pidsudnoho ta literaturna maysternist sudovoho zakhystu S. A. Andreyevskoho (1898).",
    },
    {
        "id": "fo_karabchevskiy_rechi_ru",
        "title": "Rechy (1882-1914)",
        "author": "N. P. Karabchevskyy",
        "lang": "ru",
        "hearts": 2,
        "pub_year": 1916,
        "in_reading_list": False,
        "category": "CAT-11",
        "targets": ["speech", "debate_qa", "book"],
        "local_rel": None,
        "dest_filename": "FO_Karabchevskiy_Rechi_1916_ru.pdf",
        "source_type": "catalog_only",
        "notes": "Protsesualni zakhysni promovy ta blyskucha polemika M. P. Karabchevskoho (sprava Beylisa ta in.).",
    },
    {
        "id": "fo_scalia_garner_making_your_case_2008",
        "title": "Making Your Case: The Art of Persuading Judges",
        "author": "Antonin Scalia, Bryan A. Garner",
        "lang": "en",
        "hearts": 3,
        "pub_year": 2008,
        "in_reading_list": False,
        "category": "CAT-11",
        "targets": ["speech", "debate_qa", "rfc_adr_memo"],
        "local_rel": None,
        "dest_filename": "FO_Scalia_Garner_Making_Your_Case_2008_en.epub",
        "source_type": "catalog_only",
        "notes": "115 tez Antonina Skaliyi ta Brayana Harnera pro perekonannya suddiv u pysmovykh memorandumakh ta usnykh debatakh (2008).",
    },
    {
        "id": "fo_spence_win_your_case_2005",
        "title": "Win Your Case: How to Present, Persuade, and Prevail--Every Place, Every Time",
        "author": "Gerry Spence",
        "lang": "en",
        "hearts": 2,
        "pub_year": 2005,
        "in_reading_list": False,
        "category": "CAT-11",
        "targets": ["speech", "debate_qa", "negotiation"],
        "local_rel": None,
        "dest_filename": "FO_Spence_Win_Your_Case_2005_en.epub",
        "source_type": "catalog_only",
        "notes": "Metod storitelinhu ta emotsiynoyi pravdyvosty u sudovykh promovakh vid lehendarnoho advokata Dzherri Spensa (2005).",
    },
    {
        "id": "fo_darrow_attorney_for_the_damned_1957",
        "title": "Attorney for the Damned: Clarence Darrow in the Courtroom",
        "author": "Clarence Darrow (ed. Arthur Weinberg)",
        "lang": "en",
        "hearts": 3,
        "pub_year": 1957,
        "in_reading_list": False,
        "category": "CAT-11",
        "targets": ["speech", "debate_qa", "book"],
        "local_rel": None,
        "dest_filename": "FO_Darrow_Attorney_for_the_Damned_1957_en.epub",
        "source_type": "catalog_only",
        "notes": "Antolohiya nayvydatnishykh promov Klarensa Darrou (Leopold i Loeb, Sprava Skoupsa ta in., 1957).",
    },
    {
        "id": "fo_floriot_sudebnye_oshibki_1968",
        "title": "Sudebnye oshybky (Les Erreurs judiciaires)",
        "author": "Rene Floriot",
        "lang": "ru",
        "hearts": 2,
        "pub_year": 1968,
        "in_reading_list": False,
        "category": "CAT-11",
        "targets": ["debate_qa", "article", "book"],
        "local_rel": None,
        "dest_filename": "FO_Floriot_Sudebnye_Oshibki_1968_ru.epub",
        "source_type": "catalog_only",
        "notes": "Analiz kohnityvnykh ta protsesualnykh pastok, shcho pryzvodyat do sudovykh pomylok, vid metra frantsuzkoyi advokatury Rene Florio (1968).",
    },
    {
        "id": "fo_younger_ten_commandments_cross_examination_1976",
        "title": "The Ten Commandments of Cross-Examination",
        "author": "Irving Younger",
        "lang": "en",
        "hearts": 3,
        "pub_year": 1976,
        "in_reading_list": False,
        "category": "CAT-11",
        "targets": ["debate_qa", "speech"],
        "local_rel": None,
        "dest_filename": "FO_Younger_Ten_Commandments_Cross_Examination_1976_en.pdf",
        "source_type": "catalog_only",
        "notes": "Desyat kanonichnykh pravyl perekhresnoho dopytu Irvinha Yanhera (korotki pytannya, prosti slova, lyshe providni pytannya, ne stav zayvoho zapytannya, 1976).",
    },
]


def _html_to_epub(urls: list[str], dest: Path, title: str, author: str) -> dict[str, Any] | None:
    if not PANDOC_BIN.is_file():
        return None
    for url in urls:
        try:
            resp = requests.get(url, headers=HEADERS, timeout=REQUEST_TIMEOUT_S, allow_redirects=True)
            if resp.status_code != 200 or len(resp.content) < 5_000:
                continue
            soup = BeautifulSoup(resp.text, "html.parser")
            for tag in soup(["script", "style", "nav", "header", "footer"]):
                tag.decompose()
            body_html = str(soup.body or soup)
            with tempfile.TemporaryDirectory(prefix="fo_pandoc_") as tmpdir:
                tmp = Path(tmpdir)
                html_file = tmp / "source.html"
                out_epub = tmp / "out.epub"
                html_file.write_text(
                    f"<html><head><meta charset='utf-8'><title>{title}</title></head><body>{body_html}</body></html>",
                    encoding="utf-8",
                )
                proc = subprocess.run(
                    [
                        str(PANDOC_BIN),
                        str(html_file),
                        "-f",
                        "html",
                        "-t",
                        "epub3",
                        "--metadata",
                        f"title={title}",
                        "--metadata",
                        f"author={author}",
                        "-o",
                        str(out_epub),
                    ],
                    stdin=subprocess.DEVNULL,
                    capture_output=True,
                    text=True,
                    timeout=60,
                )
                if proc.returncode != 0 or not out_epub.is_file():
                    continue
                data = out_epub.read_bytes()
                meta = validate_book_bytes(data, ".epub")
                part = dest.with_name(dest.name + ".part")
                part.write_bytes(data)
                os.replace(part, dest)
                return {
                    "filename": dest.name,
                    "sha256": hashlib.sha256(data).hexdigest(),
                    "bytes": len(data),
                    "resolved_url": resp.url,
                    **meta,
                }
        except (requests.RequestException, subprocess.SubprocessError, OSError, ValueError) as exc:
            logging.getLogger(__name__).warning("HTML-to-EPUB failed for %s: %s", url, exc)
            continue
    return None


def _check_pdf_year_cutoff(pdf_path: Path, max_year: int = 2022) -> bool:
    """Verify PDF metadata/first pages do not indicate post-2022 publication."""
    try:
        with fitz.open(pdf_path) as doc:
            meta_date = (doc.metadata or {}).get("creationDate", "")
            first_text = "\n".join(doc[i].get_text("text") for i in range(min(3, len(doc))))
            for yr in ("2023", "2024", "2025", "2026"):
                if yr in first_text and not any(str(y) in first_text for y in range(2010, max_year + 1)):
                    return False
                if meta_date.startswith(f"D:{yr}") and not any(str(y) in first_text for y in range(2010, max_year + 1)):
                    return False
        return True
    except (OSError, RuntimeError, ValueError) as exc:
        logging.getLogger(__name__).warning("PDF year cutoff check failed for %s: %s", pdf_path, exc)
        return True


def fetch_forensic_canon(dest_dir: Path = COMMUNICATION_LIBRARY_DIR) -> Path:
    """Download & validate open-access World Forensic Orators (<= 2022) and write DOWNLOADED_FORENSIC.json."""
    _ = resolve_tqr_home()
    dest_dir.mkdir(parents=True, exist_ok=True)
    records: list[dict[str, Any]] = []

    for entry in FORENSIC_CATALOG_ENTRIES:
        assert entry["id"].startswith("fo_"), f"Invalid ID prefix: {entry['id']}"
        assert entry["category"] == "CAT-11", f"Invalid category: {entry['category']}"
        assert entry["pub_year"] <= 2022, f"Year cutoff violated: {entry['id']}"
        assert entry["in_reading_list"] is False

        src_type = entry.get("source_type", "catalog_only")
        if src_type == "catalog_only":
            records.append({
                "id": entry["id"],
                "title": entry["title"],
                "author": entry["author"],
                "lang": entry["lang"],
                "pub_year": entry["pub_year"],
                "status": "catalog_only",
            })
            continue

        dest = dest_dir / entry["dest_filename"]
        if dest.is_file():
            records.append({
                "id": entry["id"],
                "title": entry["title"],
                "author": entry["author"],
                "lang": entry["lang"],
                "pub_year": entry["pub_year"],
                "actual_filename": dest.name,
                "status": "already_exists",
            })
            print(f"[EXISTS] {dest.name}")
            continue

        info: dict[str, Any] | None = None
        if src_type == "archive":
            ident = entry["archive_id"]
            fname = entry["archive_file"]
            dl_url = f"https://archive.org/download/{ident}/{fname}"
            info = download_verified_book(
                dl_url,
                dest,
                Path(fname).suffix,
                headers=HEADERS,
                validator=validate_book_bytes,
                timeout=REQUEST_TIMEOUT_S,
                min_bytes=MIN_BOOK_BYTES,
                max_bytes=MAX_BOOK_BYTES,
                min_pages=5,
            )
        elif src_type == "html_pandoc":
            info = _html_to_epub(entry["urls"], dest, entry["title"], entry["author"])
        elif src_type == "direct_pdf":
            for url in entry["urls"]:
                info = download_verified_book(
                    url,
                    dest,
                    ".pdf",
                    headers=HEADERS,
                    validator=validate_book_bytes,
                    timeout=REQUEST_TIMEOUT_S,
                    min_bytes=MIN_BOOK_BYTES,
                    max_bytes=MAX_BOOK_BYTES,
                    min_pages=5,
                )
                if info:
                    if not _check_pdf_year_cutoff(dest, max_year=2022):
                        dest.unlink(missing_ok=True)
                        info = None
                        continue
                    break

        if info:
            records.append({
                "id": entry["id"],
                "title": entry["title"],
                "author": entry["author"],
                "lang": entry["lang"],
                "pub_year": entry["pub_year"],
                "actual_filename": info["filename"],
                "source_url": info["resolved_url"],
                "sha256": info["sha256"],
                "bytes": info["bytes"],
                "status": "downloaded",
            })
            print(f"[OK] {info['filename']} ({info['bytes'] // 1024} KB)")
        else:
            records.append({
                "id": entry["id"],
                "title": entry["title"],
                "author": entry["author"],
                "lang": entry["lang"],
                "pub_year": entry["pub_year"],
                "status": "skipped",
            })
            print(f"[SKIP] {entry['dest_filename']}")

    manifest_path = dest_dir / "DOWNLOADED_FORENSIC.json"
    part = manifest_path.with_suffix(".json.part")
    part.write_text(json.dumps(records, indent=2, ensure_ascii=False) + "\n", encoding="utf-8")
    os.replace(part, manifest_path)
    print(f"\nWrote {len(records)} records -> {manifest_path}")
    return manifest_path


if __name__ == "__main__":
    fetch_forensic_canon()
