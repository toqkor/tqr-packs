"""World Copywriting Canon (<= 2022): catalog entries and open-access downloader."""

from __future__ import annotations

import json
import logging
import os
from pathlib import Path
from typing import Any

import requests

try:
    from .sync_communication_library import COMMUNICATION_LIBRARY_DIR, validate_book_bytes
except ImportError:
    from sync_communication_library import COMMUNICATION_LIBRARY_DIR, validate_book_bytes
try:
    from ._tqr_compat import download_verified_book, resolve_tqr_home
except ImportError:
    from _tqr_compat import download_verified_book, resolve_tqr_home

REQUEST_TIMEOUT_S = 25
MIN_BOOK_BYTES = 12_000
MAX_BOOK_BYTES = 80_000_000

HEADERS: dict[str, str] = {
    "User-Agent": (
        "Mozilla/5.0 (X11; Linux x86_64) AppleWebKit/537.36 "
        "(KHTML, like Gecko) Chrome/131.0.0.0 Safari/537.36"
    ),
    "Accept": "application/epub+zip,application/pdf,application/json,text/html,*/*;q=0.8",
    "Accept-Language": "uk-UA,uk;q=0.9,en-US;q=0.8,en;q=0.7",
}


OPEN_ACCESS_TARGETS: list[dict[str, Any]] = [
    {
        "id": "cw_hopkins_scientific_advertising_1923_en",
        "title": "Scientific Advertising",
        "author": "Claude C. Hopkins",
        "lang": "en",
        "hearts": 3,
        "pub_year": 1923,
        "dest_filename": "CW_Hopkins_Claude_Scientific_Advertising_1923_en.pdf",
        "targets": ["website", "email", "social_media_post", "article"],
        "archive_ids": ["ScientificAdvertisingClaudeHopkins", "scientific-advertising-claude-hopkins"],
        "archive_query": 'title:"Scientific Advertising" AND creator:"Hopkins" AND year:[1923 TO 2022]',
        "direct_urls": [
            "https://www.scientificadvertising.com/ScientificAdvertising.pdf",
        ],
        "notes": "Fundamentalnyy kanon naukovoyi reklamy ta pryamoho vidhuku (1923): testuvannya zaholovkiv, kupony, vymiryuvana efektyvnist i salesmanship-in-print.",
    },
    {
        "id": "cw_hopkins_my_life_in_advertising_1927_en",
        "title": "My Life in Advertising",
        "author": "Claude C. Hopkins",
        "lang": "en",
        "hearts": 3,
        "pub_year": 1927,
        "dest_filename": "CW_Hopkins_Claude_My_Life_in_Advertising_1927_en.epub",
        "targets": ["website", "email", "article", "presentation"],
        "archive_ids": ["mylifeinadverti00unkngoog", "mylifeinadvertis0000clau"],
        "direct_urls": [],
        "notes": "Avtobiohrafiya ta keys-stadi Kloda Hopkinsa (1927): Pepsodent, Schlitz, Van Camp's, psykholohiya probnoho zrazka ta preventyvnoyi arhumentatsiyi.",
    },
    {
        "id": "cw_collier_letter_book_1931_en",
        "title": "The Robert Collier Letter Book",
        "author": "Robert Collier",
        "lang": "en",
        "hearts": 3,
        "pub_year": 1931,
        "dest_filename": "CW_Collier_Robert_Letter_Book_1931_en.pdf",
        "targets": ["email", "website", "social_media_post"],
        "archive_ids": [],
        "archive_query": 'title:"Robert Collier Letter Book" AND year:[1931 TO 2022]',
        "direct_urls": [],
        "notes": "Klasyka prodayuchykh lystiv (1931): kontseptsiya 'Enter the conversation already taking place in the customer's mind' ta struktura tryhernykh offeriv.",
    },
    {
        "id": "cw_scott_psychology_of_advertising_1908_en",
        "title": "The Psychology of Advertising",
        "author": "Walter Dill Scott",
        "lang": "en",
        "hearts": 2,
        "pub_year": 1908,
        "dest_filename": "CW_Scott_Walter_Dill_Psychology_of_Advertising_1908_en.epub",
        "targets": ["website", "social_media_post", "article"],
        "archive_ids": ["psychologyadver00scotgoog", "psychologyadver03scotgoog"],
        "direct_urls": [],
        "notes": "Persha systemna pratsya z kohnityvnoyi psykholohiyi reklamy (1908): uvaha, appertseptsiya, suhestiya, ilyuziya ta formuvannya zvychky.",
    },
    {
        "id": "cw_scott_theory_of_advertising_1903_en",
        "title": "The Theory of Advertising",
        "author": "Walter Dill Scott",
        "lang": "en",
        "hearts": 2,
        "pub_year": 1903,
        "dest_filename": "CW_Scott_Walter_Dill_Theory_of_Advertising_1903_en.epub",
        "targets": ["website", "article", "presentation"],
        "archive_ids": ["theoryofadvertis00scotrich", "theoryadvertisi01scotgoog"],
        "direct_urls": [],
        "notes": "Pershodzherelo 1903 roku pro mekhanizmy lyudskoho spryynyattya, emotsiynoyi asotsiatsiyi ta motyvatsiyi u reklamnomu teksti.",
    },
    {
        "id": "cw_hall_writing_an_advertisement_1915_en",
        "title": "Writing an Advertisement: An Analysis of the Methods and the Mental Processes That Play a Part in the Writing of Successful Advertising",
        "author": "S. Roland Hall",
        "lang": "en",
        "hearts": 2,
        "pub_year": 1915,
        "dest_filename": "CW_Hall_S_Roland_Writing_an_Advertisement_1915_en.epub",
        "targets": ["website", "email", "article"],
        "archive_ids": ["bwb_O6-BJT-406", "cu31924031217783", "writinganadvert02hallgoog"],
        "direct_urls": [],
        "notes": "Praktychnyy posibnyk 1915 roku z remesla kopiraytynhu: doslidzhennya produktu, kut podachi, zaholovok, dokazy ta zaklyk do diyi.",
    },
    {
        "id": "cw_tipper_hotchkiss_advertising_principles_1915_en",
        "title": "Advertising: Its Principles and Practice",
        "author": "Harry Tipper, George Burton Hotchkiss, Harry L. Hollingworth, Frank Alvah Parsons",
        "lang": "en",
        "hearts": 2,
        "pub_year": 1915,
        "dest_filename": "CW_Tipper_Hotchkiss_Advertising_Principles_1915_en.pdf",
        "targets": ["website", "article", "presentation"],
        "archive_ids": ["advertisingitsp00tippgoog", "advertisingitspr00tippuoft", "advertisingitspr00tippiala"],
        "direct_urls": [],
        "notes": "Fundamentalnyy kurs NYU (1915/1919): poyednannya ekonomiky, psykholohiyi, kopiraytynhu ta vizualnoyi kompozytsiyi oholoshennya.",
    },
    {
        "id": "cw_starch_principles_of_advertising_1923_en",
        "title": "Principles of Advertising",
        "author": "Daniel Starch",
        "lang": "en",
        "hearts": 2,
        "pub_year": 1923,
        "dest_filename": "CW_Starch_Daniel_Principles_of_Advertising_1923_en.epub",
        "targets": ["website", "article", "presentation"],
        "archive_ids": ["bwb_T3-BNG-917"],
        "direct_urls": [],
        "notes": "Harvardska klasyka 1923 roku vid tvortsya metodu Starch Readership Score: empirychne testuvannya zaholovkiv, ilyustratsiy i chytabelnosti kopiyi.",
    },
    {
        "id": "cw_lewis_financial_advertising_aida_1908_en",
        "title": "Financial Advertising",
        "author": "E. St. Elmo Lewis",
        "lang": "en",
        "hearts": 2,
        "pub_year": 1908,
        "dest_filename": "CW_Lewis_E_St_Elmo_Financial_Advertising_1908_en.epub",
        "targets": ["website", "email", "article"],
        "archive_ids": ["financialadverti00lewirich", "financialadvert00lewigoog"],
        "direct_urls": [],
        "notes": "Pratsya avtora formuly AIDA (1908): dovira, ratsionalna arhumentatsiya, utrymannya uvahy ta konversiya v konservatyvniy sferi.",
    },
    {
        "id": "cw_kennedy_john_reason_why_advertising_1905_en",
        "title": "Reason-Why Advertising & Intensive Advertising",
        "author": "John E. Kennedy",
        "lang": "en",
        "hearts": 3,
        "pub_year": 1905,
        "dest_filename": "CW_Kennedy_John_E_Reason_Why_Advertising_1905_en.pdf",
        "targets": ["website", "email", "article"],
        "archive_ids": [],
        "archive_query": 'title:"Intensive Advertising" AND creator:"Kennedy" AND year:[1905 TO 2022]',
        "direct_urls": [],
        "notes": "Pershodzherelo kontseptsiyi 'Salesmanship in Print' i Reason-Why kopiraytynhu (1905-1910): lohichne obgruntuvannya pokupky zamist porozhnikh slohaniv.",
    },
    {
        "id": "cw_barton_man_nobody_knows_1925_en",
        "title": "The Man Nobody Knows",
        "author": "Bruce Barton",
        "lang": "en",
        "hearts": 1,
        "pub_year": 1925,
        "dest_filename": "CW_Barton_Bruce_The_Man_Nobody_Knows_1925_en.epub",
        "targets": ["social_media_post", "article", "speech"],
        "archive_ids": ["mannobodyknows00bart_0"],
        "direct_urls": [],
        "notes": "Klasyka 1925 roku vid spivzasnovnyka BBDO Bryusa Bartona pro sylu prytch, prostoyi movy ta perekonlyvoho naratyvu.",
    },
    {
        "id": "cw_calkins_modern_advertising_1905_en",
        "title": "Modern Advertising",
        "author": "Earnest Elmo Calkins, Ralph Holden",
        "lang": "en",
        "hearts": 1,
        "pub_year": 1905,
        "dest_filename": "CW_Calkins_Holden_Modern_Advertising_1905_en.pdf",
        "targets": ["website", "article", "presentation"],
        "archive_ids": ["modernadvertisin0000calk", "cu31924013946466", "modernadvertisi00holdgoog"],
        "direct_urls": [],
        "notes": "Systemnyy ohlyad stanovlennya suchasnoyi reklamy (1905): pozytsionuvannya, stylova yednist brendu ta rol tekstu v masoviy presi.",
    },
    {
        "id": "cw_roberts_writing_strategic_comm_2016_en",
        "title": "Writing for Strategic Communication Industries",
        "author": "Jasmine Roberts",
        "lang": "en",
        "hearts": 2,
        "pub_year": 2016,
        "dest_filename": "CW_Roberts_Jasmine_Writing_Strategic_Communication_2016_en.epub",
        "targets": ["website", "social_media_post", "email", "article"],
        "archive_ids": [],
        "direct_urls": [
            "https://openlibrary-repo.ecampusontario.ca/jspui/bitstream/123456789/449/2/Writing-for-Strategic-Communication-Industries-1474040752.epub",
            "https://openlibrary-repo.ecampusontario.ca/jspui/bitstream/123456789/449/1/Writing-for-Strategic-Communication-Industries-1474040746.pdf",
        ],
        "notes": "Vidkrytyy pidruchnyk OSU / Open Textbook Library (2016, CC BY-NC): PR-teksty, reklamnyy kopiraytynh, brend-holos, sotsmerezhi ta kryzovi zvernennya.",
    },
    {
        "id": "cw_solomon_launch_advertising_promotion_2009_en",
        "title": "Launch! Advertising and Promotion in Real Time",
        "author": "Michael R. Solomon, Lisa Duke Cornell, Amit Nizan",
        "lang": "en",
        "hearts": 2,
        "pub_year": 2009,
        "dest_filename": "CW_Solomon_Cornell_Launch_Advertising_Promotion_2009_en.pdf",
        "targets": ["website", "social_media_post", "presentation", "article"],
        "archive_ids": [],
        "direct_urls": [
            "https://www.saylor.org/site/textbooks/Launch!%20Advertising%20and%20Promotion%20in%20Real%20Time.pdf",
            "http://www.saylor.org/site/textbooks/Launch!%20Advertising%20and%20Promotion%20in%20Real%20Time.pdf",
        ],
        "notes": "Vidkrytyy pidruchnyk Open Textbook Library / Saylor (2009, CC BY-NC-SA): povnyy tsykl reklamnoyi kampaniyi, kreatyvnyy bryf i kopiraytynh.",
    },
    {
        "id": "cw_vikarchuk_reklamnyi_kreatyv_2018_uk",
        "title": "Reklamnyy kreatyv: Navchalnyy posibnyk",
        "author": "O.I. Vikarchuk, O.O. Kalinichenko, S.M. Nikolyenko, I.O. Poyta",
        "lang": "uk",
        "hearts": 2,
        "pub_year": 2018,
        "dest_filename": "CW_Vikarchuk_Reklamnyi_Kreatyv_2018_uk.pdf",
        "targets": ["website", "social_media_post", "article", "presentation"],
        "archive_ids": [],
        "direct_urls": [
            "https://eprints.zu.edu.ua/33137/1/%D0%A0%D0%B5%D0%BA%D0%BB%D0%B0%D0%BC%D0%BD%D0%B8%D0%B9%20%D0%BA%D1%80%D0%B5%D0%B0%D1%82%D0%B8%D0%B2.pdf",
        ],
        "notes": "Ukrayinskyy vidkrytyy navchalnyy posibnyk (ZhDU im. Ivana Franka, 2018): teoriya reklamnoho kreatyvu, verbalni pryyomy, slohany y struktura reklamnoho tekstu.",
    },
    {
        "id": "cw_bugrym_kreatyv_u_reklami_2012_uk",
        "title": "Kreatyv u reklami",
        "author": "V.V. Buhrym",
        "lang": "uk",
        "hearts": 2,
        "pub_year": 2012,
        "dest_filename": "CW_Bugrym_V_Kreatyv_u_Reklami_2012_uk.pdf",
        "targets": ["website", "social_media_post", "article"],
        "archive_ids": [],
        "direct_urls": [
            "https://library.nusta.edu.ua/depository/%D0%9E%D1%86%D0%B8%D1%84%D1%80%D0%BE%D0%B2%D0%B0%D0%BD%D1%96%20%D0%B4%D0%BE%D0%BA%D1%83%D0%BC%D0%B5%D0%BD%D1%82%D0%B8/%D0%9A%D1%80%D0%B5%D0%B0%D1%82%D0%B8%D0%B2%20%D1%83%20%D1%80%D0%B5%D0%BA%D0%BB%D0%B0%D0%BC%D1%96%20%D0%91%D1%83%D0%B3%D1%80%D0%B8%D0%BC%20%D0%92.2012%D1%80.pdf",
        ],
        "notes": "Ukrayinskyy navchalnyy posibnyk 2012 roku: psykholohichni mekhanizmy reklamnoho kreatyvu, stvorennya idey, kopiraytynh i slohanistyka.",
    },
    {
        "id": "cw_revutska_kopiraytyng_2017_uk",
        "title": "Kopiraytynh: metodychni rekomendatsiyi",
        "author": "S.K. Revutska",
        "lang": "uk",
        "hearts": 1,
        "pub_year": 2017,
        "dest_filename": "CW_Revutska_Kopiraytyng_2017_uk.pdf",
        "targets": ["website", "social_media_post", "email", "article"],
        "archive_ids": [],
        "direct_urls": [
            "https://elibrary.donnuet.edu.ua/1032/1/2017_MR_Revutska_Kopirayting.pdf",
        ],
        "notes": "Ukrayinski metodychni rekomendatsiyi z dystsypliny [Kopiraytynh] (DonNUET, 2017): typolohiya reklamnykh i PR-tekstiv, formuly zaholovkiv i redahuvannya.",
    },
]


def _make_open_access_catalog_entries() -> list[dict[str, Any]]:
    entries: list[dict[str, Any]] = []
    for item in OPEN_ACCESS_TARGETS:
        entries.append(
            {
                "id": item["id"],
                "title": item["title"],
                "author": item["author"],
                "lang": item["lang"],
                "hearts": item["hearts"],
                "pub_year": item["pub_year"],
                "in_reading_list": False,
                "category": "CAT-10",
                "targets": item["targets"],
                "local_rel": None,
                "dest_filename": item["dest_filename"],
                "notes": item["notes"],
            }
        )
    return entries


enterprise_ops_LOCAL_COPYWRITING_ENTRIES: list[dict[str, Any]] = [
    {
        "id": "cw_neumeier_zag_2006_ru",
        "title": "Zag: Manyfest druhoho marketynha (Zag: The Number One Strategy of High-Performance Brands)",
        "author": "Marty Neumeier",
        "lang": "ru",
        "hearts": 2,
        "pub_year": 2006,
        "in_reading_list": False,
        "category": "CAT-10",
        "targets": ["website", "presentation", "social_media_post"],
        "local_rel": "enterprise/Zag__manyfest_druhoho_marketynha.epub",
        "dest_filename": "CW_Neumeier_Marty_Zag_2006_ru.epub",
        "notes": "Klasyka radykalnoyi dyferentsiatsiyi brendu ta pozytsionuvannya (2006): yak sformulyuvaty unikalnu propozytsiyu, koly vsi inshi roblyat 'zig'.",
    },
    {
        "id": "cw_kennedy_millions_on_ideas_1996_ru",
        "title": "Kak delat myllyony na ydeyakh (How to Make Millions with Your Ideas)",
        "author": "Dan S. Kennedy",
        "lang": "ru",
        "hearts": 1,
        "pub_year": 1996,
        "in_reading_list": False,
        "category": "CAT-10",
        "targets": ["email", "website", "presentation"],
        "local_rel": "enterprise/Kennedi_Kak-delat-milliony-na-ideyah.422901.fb2.epub",
        "dest_filename": "CW_Kennedy_Dan_Millions_on_Ideas_1996_ru.epub",
        "notes": "Pryamo-vidhukovyy marketynh i monetyzatsiya idey vid Dena Kennedi (1996): upakovka tsinnosti, offer i pryami prodazhi.",
    },
    {
        "id": "cw_peters_brand_you_1999_ru",
        "title": "Prevraty sebya v brend! (The Brand You 50)",
        "author": "Tom Peters",
        "lang": "ru",
        "hearts": 1,
        "pub_year": 1999,
        "in_reading_list": False,
        "category": "CAT-10",
        "targets": ["social_media_post", "website", "article"],
        "local_rel": "enterprise/tom_piters_-_prevrati_sebya_v_brend.pdf",
        "dest_filename": "CW_Peters_Tom_Brand_You_1999_ru.pdf",
        "notes": "Personalnyy brend-kopiraytynh i samopozytsionuvannya (1999): 50 pryntsypiv formuvannya pomitnoyi profesiynoyi identychnosti.",
    },
]


MODERN_WORLD_COPYWRITING_CANON: list[dict[str, Any]] = [
    {
        "id": "cw_caples_tested_advertising_methods_1932",
        "title": "Tested Advertising Methods",
        "author": "John Caples",
        "lang": "en",
        "hearts": 3,
        "pub_year": 1932,
        "in_reading_list": False,
        "category": "CAT-10",
        "targets": ["website", "email", "social_media_post", "article"],
        "local_rel": None,
        "dest_filename": "CW_Caples_John_Tested_Advertising_Methods_1932_en.epub",
        "notes": "Bibliya split-testuvannya zaholovkiv i lidiv (1932; 5-te vyd. 1997): 35 perevirenykh formul zaholovkiv ('They Laughed When I Sat Down at the Piano').",
    },
    {
        "id": "cw_schwartz_breakthrough_advertising_1966",
        "title": "Breakthrough Advertising",
        "author": "Eugene M. Schwartz",
        "lang": "en",
        "hearts": 3,
        "pub_year": 1966,
        "in_reading_list": False,
        "category": "CAT-10",
        "targets": ["website", "email", "article", "presentation"],
        "local_rel": None,
        "dest_filename": "CW_Schwartz_Eugene_Breakthrough_Advertising_1966_en.pdf",
        "notes": "Vershyna teoriyi kopiraytynhu (1966): 5 rivniv obiznanosti (Awareness), 5 stadiy vytonchenosti rynku (Market Sophistication) ta kanalizatsiya masovoho bazhannya.",
    },
    {
        "id": "cw_ogilvy_confessions_of_an_advertising_man_1963",
        "title": "Confessions of an Advertising Man",
        "author": "David Ogilvy",
        "lang": "en",
        "hearts": 3,
        "pub_year": 1963,
        "in_reading_list": False,
        "category": "CAT-10",
        "targets": ["website", "article", "presentation"],
        "local_rel": None,
        "dest_filename": "CW_Ogilvy_David_Confessions_of_an_Advertising_Man_1963_en.epub",
        "notes": "Klasyka Devida Ohilvi (1963): yak pysaty sylni zaholovky, doslidzhennya produktu pered pysmom i povaha do intelektu chytacha.",
    },
    {
        "id": "cw_ogilvy_on_advertising_1983",
        "title": "Ogilvy on Advertising",
        "author": "David Ogilvy",
        "lang": "en",
        "hearts": 3,
        "pub_year": 1983,
        "in_reading_list": False,
        "category": "CAT-10",
        "targets": ["website", "social_media_post", "article", "presentation"],
        "local_rel": None,
        "dest_filename": "CW_Ogilvy_David_Ogilvy_on_Advertising_1983_en.pdf",
        "notes": "Entsyklopediya reklamnoho remesla (1983): vizualni yakori, pidpysy pid foto, dovhyy tekst vs korotkyy tekst i 'velyka ideya'.",
    },
    {
        "id": "cw_halbert_boron_letters_1984",
        "title": "The Boron Letters",
        "author": "Gary C. Halbert",
        "lang": "en",
        "hearts": 3,
        "pub_year": 1984,
        "in_reading_list": False,
        "category": "CAT-10",
        "targets": ["email", "website", "social_media_post"],
        "local_rel": None,
        "dest_filename": "CW_Halbert_Gary_The_Boron_Letters_1984_en.epub",
        "notes": "Lehendarni lysty Hari Halberta synovi (1984): 'starving crowd', A-pile vs B-pile, perepysuvannya velykykh reklam vid ruky ta rytm rechen.",
    },
    {
        "id": "cw_sugarman_adweek_copywriting_handbook_1998",
        "title": "The Adweek Copywriting Handbook",
        "author": "Joseph Sugarman",
        "lang": "en",
        "hearts": 3,
        "pub_year": 1998,
        "in_reading_list": False,
        "category": "CAT-10",
        "targets": ["website", "email", "social_media_post", "article"],
        "local_rel": None,
        "dest_filename": "CW_Sugarman_Joseph_Adweek_Copywriting_Handbook_1998_en.epub",
        "notes": "Pryntsyp 'slyzkoyi hirky' (slippery slide) Dzhozefa Shuharmana (1998): yedyna meta pershoho rechennya -- zmusyty prochytaty druhe, aksiomy zaluchennya ta nasinnya tsikavosti.",
    },
    {
        "id": "cw_sugarman_triggers_1999",
        "title": "Triggers: 30 Sales Tools You Can Use to Control the Mind of Your Prospect",
        "author": "Joseph Sugarman",
        "lang": "en",
        "hearts": 2,
        "pub_year": 1999,
        "in_reading_list": False,
        "category": "CAT-10",
        "targets": ["website", "email", "social_media_post"],
        "local_rel": None,
        "dest_filename": "CW_Sugarman_Joseph_Triggers_1999_en.epub",
        "notes": "30 psykholohichnykh tryheriv pokupky (1999): zaperechennya-znyattya, spetsyfichnist, dokaz, chesnist, zaluchenist i terminovist.",
    },
    {
        "id": "cw_reeves_reality_in_advertising_1961",
        "title": "Reality in Advertising",
        "author": "Rosser Reeves",
        "lang": "en",
        "hearts": 3,
        "pub_year": 1961,
        "in_reading_list": False,
        "category": "CAT-10",
        "targets": ["website", "presentation", "social_media_post"],
        "local_rel": None,
        "dest_filename": "CW_Reeves_Rosser_Reality_in_Advertising_1961_en.epub",
        "notes": "Pershodzherelo kontseptsiyi USP -- Unique Selling Proposition (1961): kozhne oholoshennya musyt davaty chytachevi chitku, unikalnu y vahomu obitsyanku.",
    },
    {
        "id": "cw_schwab_how_to_write_good_advertisement_1962",
        "title": "How to Write a Good Advertisement",
        "author": "Victor O. Schwab",
        "lang": "en",
        "hearts": 2,
        "pub_year": 1962,
        "in_reading_list": False,
        "category": "CAT-10",
        "targets": ["website", "email", "article"],
        "local_rel": None,
        "dest_filename": "CW_Schwab_Victor_How_to_Write_Good_Advertisement_1962_en.epub",
        "notes": "Klasyka 1962 roku: 100 naykrashchykh zaholovkiv ta 5-krokova formula reklamy (pryverny uvahu -> pokazhy vyhodu -> dovedy -> perekonay vkhopyty -> poprosy diyi).",
    },
    {
        "id": "cw_bly_copywriters_handbook_2020",
        "title": "The Copywriter's Handbook: A Step-by-Step Guide to Writing Copy That Sells (4th ed.)",
        "author": "Robert W. Bly",
        "lang": "en",
        "hearts": 3,
        "pub_year": 2020,
        "in_reading_list": False,
        "category": "CAT-10",
        "targets": ["website", "email", "social_media_post", "article"],
        "local_rel": None,
        "dest_filename": "CW_Bly_Robert_Copywriters_Handbook_2020_en.epub",
        "notes": "Suchasnyy standart industriyi (4-te vyd., 2020): B2B/B2C kopiraytynh, formula 4U, lendinhy, email-lantsyuzhky ta robota z tekhnichnymy produktamy.",
    },
    {
        "id": "cw_bird_commonsense_direct_marketing_2007",
        "title": "Commonsense Direct and Digital Marketing (5th ed.)",
        "author": "Drayton Bird",
        "lang": "en",
        "hearts": 2,
        "pub_year": 2007,
        "in_reading_list": False,
        "category": "CAT-10",
        "targets": ["email", "website", "article"],
        "local_rel": None,
        "dest_filename": "CW_Bird_Drayton_Commonsense_Direct_Marketing_2007_en.epub",
        "notes": "Brytanska klasyka pryamoho marketynhu vid Dreytona Berda (2007), yaku vysoko tsinuvav Devid Ohilvi: yasnist offera i dystsyplina pryamoho vidhuku.",
    },
    {
        "id": "cw_sullivan_hey_whipple_squeeze_this_2016",
        "title": "Hey, Whipple, Squeeze This: The Classic Guide to Creating Great Ads (5th ed.)",
        "author": "Luke Sullivan, Edward Boches",
        "lang": "en",
        "hearts": 2,
        "pub_year": 2016,
        "in_reading_list": False,
        "category": "CAT-10",
        "targets": ["website", "social_media_post", "presentation"],
        "local_rel": None,
        "dest_filename": "CW_Sullivan_Luke_Hey_Whipple_Squeeze_This_2016_en.epub",
        "notes": "Kultovyy posibnyk z reklamnoho kreatyvu (5-te vyd., 2016): poshuk nespodivanoho kuta, skorochennya klishe ta robota v pari art-dyrektor + kopirayter.",
    },
    {
        "id": "cw_handley_everybody_writes_2014",
        "title": "Everybody Writes: Your Go-To Guide to Creating Ridiculously Good Content",
        "author": "Ann Handley",
        "lang": "en",
        "hearts": 2,
        "pub_year": 2014,
        "in_reading_list": False,
        "category": "CAT-10",
        "targets": ["website", "social_media_post", "email", "article"],
        "local_rel": None,
        "dest_filename": "CW_Handley_Ann_Everybody_Writes_2014_en.epub",
        "notes": "Praktychnyy standart kontent-kopiraytynhu (2014): 'pathological empathy', mikrovidchuttya brendu, redahuvannya ta struktura veb-tekstiv.",
    },
    {
        "id": "cw_wiebe_where_stellar_messages_come_from_2012",
        "title": "Where Stellar Messages Come From",
        "author": "Joanna Wiebe",
        "lang": "en",
        "hearts": 2,
        "pub_year": 2012,
        "in_reading_list": False,
        "category": "CAT-10",
        "targets": ["website", "email", "social_media_post"],
        "local_rel": None,
        "dest_filename": "CW_Wiebe_Joanna_Where_Stellar_Messages_Come_From_2012_en.epub",
        "notes": "Osnovy Conversion Copywriting / Voice of Customer (2012): vydobutok formulyuvan z vidhukiv kliyentiv i peretvorennya yikh na vysokokonversiyni zaholovky.",
    },
    {
        "id": "cw_maslen_persuasive_copywriting_2015",
        "title": "Persuasive Copywriting: Using Psychology to Influence, Engage and Sell",
        "author": "Andy Maslen",
        "lang": "en",
        "hearts": 2,
        "pub_year": 2015,
        "in_reading_list": False,
        "category": "CAT-10",
        "targets": ["website", "email", "article"],
        "local_rel": None,
        "dest_filename": "CW_Maslen_Andy_Persuasive_Copywriting_2015_en.epub",
        "notes": "Prykladna psykholohiya perekonlyvoho pysma (2015): emotsiyne yadro ratsionalnykh arhumentiv, rytm, sotsialnyy dokaz i struktura CTA.",
    },
    {
        "id": "cw_miller_building_a_storybrand_2017",
        "title": "Building a StoryBrand: Clarify Your Message So Customers Will Listen",
        "author": "Donald Miller",
        "lang": "en",
        "hearts": 2,
        "pub_year": 2017,
        "in_reading_list": False,
        "category": "CAT-10",
        "targets": ["website", "presentation", "email", "social_media_post"],
        "local_rel": None,
        "dest_filename": "CW_Miller_Donald_Building_a_StoryBrand_2017_en.epub",
        "notes": "7-krokovyy naratyvnyy freymvork SB7 (2017): kliyent -- heroy, brend -- providnyk; yasnist tsinnisnoyi propozytsiyi za 5 sekund ('Grunt Test').",
    },
    {
        "id": "cw_heath_made_to_stick_2007",
        "title": "Made to Stick: Why Some Ideas Survive and Others Die",
        "author": "Chip Heath, Dan Heath",
        "lang": "en",
        "hearts": 3,
        "pub_year": 2007,
        "in_reading_list": False,
        "category": "CAT-10",
        "targets": ["website", "social_media_post", "speech", "article"],
        "local_rel": None,
        "dest_filename": "CW_Heath_Chip_Dan_Made_to_Stick_2007_en.epub",
        "notes": "Matrytsya SUCCESs (2007): Simple, Unexpected, Concrete, Credible, Emotional, Stories -- formula idey i slohaniv, shcho myttyevo zapam'yatovuyutsya.",
    },
    {
        "id": "cw_berger_contagious_2013",
        "title": "Contagious: Why Things Catch On",
        "author": "Jonah Berger",
        "lang": "en",
        "hearts": 2,
        "pub_year": 2013,
        "in_reading_list": False,
        "category": "CAT-10",
        "targets": ["social_media_post", "website", "article"],
        "local_rel": None,
        "dest_filename": "CW_Berger_Jonah_Contagious_2013_en.epub",
        "notes": "Doslidzhennya viralnosti STEPPS (2013): Social Currency, Triggers, Emotion, Public, Practical Value, Stories u virusnomu kopiraytynhu.",
    },
    {
        "id": "cw_ilyakhov_pishi_sokrashchay_2016_ru",
        "title": "Pyshy, sokrashchay: Kak sozdavat sylnyy tekst",
        "author": "Maksym Ylyakhov, Lyudmyla Sarycheva",
        "lang": "ru",
        "hearts": 2,
        "pub_year": 2016,
        "in_reading_list": False,
        "category": "CAT-10",
        "targets": ["website", "article", "email", "social_media_post"],
        "local_rel": None,
        "dest_filename": "CW_Ilyakhov_Sarycheva_Pishi_Sokrashchay_2016_ru.epub",
        "notes": "Praktykum informatsiynoho stylyu (2016): ochyshchennya tekstu vid slovesnoho smittya, shtampiv, otsinochnosti ta perekhid do faktiv i korysti dlya chytacha.",
    },
    {
        "id": "cw_ilyakhov_yasno_ponyatno_2020_ru",
        "title": "Yasno, ponyatno: Kak donosyt mysly y ubezhdat lyudey s pomoshchyu slov",
        "author": "Maksym Ylyakhov",
        "lang": "ru",
        "hearts": 2,
        "pub_year": 2020,
        "in_reading_list": False,
        "category": "CAT-10",
        "targets": ["website", "article", "presentation", "email"],
        "local_rel": None,
        "dest_filename": "CW_Ilyakhov_Maxim_Yasno_Ponyatno_2020_ru.epub",
        "notes": "Robota zi zmistom i vizualno-smyslovoyu podacheyu tekstu (2020): stsenariyi uvahy chytacha, pryklady, dokazy y syntaksychna yasnist.",
    },
    {
        "id": "cw_kaplunov_kopirayting_massovogo_porazheniya_2011_ru",
        "title": "Kopyraytynh massovoho porazhenyya",
        "author": "Denys Kaplunov",
        "lang": "ru",
        "hearts": 1,
        "pub_year": 2011,
        "in_reading_list": False,
        "category": "CAT-10",
        "targets": ["website", "email", "social_media_post"],
        "local_rel": None,
        "dest_filename": "CW_Kaplunov_Denis_Kopirayting_Massovogo_Porazheniya_2011_ru.epub",
        "notes": "Systematyzatsiya komertsiynoho kopiraytynhu (2011): alhorytmy zaholovkiv, formuly prodayuchykh tekstiv, robota z tsinoyu ta zaperechennyamy.",
    },
    {
        "id": "cw_kaplunov_neyrokopirayting_2013_ru",
        "title": "Neyrokopyraytynh: 100+ pryyomov vlyyanyya s pomoshchyu teksta",
        "author": "Denys Kaplunov",
        "lang": "ru",
        "hearts": 1,
        "pub_year": 2013,
        "in_reading_list": False,
        "category": "CAT-10",
        "targets": ["website", "email", "social_media_post"],
        "local_rel": None,
        "dest_filename": "CW_Kaplunov_Denis_Neyrokopirayting_2013_ru.epub",
        "notes": "Kataloh ponad 100 psykholohichnykh i movnykh pryyomiv pidsylennya perekonlyvosti komertsiynykh tekstiv (2013).",
    },
    {
        "id": "cw_kot_kopirayting_kak_ne_sest_sobaku_2012_ru",
        "title": "Kopyraytynh: kak ne sest sobaku. Sozdaem teksty, kotorye prodayut",
        "author": "Dmytryy Kot",
        "lang": "ru",
        "hearts": 1,
        "pub_year": 2012,
        "in_reading_list": False,
        "category": "CAT-10",
        "targets": ["website", "email", "social_media_post"],
        "local_rel": None,
        "dest_filename": "CW_Kot_Dmitriy_Kopirayting_2012_ru.epub",
        "notes": "Praktychnyy posibnyk z vidlashtuvannya vid konkurentiv, poshuku sylnykh vyhod ta struktury komertsiynykh propozytsiy (2012).",
    },
    {
        "id": "cw_slobodyanyuk_klad_dlya_kopiraytera_2010_ru",
        "title": "Klad dlya kopyraytera: Tekhnolohyya sozdanyya zakhvatyvayushchykh tekstov",
        "author": "Elyna Slobodyanyuk",
        "lang": "ru",
        "hearts": 2,
        "pub_year": 2010,
        "in_reading_list": False,
        "category": "CAT-10",
        "targets": ["website", "social_media_post", "article"],
        "local_rel": None,
        "dest_filename": "CW_Slobodyanyuk_Elina_Klad_dlya_Kopiraytera_2010_ru.epub",
        "notes": "Ukrayinska shkola neyminhu, slohanistyky ta reklamnoho tekstu (2010): fonosemantyka, tropy, rytorychni pryyomy ta stvorennya imen brendiv.",
    },
    {
        "id": "cw_repev_mudrost_reklamista_2006_ru",
        "title": "Mudrost reklamysta",
        "author": "Aleksandr Repev",
        "lang": "ru",
        "hearts": 2,
        "pub_year": 2006,
        "in_reading_list": False,
        "category": "CAT-10",
        "targets": ["website", "article", "presentation"],
        "local_rel": None,
        "dest_filename": "CW_Repev_Alexander_Mudrost_Reklamista_2006_ru.epub",
        "notes": "Krytychnyy rozbir marketynhovykh i reklamnykh tekstiv (2006): kliyentooriyentovanyy kopiraytynh, anty-kreatyv zarady kreatyvu ta opora na klasyku pryamoho vidhuku.",
    },
]


COPYWRITING_CATALOG_ENTRIES: list[dict[str, Any]] = (
    _make_open_access_catalog_entries()
    + enterprise_ops_LOCAL_COPYWRITING_ENTRIES
    + MODERN_WORLD_COPYWRITING_CANON
)


def _existing_book(dest: Path) -> Path | None:
    for cand in (dest, dest.with_suffix(".pdf"), dest.with_suffix(".epub"), dest.with_suffix(".djvu")):
        if cand.is_file():
            return cand
    return None


def _try_archive_identifier(ident: str, dest: Path, min_pages: int = 2) -> dict[str, Any] | None:
    try:
        meta_resp = requests.get(f"https://archive.org/metadata/{ident}", headers=HEADERS, timeout=REQUEST_TIMEOUT_S)
        if meta_resp.status_code != 200:
            return None
        files = meta_resp.json().get("files", [])
        sorted_files = sorted(
            (
                f
                for f in files
                if f.get("name", "").lower().endswith((".epub", ".pdf", ".djvu"))
                and not f.get("private")
                and "_encrypted" not in f.get("name", "").lower()
                and "_lcp" not in f.get("name", "").lower()
            ),
            key=lambda f: (0 if f["name"].lower().endswith(".epub") else (1 if f["name"].lower().endswith(".pdf") else 2)),
        )
        for f in sorted_files:
            fname = f.get("name", "")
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
                min_pages=min_pages,
            )
            if info:
                return info
    except (requests.RequestException, ValueError, KeyError, TypeError) as exc:
        logging.getLogger(__name__).warning("Archive identifier lookup failed for %s: %s", ident, exc)
        return None
    return None


def fetch_copywriting_canon(dest_dir: Path = COMMUNICATION_LIBRARY_DIR) -> Path:
    """Download and validate open-access pre-2022 copywriting canon into dest_dir."""
    _ = resolve_tqr_home()
    dest_dir.mkdir(parents=True, exist_ok=True)
    records: list[dict[str, Any]] = []

    for item in OPEN_ACCESS_TARGETS:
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
                    "actual_filename": existing.name,
                    "status": "already_exists",
                }
            )
            print(f"[EXISTS] {existing.name}")
            continue

        downloaded_info: dict[str, Any] | None = None

        for url in item.get("direct_urls", []):
            downloaded_info = download_verified_book(
                url,
                dest,
                Path(item["dest_filename"]).suffix,
                headers=HEADERS,
                validator=validate_book_bytes,
                timeout=REQUEST_TIMEOUT_S,
                min_bytes=MIN_BOOK_BYTES,
                max_bytes=MAX_BOOK_BYTES,
            )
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
                    params={"q": item["archive_query"], "fl[]": ["identifier", "title"], "rows": 5, "output": "json"},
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
                    "actual_filename": None,
                    "status": "skipped_unavailable",
                }
            )
            print(f"[SKIP] {item['dest_filename']}")

    manifest_path = dest_dir / "DOWNLOADED_COPYWRITING.json"
    part = manifest_path.with_name(manifest_path.name + ".part")
    part.write_text(json.dumps(records, indent=2, ensure_ascii=False) + "\n", encoding="utf-8")
    os.replace(part, manifest_path)
    print(f"\nManifest written: {manifest_path} (total={len(records)})")
    return manifest_path


if __name__ == "__main__":
    fetch_copywriting_canon()
