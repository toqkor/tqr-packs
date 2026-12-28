"""World Human Prose Style Canon (<= 2022): catalog entries and open-access downloader."""

from __future__ import annotations

import hashlib
import html as html_lib
import json
import logging
import os
import subprocess
import tempfile
from pathlib import Path
from typing import Any
from urllib.parse import urljoin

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
    from ._tqr_compat import resolve_tqr_home
except ImportError:
    from _tqr_compat import resolve_tqr_home

REQUEST_TIMEOUT_S = 25
MIN_BOOK_BYTES = 12_000
MAX_BOOK_BYTES = 80_000_000

HEADERS: dict[str, str] = {
    "User-Agent": (
        "Mozilla/5.0 (X11; Linux x86_64) AppleWebKit/537.36 "
        "(KHTML, like Gecko) Chrome/131.0.0.0 Safari/537.36"
    ),
    "Accept": "application/pdf,application/epub+zip,application/json,text/html,*/*;q=0.8",
    "Accept-Language": "uk-UA,uk;q=0.9,en-US;q=0.8,en;q=0.7",
}

PAUL_GRAHAM_ESSAYS: list[tuple[str, str]] = [
    ("Write Simply", "https://paulgraham.com/simply.html"),
    ("Write Like You Talk", "https://paulgraham.com/talk.html"),
    ("Putting Ideas into Words", "https://paulgraham.com/words.html"),
    ("How to Write Usefully", "https://paulgraham.com/useful.html"),
    ("Writing, Briefly", "https://paulgraham.com/writing44.html"),
]


HUMAN_WRITING_TARGETS: list[dict[str, Any]] = [
    # --- Ukrainian living-language canon (<= 2022) ---
    {
        "id": "hw_kurylo_uvahy_do_ukrainskoi_movy_1925_uk",
        "title": "Uvahy do suchasnoyi ukrayinskoyi literaturnoyi movy",
        "author": "Olena Kurylo",
        "lang": "uk",
        "hearts": 3,
        "pub_year": 1925,
        "category": "CAT-12",
        "dest_filename": "HW_Kurylo_Olena_Uvahy_do_ukrainskoi_movy_1925_uk.pdf",
        "targets": ["article", "book", "speech", "email"],
        "archive_ids": ["KuryloO"],
        "archive_query": 'title:"Uvahy do suchasnoyi" OR creator:"Kurylo" AND mediatype:texts AND year:[1920 TO 2022]',
        "direct_urls": [
            "https://vertexaisearch.cloud.google.com/grounding-api-redirect/AUZIYQHBKFvyatqFTMSFwDHrX6geboxwTof3R-nqaAe6g25R0g6n9uSMB4TIVQdc2UwRCNqIB8Ztxj-42vXESQv-dPNMgJjfNM-tLf6ju2rHeL7vdwWE1KIfOAC7dQ==",
            "https://vertexaisearch.cloud.google.com/grounding-api-redirect/AUZIYQE5kpz57xIzQbypAZJwVYb1gJy1_ylRnf9-iXhYZxEhMpQZNcfvToslogXGI0PYz195mx7UswUS-zC4Tt5OIUzha-_PuNKF2pGvxpytFPs25fvu2JofRRLgPyTLe0bmDBL8fyroSMhT8wyDx9zskpd179vC7clQAHDtjMncxGSjz9tSSG5jP2Lwvmx1gEM=",
            "https://diasporiana.org.ua/movoznavstvo/kurilo-o-uvagi-do-suchasnoyi-ukrayinskoyi-literaturnoyi-movi/",
        ],
        "notes": "Fundamentalnyy posibnyk 1925 r. z pytomoho ukrayinskoho syntaksysu, pasyvnykh konstruktsiy, diyeslivnoho keruvannya ta unyknennya kantselyaryzmiv.",
    },
    {
        "id": "hw_ohiyenko_ukrainskyi_stylistychnyi_slovnyk_1924_uk",
        "title": "Ukrayinskyy stylistychnyy slovnyk",
        "author": "Ivan Ohiyenko",
        "lang": "uk",
        "hearts": 3,
        "pub_year": 1924,
        "category": "CAT-12",
        "dest_filename": "HW_Ohiyenko_Ivan_Ukrainskyi_stylistychnyi_slovnyk_1924_uk.pdf",
        "targets": ["article", "book", "speech", "email"],
        "archive_ids": ["ukrayins-kyy-stylistychnyy-slovnyk"],
        "archive_query": 'title:"Ukrayinskyy stylistychnyy slovnyk" AND mediatype:texts AND year:[1924 TO 2022]',
        "direct_urls": [
            "https://vertexaisearch.cloud.google.com/grounding-api-redirect/AUZIYQEd9gxHAWqQrSzhGuO-dD59rr6NKRK4zpPtKpqmdq9VC7fX402Hk5c4Yto-iPg4lKG0qtAdS06FGPqcHwvoKwqPtoDGN6ef2Lw17cpJHZgz1A5O--sqMotD0rfTJUhJ-A==",
            "https://vertexaisearch.cloud.google.com/grounding-api-redirect/AUZIYQH96NlAMZeg6LSQB1dT7w6t4j6kn-52t_HtFooA_Vax-VjZEH487dzR6rvJvbE5QTtE0CX3UEwSG_8B2psvCWGOScAWlFnlEaJEdb7zJZ88Jqq306zZLpNPQe2oYMmCxWZoTlNynOPPOl1M1YNNZCLMldcc_Y77ghQFEEwHRoiw13F7mcIZ9bbVCy9E6nn885BhyJt0NbM=",
        ],
        "notes": "Stylistychnyy slovnyk 1924 r. z tochnym slovovzhyvannyam, frazeolohiyeyu, mylozvuchnistyu ta rozriznennyam vidtinkiv znachen.",
    },
    {
        "id": "hw_antonenko_davydovych_yak_my_hovorymo_1970_uk",
        "title": "Yak my hovorymo",
        "author": "Borys Antonenko-Davydovych",
        "lang": "uk",
        "hearts": 3,
        "pub_year": 1970,
        "category": "CAT-12",
        "dest_filename": "HW_Antonenko_Davydovych_Yak_my_hovorymo_1970_uk.pdf",
        "targets": ["article", "book", "speech", "email", "social_media_post"],
        "archive_ids": [],
        "archive_query": 'title:"Yak my hovorymo" AND mediatype:texts AND year:[1970 TO 2022]',
        "direct_urls": [
            "https://vertexaisearch.cloud.google.com/grounding-api-redirect/AUZIYQGQ4TckTruBrFx2QfsKd_lboUx1_oKLUpYl0-0VCGf0T6ECWjKsq_KVXOHvN8xjaozV2ZJrMsPy1d06e0jFRWP2qfSGX03rs2211kqetWF_ce6vri8dRgA4ZeOOrJJWyA2qHEcWebyCHJpCmxz_afQk4Uncx39qOWGKX_lRe4ToFzZSakl3odFJCO5J",
            "https://diasporiana.org.ua/proza/17347-antonenko-davydovych-b-yak-my-hovorymo/",
        ],
        "notes": "Klasyka zhyvoyi ukrayinskoyi movy (1970): vypravlennya kalok, shtampiv, shtuchnykh konstruktsiy ta povernennya tochnosti y obraznosti.",
    },
    {
        "id": "hw_ponomariv_kultura_slova_2011_uk",
        "title": "Kultura slova: Movnostylistychni porady",
        "author": "Oleksandr Ponomariv",
        "lang": "uk",
        "hearts": 3,
        "pub_year": 2011,
        "category": "CAT-12",
        "dest_filename": "HW_Ponomariv_Oleksandr_Kultura_slova_2011_uk.pdf",
        "targets": ["article", "book", "speech", "email"],
        "archive_ids": [],
        "archive_query": 'title:"Kultura slova" AND "Ponomariv" AND mediatype:texts AND year:[1999 TO 2022]',
        "direct_urls": [
            "https://vertexaisearch.cloud.google.com/grounding-api-redirect/AUZIYQG6V_BiS73Xj51IpNS2PnnxMJ6_6uo8Hr2EpY4pRf_RdlHE3KsEhVliQL_hf0VQ-Ejk3CynPx1jSQo7RgMepIkZi8uxqdNfznOyxqc1rtIYiMqQOT32sflxFKEHdVTC-Cc9ODCAWTF12t-36AViVSygUcJbyOAm_-JVXIlg2mf7my1UPUsRbS1SDVh5xMnnLXUpGa9esEtWnP9Pah0=",
            "https://vertexaisearch.cloud.google.com/grounding-api-redirect/AUZIYQEQpTBINcbM2k-arDPYM6vu3KoSFZKinCQCTB_MQzJYzp-3pR35K7fQBYp270AfpZAYziP5qKq-NOmvNjQTmeNTl0pPTqW9wIdWqvMr0B7v_B683uguUBXXHi5h3o5O8z-qrDUn6NeNUGfmSQHHlzYhkqmcnZXb-MqksFXQ8PZV4eUr_pjvNpsCSV4Yp85O285k9YDA5OOiQ5d1OHY=",
        ],
        "notes": "Movnostylistychni porady (2011): leksychni, hramatychni, naholosovi ta stylistychni normy suchasnoyi ukrayinskoyi literaturnoyi movy.",
    },
    {
        "id": "hw_karavansky_sekrety_ukrainskoi_movy_1994_uk",
        "title": "Sekrety ukrayinskoyi movy",
        "author": "Svyatoslav Karavanskyy",
        "lang": "uk",
        "hearts": 3,
        "pub_year": 1994,
        "category": "CAT-12",
        "dest_filename": "HW_Karavansky_Svyatoslav_Sekrety_ukrainskoi_movy_1994_uk.pdf",
        "targets": ["article", "book", "speech"],
        "archive_ids": [],
        "archive_query": 'title:"Sekrety ukrayinskoyi movy" AND mediatype:texts AND year:[1994 TO 2022]',
        "direct_urls": [
            "https://vertexaisearch.cloud.google.com/grounding-api-redirect/AUZIYQE3aWBan7ZDBTgIMkLqW_45FLM3kU8KwvnyyBzU5N-o_1gwajcKrO0INkMl5ObWEoND44r98ZjrgUR_wR7AKOPsIdufn7TnXR8fR50pshqt5FPr7X-cfJGSEcch",
        ],
        "notes": "Doslidzhennya samobutnosti ukrayinskoyi movy (1994), borotba z asymilyatsiyeyu ta slovnychok pytomoyi leksyky.",
    },
    {
        "id": "hw_nepyivoda_sam_sobi_redaktor_1998_uk",
        "title": "Sam sobi redaktor: Poradnyk z ukrayinskoyi movy",
        "author": "Nataliya Nepyyvoda",
        "lang": "uk",
        "hearts": 3,
        "pub_year": 1998,
        "category": "CAT-12",
        "dest_filename": "HW_Nepyivoda_Nelya_Sam_sobi_redaktor_1998_uk.pdf",
        "targets": ["article", "book", "email", "website"],
        "archive_ids": [],
        "archive_query": 'title:"Sam sobi redaktor" AND mediatype:texts AND year:[1998 TO 2022]',
        "direct_urls": [
            "https://vertexaisearch.cloud.google.com/grounding-api-redirect/AUZIYQE2kGdRe0fCZC-mrMOQobOi9jlOYx4I6i32UD-awSQCX6rO9CJe39ZIUV89nOxOLeEbBS3KBQuED71srjp32xXJ7Qphf7Ay8swvbUwg8uVyrQaIGcRucOdESpA5X3Zl0yqaz3WxSaP8cns2LBAEXJD44aW5GGWO0yMG8SzNWg==",
        ],
        "notes": "Praktychnyy poradnyk iz samoredahuvannya ukrayinskykh tekstiv (1998): tochnist, yasnist, unyknennya typovykh pomylok i kalok.",
    },
    # --- English world style canon (<= 2022) ---
    {
        "id": "hw_strunk_elements_of_style_1918_en",
        "title": "The Elements of Style",
        "author": "William Strunk Jr.",
        "lang": "en",
        "hearts": 3,
        "pub_year": 1918,
        "category": "CAT-12",
        "dest_filename": "HW_Strunk_William_Elements_of_Style_1918_en.pdf",
        "targets": ["article", "book", "email", "website", "speech"],
        "archive_ids": ["theelementsofsty00stru_iv"],
        "archive_query": 'title:"The Elements of Style" AND creator:"Strunk" AND mediatype:texts AND year:[1918 TO 2022]',
        "direct_urls": [],
        "notes": "Zolotyy standart anhliyskoyi stylistyky (1918): 'Omit needless words', aktyvnyy stan, konkretyka i rytm rechennya.",
    },
    {
        "id": "hw_quiller_couch_on_the_art_of_writing_1916_en",
        "title": "On the Art of Writing",
        "author": "Arthur Quiller-Couch",
        "lang": "en",
        "hearts": 3,
        "pub_year": 1916,
        "category": "CAT-12",
        "dest_filename": "HW_Quiller_Couch_Arthur_On_the_Art_of_Writing_1916_en.pdf",
        "targets": ["article", "book", "speech"],
        "archive_ids": ["onartofwriting00quiluoft"],
        "archive_query": 'title:"On the Art of Writing" AND creator:"Quiller-Couch" AND mediatype:texts AND year:[1916 TO 2022]',
        "direct_urls": [],
        "notes": "Kembrydzhski lektsiyi z prozy (1916): viyna proty zharhonu, kantselyarytu ('Murder your darlings') i kultyvuvannya zhyvoho stylyu.",
    },
    {
        "id": "hw_gowers_complete_plain_words_1954_en",
        "title": "The Complete Plain Words",
        "author": "Ernest Gowers",
        "lang": "en",
        "hearts": 3,
        "pub_year": 1954,
        "category": "CAT-12",
        "dest_filename": "HW_Gowers_Ernest_Complete_Plain_Words_1954_en.pdf",
        "targets": ["email", "article", "website", "book"],
        "archive_ids": ["completeplainwor00gowe_0", "CompletePlainWords", "completeplainwor00gowe"],
        "archive_query": 'title:"Plain Words" AND creator:"Gowers" AND mediatype:texts AND year:[1948 TO 2022]',
        "direct_urls": [
            "https://www.fadedpage.com/books/20180877/20180877.epub",
            "https://www.fadedpage.com/showbook.php?pid=20180877",
        ],
        "notes": "Klasyka antykantselyarytu (1954): prosti, tochni y lyudyani slova zamist byurokratychnoyi 'officialese'.",
    },
    {
        "id": "hw_spencer_philosophy_of_style_1852_en",
        "title": "Philosophy of Style",
        "author": "Herbert Spencer",
        "lang": "en",
        "hearts": 3,
        "pub_year": 1852,
        "category": "CAT-12",
        "dest_filename": "HW_Spencer_Herbert_Philosophy_of_Style_1852_en.pdf",
        "targets": ["article", "book", "speech", "email"],
        "archive_ids": ["philosophystyle00spengoog"],
        "archive_query": 'title:"Philosophy of Style" AND creator:"Spencer" AND mediatype:texts AND year:[1852 TO 2022]',
        "direct_urls": [],
        "notes": "Kohnityvna ekonomika stylyu (1852): minimizatsiya rozumovykh zusyl chytacha na dekoduvannya rechen ta poryadok sliv.",
    },
    {
        "id": "hw_fowler_kings_english_1906_en",
        "title": "The King's English",
        "author": "H. W. Fowler, F. G. Fowler",
        "lang": "en",
        "hearts": 3,
        "pub_year": 1906,
        "category": "CAT-12",
        "dest_filename": "HW_Fowler_Kings_English_1906_en.pdf",
        "targets": ["article", "book", "email"],
        "archive_ids": ["kingsenglish00fowlrich", "thekingsenglish00fowluoft"],
        "archive_query": 'title:"The King\'s English" AND creator:"Fowler" AND mediatype:texts AND year:[1906 TO 2022]',
        "direct_urls": [],
        "notes": "Narizhnyy kamin brytanskoyi stylistyky (1906): viddavay perevahu znayomomu slovu pered dalekym, konkretnomu pered abstraktnym, korotkomu pered dovhym.",
    },
    {
        "id": "hw_schopenhauer_on_style_1851_en",
        "title": "The Art of Literature (On Style)",
        "author": "Arthur Schopenhauer",
        "lang": "en",
        "hearts": 3,
        "pub_year": 1851,
        "category": "CAT-12",
        "dest_filename": "HW_Schopenhauer_Arthur_On_Style_Art_of_Literature_1851_en.pdf",
        "targets": ["article", "book", "speech"],
        "archive_ids": ["artofliterature00schogoog", "artofliteraturee00schouoft"],
        "archive_query": 'title:"The Art of Literature" AND creator:"Schopenhauer" AND mediatype:texts AND year:[1851 TO 2022]',
        "direct_urls": [],
        "notes": "Filosofiya stylyu (1851): styl -- tse fizionomika rozumu; pyshy tak, shchob maty shcho skazaty, i vyslovlyuy tse prosto ta yasno.",
    },
    {
        "id": "hw_graham_paul_essays_on_writing_2022_en",
        "title": "Essays on Writing (Write Simply, Write Like You Talk, Putting Ideas into Words, How to Write Usefully, Writing Briefly)",
        "author": "Paul Graham",
        "lang": "en",
        "hearts": 3,
        "pub_year": 2022,
        "category": "CAT-12",
        "dest_filename": "HW_Graham_Paul_Essays_on_Writing_2022_en.epub",
        "targets": ["article", "email", "website", "social_media_post"],
        "archive_ids": [],
        "archive_query": "",
        "direct_urls": [],
        "builder": "paul_graham_epub",
        "notes": "P'yat eseyiv Pola Grema (<= 2022) pro rozmovnu yasnist, prostotu syntaksysu ta myslennya cherez pysmo.",
    },
    {
        "id": "hw_williams_style_lessons_in_clarity_and_grace_2016",
        "title": "Style: Lessons in Clarity and Grace",
        "author": "Joseph M. Williams, Joseph Bizup",
        "lang": "en",
        "hearts": 3,
        "pub_year": 2016,
        "category": "CAT-12",
        "dest_filename": "HW_Williams_Joseph_Style_Clarity_and_Grace_2016_en.pdf",
        "targets": ["article", "book", "email", "website"],
        "archive_ids": [],
        "archive_query": 'title:"Style: Lessons in Clarity and Grace" AND mediatype:texts AND year:[1981 TO 2022]',
        "direct_urls": [
            "https://vertexaisearch.cloud.google.com/grounding-api-redirect/AUZIYQE3N4WkK2DOH0KQ2zivTcBh3toFdMy3Nvxt76ncToTdYQC82Mbv5snDrArWz8LOWDtwjeR8sBN3p-RgnOAUkSiomJWdF7eVbjaadYGtnGDk4Md-ph43MY_49Uflk02ZdCL3MILjFkopDmMn2f69DfxWT9M7OAI8BNZFnVqCYx2r01rzGkhyIeHza7-jxHd-npgZPg==",
        ],
        "notes": "Kohnityvna arkhitektura rechennya (1981-2016): sub'yekt yak diyach, diyeslovo yak diya, old-before-new cohesion ta stress position u kintsi frazy.",
    },
    # --- East European anti-kantselearyt classics (<= 2022) ---
    {
        "id": "hw_gal_nora_slovo_zhivoe_i_mertvoe_1972_ru",
        "title": "Slovo zhyvoe y mertvoe",
        "author": "Nora Hal",
        "lang": "ru",
        "hearts": 3,
        "pub_year": 1972,
        "category": "CAT-12",
        "dest_filename": "HW_Gal_Nora_Slovo_zhivoe_i_mertvoe_1972_ru.pdf",
        "targets": ["article", "book", "email"],
        "archive_ids": [],
        "archive_query": 'title:"Slovo zhyvoe y mertvoe" AND mediatype:texts AND year:[1972 TO 2022]',
        "direct_urls": [
            "https://vertexaisearch.cloud.google.com/grounding-api-redirect/AUZIYQH-p3jajHP1qK049i_CE_gFSnRoslBU_xWvypv1otjp7oNPnSYtIjfWkKN_CqaG2aj72RPshrVJiR5MTpU5XlfLa-L2nfbgh3V25CL2e727MzIc1qawcLXth8ol-cW421EBgRdcglcU_y2R9a59Jf93Yr89Hh5B",
            "https://vertexaisearch.cloud.google.com/grounding-api-redirect/AUZIYQE17g6CdBqoMRLLYsgT5bCEl0VUucmlbN2uQ4g2H2avgERsImraTNBcoBtakjJqV7ltVw_nxV7rU0SgQvsmuU2yuMC3uRb2GzIV_rVmagnXrc1WNg==",
            "https://imwerden.de/pub-5716.html",
        ],
        "notes": "Klasyka borotby z kantselyarytom i pasyvnymy konstruktsiyamy (1972): zamina vidminkovykh imennykiv zhyvym diyeslovom ta pryrodna intonatsiya.",
    },
    {
        "id": "hw_chukovskiy_zhivoy_kak_zhizn_1962_ru",
        "title": "Zhyvoy kak zhyzn",
        "author": "Korney Chukovskyy",
        "lang": "ru",
        "hearts": 3,
        "pub_year": 1962,
        "category": "CAT-12",
        "dest_filename": "HW_Chukovskiy_Korney_Zhivoy_kak_zhizn_1962_ru.pdf",
        "targets": ["article", "book", "speech"],
        "archive_ids": [],
        "archive_query": 'title:"Zhyvoy kak zhyzn" AND mediatype:texts AND year:[1962 TO 2022]',
        "direct_urls": [
            "https://imwerden.de/pdf/chukovsky_ss_v_15-ti_tt_tom04_2012.pdf",
            "https://imwerden.de/pub-7049.html",
        ],
        "notes": "Rozdumy pro zhyvu movu (1962): pryroda kantselyarytu, slovotvorchist, vidchuttya rytmu ta narodna movna stykhiya.",
    },
    # --- Modern pre-2022 style & craft canon (<= 2022) ---
    {
        "id": "hw_provost_100_ways_improve_writing_1985",
        "title": "100 Ways to Improve Your Writing",
        "author": "Gary Provost",
        "lang": "en",
        "hearts": 3,
        "pub_year": 1985,
        "category": "CAT-12",
        "dest_filename": "HW_Provost_Gary_100_Ways_to_Improve_Your_Writing_1985_en.pdf",
        "targets": ["article", "book", "email", "website", "social_media_post"],
        "archive_ids": [],
        "archive_query": 'title:"100 Ways to Improve Your Writing" AND creator:"Provost" AND mediatype:texts AND year:[1985 TO 2022]',
        "direct_urls": [],
        "notes": "Vidome pravylo muzyky rechen ('This sentence has five words'): variyuvannya dovzhyny fraz dlya stvorennya zhyvoho rytmu.",
    },
    {
        "id": "hw_pinker_sense_of_style_2014",
        "title": "The Sense of Style: The Thinking Person's Guide to Writing in the 21st Century",
        "author": "Steven Pinker",
        "lang": "en",
        "hearts": 3,
        "pub_year": 2014,
        "category": "CAT-12",
        "dest_filename": "HW_Pinker_Steven_The_Sense_of_Style_2014_en.pdf",
        "targets": ["article", "book", "website"],
        "archive_ids": [],
        "archive_query": 'title:"The Sense of Style" AND creator:"Pinker" AND mediatype:texts AND year:[2014 TO 2022]',
        "direct_urls": [],
        "notes": "Kohnityvna nauka pro styl (2014): 'klasychnyy styl' yak spilne spohlyadannya svitu, podolannya 'proklyattya znannya' ta derevo syntaksysu.",
    },
    {
        "id": "hw_clark_writing_tools_50_strategies_2006",
        "title": "Writing Tools: 50 Essential Strategies for Every Writer",
        "author": "Roy Peter Clark",
        "lang": "en",
        "hearts": 3,
        "pub_year": 2006,
        "category": "CAT-12",
        "dest_filename": "HW_Clark_Roy_Peter_Writing_Tools_2006_en.pdf",
        "targets": ["article", "book", "social_media_post", "website"],
        "archive_ids": [],
        "archive_query": 'title:"Writing Tools" AND creator:"Roy Peter Clark" AND mediatype:texts AND year:[2006 TO 2022]',
        "direct_urls": [],
        "notes": "50 praktychnykh instrumentiv zhurnalista y redaktora (2006): pochatok i kinets rechennya yak sylni pozytsiyi, rytm abzatsu, konkretni detali.",
    },
    {
        "id": "hw_klinkenborg_several_short_sentences_2012",
        "title": "Several Short Sentences About Writing",
        "author": "Verlyn Klinkenborg",
        "lang": "en",
        "hearts": 3,
        "pub_year": 2012,
        "category": "CAT-12",
        "dest_filename": "HW_Klinkenborg_Verlyn_Several_Short_Sentences_2012_en.pdf",
        "targets": ["article", "book", "email"],
        "archive_ids": [],
        "archive_query": 'title:"Several Short Sentences About Writing" AND mediatype:texts AND year:[2012 TO 2022]',
        "direct_urls": [],
        "notes": "Mikroarkhitektura rechennya (2012): uvaha do kozhnoho okremoho rechennya, zvilnennya vid shkilnykh shabloniv i dykhannya prozy.",
    },
    {
        "id": "hw_zinsser_on_writing_well_1976",
        "title": "On Writing Well: The Classic Guide to Writing Nonfiction",
        "author": "William Zinsser",
        "lang": "en",
        "hearts": 3,
        "pub_year": 1976,
        "category": "CAT-12",
        "dest_filename": "HW_Zinsser_William_On_Writing_Well_1976_en.pdf",
        "targets": ["article", "book", "email", "website"],
        "archive_ids": [],
        "archive_query": 'title:"On Writing Well" AND creator:"Zinsser" AND mediatype:texts AND year:[1976 TO 2022]',
        "direct_urls": [],
        "notes": "Klasyka non-fikshn pysma (1976): prostota, ochyshchennya vid slovesnoho smittya ('clutter'), yednist tonu ta lyudyanyy holos avtora.",
    },
    {
        "id": "hw_king_stephen_on_writing_2000",
        "title": "On Writing: A Memoir of the Craft",
        "author": "Stephen King",
        "lang": "en",
        "hearts": 3,
        "pub_year": 2000,
        "category": "CAT-12",
        "dest_filename": "HW_King_Stephen_On_Writing_2000_en.pdf",
        "targets": ["book", "article", "speech"],
        "archive_ids": [],
        "archive_query": 'title:"On Writing" AND creator:"Stephen King" AND mediatype:texts AND year:[2000 TO 2022]',
        "direct_urls": [],
        "notes": "Memuar pro remeslo pysma (2000): korobka instrumentiv pysmennyka, vidmova vid pryslivnykiv, chesnist detaley i redaktura 'z zakrytymy dveryma'.",
    },
    {
        "id": "hw_lamott_bird_by_bird_1994",
        "title": "Bird by Bird: Some Instructions on Writing and Life",
        "author": "Anne Lamott",
        "lang": "en",
        "hearts": 3,
        "pub_year": 1994,
        "category": "CAT-12",
        "dest_filename": "HW_Lamott_Anne_Bird_by_Bird_1994_en.pdf",
        "targets": ["book", "article"],
        "archive_ids": [],
        "archive_query": 'title:"Bird by Bird" AND creator:"Lamott" AND mediatype:texts AND year:[1994 TO 2022]',
        "direct_urls": [],
        "notes": "Psykholohiya ta chesnist pysma (1994): 'shitty first drafts', korotki zavdannya ta zhyvyy avtorskyy holos bez perfektsionizmu.",
    },
    {
        "id": "hw_leguin_steering_the_craft_2015",
        "title": "Steering the Craft: A Twenty-First-Century Guide to Sailing the Sea of Story",
        "author": "Ursula K. Le Guin",
        "lang": "en",
        "hearts": 3,
        "pub_year": 2015,
        "category": "CAT-12",
        "dest_filename": "HW_LeGuin_Ursula_Steering_the_Craft_2015_en.pdf",
        "targets": ["book", "article"],
        "archive_ids": [],
        "archive_query": 'title:"Steering the Craft" AND creator:"Le Guin" AND mediatype:texts AND year:[1998 TO 2022]',
        "direct_urls": [],
        "notes": "Maysternya rytmu, zvuku, punktuatsiyi ta tochky zoru (1998/2015): pysmo yak muzyka, shcho spryymayetsya na slukh.",
    },
]


def _make_catalog_entries() -> list[dict[str, Any]]:
    entries: list[dict[str, Any]] = []
    for item in HUMAN_WRITING_TARGETS:
        if int(item["pub_year"]) > 2022:
            raise ValueError(f"Strict <=2022 cutoff violated for {item['id']}: {item['pub_year']}")
        entries.append(
            {
                "id": item["id"],
                "title": item["title"],
                "author": item["author"],
                "lang": item["lang"],
                "hearts": item["hearts"],
                "pub_year": item["pub_year"],
                "in_reading_list": False,
                "category": item["category"],
                "targets": item["targets"],
                "local_rel": None,
                "dest_filename": item["dest_filename"],
                "notes": item["notes"],
            }
        )
    return entries


HUMAN_WRITING_CATALOG_ENTRIES: list[dict[str, Any]] = _make_catalog_entries()


def _existing_book(dest: Path) -> Path | None:
    for cand in (dest, dest.with_suffix(".pdf"), dest.with_suffix(".epub"), dest.with_suffix(".djvu")):
        if cand.is_file():
            return cand
    return None


def _extract_book_links_from_html(html_bytes: bytes, base_url: str) -> list[str]:
    soup = BeautifulSoup(html_bytes, "html.parser")
    links: list[str] = []
    seen: set[str] = set()
    for a in soup.find_all("a", href=True):
        href = str(a["href"]).strip()
        low = href.lower()
        text_low = a.get_text(" ", strip=True).lower()
        is_book = any(ext in low for ext in (".pdf", ".djvu", ".epub"))
        is_dl = "download" in low or "skachat" in text_low or "zavantazhyty" in text_low
        if is_book or (is_dl and any(ext in text_low for ext in ("pdf", "djvu", "epub"))):
            full = urljoin(base_url, href)
            if full not in seen:
                seen.add(full)
                links.append(full)
    return links[:10]


def _download_verified(
    url: str,
    dest: Path,
    expected_ext: str,
    min_pages: int = 10,
    follow_html_links: bool = True,
) -> dict[str, Any] | None:
    try:
        resp = requests.get(url, headers=HEADERS, timeout=REQUEST_TIMEOUT_S, allow_redirects=True)
        if resp.status_code != 200:
            return None
        data = resp.content
        if len(data) < MIN_BOOK_BYTES or len(data) > MAX_BOOK_BYTES:
            return None

        actual_ext = expected_ext
        if data.startswith(b"%PDF-"):
            actual_ext = ".pdf"
        elif data.startswith(b"PK\x03\x04"):
            actual_ext = ".epub"
        elif data.startswith(b"AT&TFORM"):
            actual_ext = ".djvu"
        else:
            ctype = resp.headers.get("Content-Type", "").lower()
            if follow_html_links and ("text/html" in ctype or data.lstrip().startswith(b"<")):
                for book_url in _extract_book_links_from_html(data, resp.url):
                    cand_ext = ".pdf"
                    low = book_url.lower()
                    if ".djvu" in low:
                        cand_ext = ".djvu"
                    elif ".epub" in low:
                        cand_ext = ".epub"
                    res = _download_verified(book_url, dest, cand_ext, min_pages=min_pages, follow_html_links=False)
                    if res:
                        return res
            return None

        meta = validate_book_bytes(data, actual_ext)
        if actual_ext == ".pdf" and meta.get("pages", 0) < min_pages:
            return None

        final_dest = dest.with_suffix(actual_ext)
        part = final_dest.with_name(final_dest.name + ".part")
        part.write_bytes(data)
        os.replace(part, final_dest)
        return {
            "filename": final_dest.name,
            "sha256": hashlib.sha256(data).hexdigest(),
            "bytes": len(data),
            "resolved_url": resp.url,
            **meta,
        }
    except (requests.RequestException, OSError, ValueError) as exc:
        logging.getLogger(__name__).warning("Download failed for %s: %s", url, exc)
        return None


def _try_archive_identifier(ident: str, dest: Path, min_pages: int = 10) -> dict[str, Any] | None:
    try:
        meta_resp = requests.get(f"https://archive.org/metadata/{ident}", headers=HEADERS, timeout=REQUEST_TIMEOUT_S)
        if meta_resp.status_code != 200:
            return None
        files = meta_resp.json().get("files", [])
        sorted_files = sorted(
            (
                f
                for f in files
                if f.get("name", "").lower().endswith((".pdf", ".epub", ".djvu"))
                and not f.get("private")
                and "_encrypted" not in f.get("name", "").lower()
                and "_lcp" not in f.get("name", "").lower()
            ),
            key=lambda f: (0 if f["name"].lower().endswith(".pdf") else (1 if f["name"].lower().endswith(".epub") else 2)),
        )
        for f in sorted_files:
            fname = f.get("name", "")
            dl_url = f"https://archive.org/download/{ident}/{fname}"
            info = _download_verified(dl_url, dest, Path(fname).suffix, min_pages=min_pages, follow_html_links=False)
            if info:
                return info
    except (requests.RequestException, ValueError, KeyError, TypeError) as exc:
        logging.getLogger(__name__).warning("Archive identifier lookup failed for %s: %s", ident, exc)
        return None
    return None


def _build_paul_graham_epub(dest: Path) -> dict[str, Any] | None:
    """Fetch Paul Graham's pre-2022 essays on writing and compile into a validated EPUB."""
    if not PANDOC_BIN.is_file():
        return None
    sections: list[str] = []
    fetched_urls: list[str] = []
    for title, url in PAUL_GRAHAM_ESSAYS:
        try:
            resp = requests.get(url, headers=HEADERS, timeout=REQUEST_TIMEOUT_S, allow_redirects=True)
            if resp.status_code != 200:
                continue
            soup = BeautifulSoup(resp.text, "html.parser")
            font_blocks = soup.find_all("font")
            body_html = ""
            if font_blocks:
                longest = max(font_blocks, key=lambda tag: len(tag.get_text(strip=True)))
                body_html = str(longest)
            elif soup.body:
                body_html = str(soup.body)
            if len(BeautifulSoup(body_html, "html.parser").get_text(strip=True)) < 300:
                continue
            sections.append(
                f"<section><h1>{html_lib.escape(title)}</h1>"
                f"<p><em>Source: {html_lib.escape(url)}</em></p>"
                f"{body_html}</section>"
            )
            fetched_urls.append(url)
        except (requests.RequestException, OSError, ValueError) as exc:
            logging.getLogger(__name__).warning("Failed fetching essay %s: %s", url, exc)
            continue

    if not sections:
        return None

    full_html = (
        "<!DOCTYPE html><html lang='en'><head><meta charset='utf-8'/>"
        "<title>Paul Graham: Essays on Writing (Pre-2022)</title>"
        "<meta name='author' content='Paul Graham'/>"
        "</head><body>"
        + "\n<hr/>\n".join(sections)
        + "</body></html>"
    )

    with tempfile.TemporaryDirectory() as tmpdir:
        tmp_path = Path(tmpdir)
        html_file = tmp_path / "pg_essays.html"
        epub_file = tmp_path / "pg_essays.epub"
        html_file.write_text(full_html, encoding="utf-8")
        subprocess.run(
            [
                str(PANDOC_BIN),
                str(html_file),
                "-f",
                "html",
                "-t",
                "epub3",
                "-o",
                str(epub_file),
                "--metadata",
                "title=Essays on Writing (Pre-2022)",
                "--metadata",
                "author=Paul Graham",
            ],
            stdin=subprocess.DEVNULL,
            timeout=120,
            check=True,
            capture_output=True,
        )
        data = epub_file.read_bytes()

    meta = validate_book_bytes(data, ".epub")
    final_dest = dest.with_suffix(".epub")
    part = final_dest.with_name(final_dest.name + ".part")
    part.write_bytes(data)
    os.replace(part, final_dest)
    return {
        "filename": final_dest.name,
        "sha256": hashlib.sha256(data).hexdigest(),
        "bytes": len(data),
        "resolved_url": ", ".join(fetched_urls),
        **meta,
    }


def fetch_human_writing_canon(dest_dir: Path = COMMUNICATION_LIBRARY_DIR) -> Path:
    """Download and validate open-access pre-2022 world human prose style canon into dest_dir."""
    _ = resolve_tqr_home()
    dest_dir.mkdir(parents=True, exist_ok=True)
    records: list[dict[str, Any]] = []

    for item in HUMAN_WRITING_TARGETS:
        if int(item["pub_year"]) > 2022:
            raise ValueError(f"Strict <=2022 cutoff violated for {item['id']}: {item['pub_year']}")

        dest = dest_dir / item["dest_filename"]
        existing = _existing_book(dest)
        if existing is not None:
            records.append(
                {
                    "id": item["id"],
                    "title": item["title"],
                    "author": item["author"],
                    "lang": item["lang"],
                    "pub_year": item["pub_year"],
                    "category": item["category"],
                    "actual_filename": existing.name,
                    "status": "already_exists",
                }
            )
            print(f"[EXISTS] {existing.name}")
            continue

        downloaded_info: dict[str, Any] | None = None

        if item.get("builder") == "paul_graham_epub":
            downloaded_info = _build_paul_graham_epub(dest)

        if not downloaded_info:
            for url in item.get("direct_urls", []):
                downloaded_info = _download_verified(url, dest, Path(item["dest_filename"]).suffix)
                if downloaded_info:
                    break

        if not downloaded_info:
            for ident in item.get("archive_ids", []):
                downloaded_info = _try_archive_identifier(ident, dest)
                if downloaded_info:
                    break

        if not downloaded_info and item.get("archive_query"):
            try:
                adv = requests.get(
                    "https://archive.org/advancedsearch.php",
                    params={"q": item["archive_query"], "fl[]": ["identifier", "title"], "rows": 20, "output": "json"},
                    headers=HEADERS,
                    timeout=REQUEST_TIMEOUT_S,
                )
                if adv.status_code == 200:
                    for d in adv.json().get("response", {}).get("docs", []):
                        ident = d.get("identifier")
                        if not ident:
                            continue
                        downloaded_info = _try_archive_identifier(ident, dest)
                        if downloaded_info:
                            break
            except (requests.RequestException, ValueError, KeyError, TypeError) as exc:
                logging.getLogger(__name__).warning("Archive search failed for %s: %s", item["id"], exc)

        if downloaded_info:
            records.append(
                {
                    "id": item["id"],
                    "title": item["title"],
                    "author": item["author"],
                    "lang": item["lang"],
                    "pub_year": item["pub_year"],
                    "category": item["category"],
                    "actual_filename": downloaded_info["filename"],
                    "sha256": downloaded_info["sha256"],
                    "bytes": downloaded_info["bytes"],
                    "source_url": downloaded_info["resolved_url"],
                    "status": "downloaded",
                }
            )
            print(f"[OK] {downloaded_info['filename']} ({downloaded_info['bytes'] // 1024} KB)")
        else:
            records.append(
                {
                    "id": item["id"],
                    "title": item["title"],
                    "author": item["author"],
                    "lang": item["lang"],
                    "pub_year": item["pub_year"],
                    "category": item["category"],
                    "actual_filename": None,
                    "status": "skipped_unavailable",
                }
            )
            print(f"[SKIP] {item['dest_filename']}")

    manifest_path = dest_dir / "DOWNLOADED_HUMAN_WRITING.json"
    part = manifest_path.with_name(manifest_path.name + ".part")
    part.write_text(json.dumps(records, indent=2, ensure_ascii=False) + "\n", encoding="utf-8")
    os.replace(part, manifest_path)
    print(f"\nManifest written: {manifest_path} (total={len(records)})")
    return manifest_path


if __name__ == "__main__":
    fetch_human_writing_canon()
