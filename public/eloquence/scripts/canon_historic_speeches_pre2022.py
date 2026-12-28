"""Pre-2022 canon of world historic speeches, manifestos, and pamphlets (CAT-11)."""

from __future__ import annotations

import hashlib
import json
import logging
import os
import subprocess
import tempfile
from pathlib import Path
from typing import Any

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
MIN_BOOK_BYTES = 8_000
MAX_BOOK_BYTES = 120_000_000

HEADERS: dict[str, str] = {
    "User-Agent": (
        "Mozilla/5.0 (X11; Linux x86_64) AppleWebKit/537.36 "
        "(KHTML, like Gecko) Chrome/131.0.0.0 Safari/537.36"
    ),
    "Accept": "application/epub+zip,application/pdf,application/json,text/html,*/*;q=0.8",
    "Accept-Language": "uk-UA,uk;q=0.9,en-US;q=0.8,en;q=0.7",
}


HISTORIC_SPEECHES_CATALOG_ENTRIES: list[dict[str, Any]] = [
    # --- OPEN-ACCESS WORLD ORATORY ANTHOLOGIES & PAMPHLETS (EN, <= 2022) ---
    {
        "id": "hs_bryan_worlds_famous_orations_1906_en",
        "title": "The World's Famous Orations",
        "author": "William Jennings Bryan (ed.)",
        "lang": "en",
        "pub_year": 1906,
        "hearts": 2,
        "in_reading_list": False,
        "category": "CAT-11",
        "targets": ["speech", "debate_qa", "article"],
        "local_rel": None,
        "dest_filename": "HS_Bryan_William_Jennings_Worlds_Famous_Orations_1906_en.epub",
        "notes": "Klasychna bahatotomna antolohiya svitovoho krasnomovstva (antychnist, Yevropa, Brytaniya, SShA).",
    },
    {
        "id": "hs_brewer_worlds_best_orations_1899_en",
        "title": "The World's Best Orations",
        "author": "David J. Brewer (ed.)",
        "lang": "en",
        "pub_year": 1899,
        "hearts": 2,
        "in_reading_list": False,
        "category": "CAT-11",
        "targets": ["speech", "debate_qa", "book"],
        "local_rel": None,
        "dest_filename": "HS_Brewer_David_Worlds_Best_Orations_1899_en.pdf",
        "notes": "Fundamentalna entsyklopediya promov vid naydavnishykh chasiv do kintsya XIX stolittya.",
    },
    {
        "id": "hs_cody_worlds_greatest_orations_1904_en",
        "title": "A Selection from the World's Greatest Orations",
        "author": "Sherwin Cody (ed.)",
        "lang": "en",
        "pub_year": 1904,
        "hearts": 2,
        "in_reading_list": False,
        "category": "CAT-11",
        "targets": ["speech", "article", "book"],
        "local_rel": None,
        "dest_filename": "HS_Cody_Sherwin_Worlds_Greatest_Orations_1904_en.pdf",
        "notes": "Dobirka vzirtsevykh promov Demosfena, Tsytserona, Berka, Linkolna ta in. z komentaryamy.",
    },
    {
        "id": "hs_depew_library_of_oratory_1902_en",
        "title": "The Library of Oratory: Ancient and Modern",
        "author": "Chauncey M. Depew (ed.)",
        "lang": "en",
        "pub_year": 1902,
        "hearts": 1,
        "in_reading_list": False,
        "category": "CAT-11",
        "targets": ["speech", "article"],
        "local_rel": None,
        "dest_filename": "HS_Depew_Chauncey_Library_of_Oratory_1902_en.pdf",
        "notes": "Antolohiya antychnykh i modernykh promov z krytychnymy narysamy pro oratoriv.",
    },
    {
        "id": "hs_adams_representative_british_orations_1884_en",
        "title": "Representative British Orations",
        "author": "Charles Kendall Adams (ed.)",
        "lang": "en",
        "pub_year": 1884,
        "hearts": 2,
        "in_reading_list": False,
        "category": "CAT-11",
        "targets": ["speech", "debate_qa", "rfc_adr_memo"],
        "local_rel": None,
        "dest_filename": "HS_Adams_Charles_Representative_British_Orations_1884_en.epub",
        "notes": "Parlamentske y politychne krasnomovstvo Brytaniyi (Pitt, Berk, Foks, Hladston, Dizraeli).",
    },
    {
        "id": "hs_johnston_american_orations_1896_en",
        "title": "American Orations: Studies in American Political History",
        "author": "Alexander Johnston (ed.)",
        "lang": "en",
        "pub_year": 1896,
        "hearts": 1,
        "in_reading_list": False,
        "category": "CAT-11",
        "targets": ["speech", "debate_qa"],
        "local_rel": None,
        "dest_filename": "HS_Johnston_Alexander_American_Orations_1896_en.pdf",
        "notes": "Amerykanski politychni promovy v istorychnomu konteksti stanovlennya respubliky.",
    },
    {
        "id": "hs_paine_common_sense_1776_en",
        "title": "Common Sense & The American Crisis / Rights of Man",
        "author": "Thomas Paine",
        "lang": "en",
        "pub_year": 1776,
        "hearts": 3,
        "in_reading_list": False,
        "category": "CAT-11",
        "targets": ["article", "speech", "book"],
        "local_rel": None,
        "dest_filename": "HS_Paine_Thomas_Common_Sense_1776_en.epub",
        "notes": "Etalon politychnoho pamfletu: yasna mova, moralna syla y bezposerednye zvernennya do hromadyan.",
    },
    {
        "id": "hs_hamilton_madison_jay_federalist_1788_en",
        "title": "The Federalist (The Federalist Papers)",
        "author": "Alexander Hamilton, James Madison, John Jay",
        "lang": "en",
        "pub_year": 1788,
        "hearts": 3,
        "in_reading_list": False,
        "category": "CAT-11",
        "targets": ["rfc_adr_memo", "article", "debate_qa"],
        "local_rel": None,
        "dest_filename": "HS_Hamilton_Madison_Jay_Federalist_1788_en.epub",
        "notes": "Klasyka konstytutsiynoyi arhumentatsiyi: 85 ese na zakhyst ratyfikatsiyi Konstytutsiyi SShA.",
    },
    {
        "id": "hs_burke_conciliation_and_reflections_en",
        "title": "Speech on Conciliation with America & Reflections on the Revolution in France",
        "author": "Edmund Burke",
        "lang": "en",
        "pub_year": 1790,
        "hearts": 2,
        "in_reading_list": False,
        "category": "CAT-11",
        "targets": ["speech", "article", "debate_qa"],
        "local_rel": None,
        "dest_filename": "HS_Burke_Edmund_Conciliation_and_Reflections_1790_en.pdf",
        "notes": "Parlamentska arkhitektura arhumentatsiyi y politychna filosofiya pomirkovanosti.",
    },
    {
        "id": "hs_mill_on_liberty_1859_en",
        "title": "On Liberty",
        "author": "John Stuart Mill",
        "lang": "en",
        "pub_year": 1859,
        "hearts": 3,
        "in_reading_list": False,
        "category": "CAT-11",
        "targets": ["article", "debate_qa", "book"],
        "local_rel": None,
        "dest_filename": "HS_Mill_John_Stuart_On_Liberty_1859_en.pdf",
        "notes": "Filosofskyy manifest svobody slova ta vidkrytoyi publichnoyi dyskusiyi.",
    },
    {
        "id": "hs_douglass_orations_fourth_of_july_1852_en",
        "title": "My Bondage and My Freedom (incl. 'What to the Slave Is the Fourth of July?')",
        "author": "Frederick Douglass",
        "lang": "en",
        "pub_year": 1855,
        "hearts": 3,
        "in_reading_list": False,
        "category": "CAT-11",
        "targets": ["speech", "article", "book"],
        "local_rel": None,
        "dest_filename": "HS_Douglass_Frederick_My_Bondage_and_My_Freedom_1855_en.epub",
        "notes": "Vershyna abolitsionistskoho krasnomovstva: moralna ironiya, kontrast i osobystyy holos.",
    },
    {
        "id": "hs_zola_jaccuse_dreyfus_1898_en",
        "title": "The Dreyfus Case: Four Letters to France ('J'Accuse...!')",
        "author": "Emile Zola",
        "lang": "en",
        "pub_year": 1898,
        "hearts": 3,
        "in_reading_list": False,
        "category": "CAT-11",
        "targets": ["article", "speech", "debate_qa"],
        "local_rel": None,
        "dest_filename": "HS_Zola_Emile_Dreyfus_JAccuse_1898_en.pdf",
        "notes": "Lehendarnyy publichnyy lyst-zvynuvachennya: anafora 'Ya zvynuvachuyu' yak zbroya hromadyanskoyi sovisti.",
    },
    {
        "id": "hs_thucydides_pericles_funeral_oration_en",
        "title": "History of the Peloponnesian War (incl. Pericles' Funeral Oration)",
        "author": "Thucydides",
        "lang": "en",
        "pub_year": 1874,
        "hearts": 3,
        "in_reading_list": False,
        "category": "CAT-11",
        "targets": ["speech", "article", "book"],
        "local_rel": None,
        "dest_filename": "HS_Thucydides_Peloponnesian_War_Pericles_Oration_en.epub",
        "notes": "Pershodzherelo Nadhrobnoyi promovy Perikla -- nayvidomishoho himnu demokratiyi v antychnosti.",
    },
    {
        "id": "hs_luther_ninety_five_theses_primary_works_en",
        "title": "Ninety-Five Theses & Primary Reformation Treatises",
        "author": "Martin Luther",
        "lang": "en",
        "pub_year": 1896,
        "hearts": 2,
        "in_reading_list": False,
        "category": "CAT-11",
        "targets": ["article", "debate_qa", "rfc_adr_memo"],
        "local_rel": None,
        "dest_filename": "HS_Luther_Martin_Primary_Works_Theses_1896_en.epub",
        "notes": "Tezy y traktaty Reformatsiyi: polemichna teza yak instrument istorychnoho zlamu.",
    },
    {
        "id": "hs_wilson_war_addresses_fourteen_points_1918_en",
        "title": "President Wilson's State Papers and Addresses (incl. Fourteen Points)",
        "author": "Woodrow Wilson",
        "lang": "en",
        "pub_year": 1918,
        "hearts": 2,
        "in_reading_list": False,
        "category": "CAT-11",
        "targets": ["speech", "rfc_adr_memo", "article"],
        "local_rel": None,
        "dest_filename": "HS_Wilson_Woodrow_State_Papers_Fourteen_Points_1918_en.pdf",
        "notes": "14 punktiv Vilsona y derzhavni zvernennya pro povoyennyy svitoporyadok i pravo natsiy.",
    },
    # --- UKRAINIAN STATE-BUILDING MANIFESTOS, PAMPHLETS & SPEECHES (UK, <= 2022) ---
    {
        "id": "hs_orlyk_konstytutsiya_1710_uk",
        "title": "Pakty i Konstytutsiyi prav i volnostey Viyska Zaporozkoho (Konstytutsiya Pylypa Orlyka)",
        "author": "Pylyp Orlyk",
        "lang": "uk",
        "pub_year": 1710,
        "hearts": 3,
        "in_reading_list": False,
        "category": "CAT-11",
        "targets": ["rfc_adr_memo", "article", "book"],
        "local_rel": None,
        "dest_filename": "HS_Orlyk_Pylyp_Konstytutsiya_1710_uk.epub",
        "notes": "Persha ukrayinska konstytutsiyna uhoda (1710): podil vlady, dohovirne pravo y suverenitet.",
    },
    {
        "id": "hs_kostomarov_knyha_buttya_ukrainskoho_narodu_1846_uk",
        "title": "Knyha buttya ukrayinskoho narodu (Zakon Bozhyy)",
        "author": "Mykola Kostomarov",
        "lang": "uk",
        "pub_year": 1846,
        "hearts": 3,
        "in_reading_list": False,
        "category": "CAT-11",
        "targets": ["speech", "article", "book"],
        "local_rel": None,
        "dest_filename": "HS_Kostomarov_Mykola_Knyha_Buttya_1846_uk.epub",
        "notes": "Prohramnyy manifest Kyrylo-Mefodiyivskoho bratstva v bibliyno-rytorychniy kadentsiyi.",
    },
    {
        "id": "hs_mikhnovsky_samostiyna_ukraina_1900_uk",
        "title": "Samostiyna Ukrayina",
        "author": "Mykola Mikhnovskyy",
        "lang": "uk",
        "pub_year": 1900,
        "hearts": 3,
        "in_reading_list": False,
        "category": "CAT-11",
        "targets": ["speech", "article", "debate_qa"],
        "local_rel": None,
        "dest_filename": "HS_Mikhnovsky_Mykola_Samostiyna_Ukraina_1900_uk.epub",
        "notes": "Pershyy modernyy politychnyy manifest povnoyi derzhavnoyi nezalezhnosti Ukrayiny.",
    },
    {
        "id": "hs_franko_poza_mezhamy_mozhlyvoho_1900_uk",
        "title": "Poza mezhamy mozhlyvoho",
        "author": "Ivan Franko",
        "lang": "uk",
        "pub_year": 1900,
        "hearts": 3,
        "in_reading_list": False,
        "category": "CAT-11",
        "targets": ["article", "speech", "debate_qa"],
        "local_rel": None,
        "dest_filename": "HS_Franko_Ivan_Poza_Mezhamy_Mozhlyvoho_1900_uk.epub",
        "notes": "Prohramne ese Ivana Franka pro ideal politychnoyi samostiynosti ta podolannya zneviry.",
    },
    {
        "id": "hs_unr_chotyry_universaly_1917_1918_uk",
        "title": "I-IV Universaly Ukrayinskoyi Tsentralnoyi Rady (1917-1918)",
        "author": "Ukrayinska Tsentralna Rada",
        "lang": "uk",
        "pub_year": 1918,
        "hearts": 3,
        "in_reading_list": False,
        "category": "CAT-11",
        "targets": ["speech", "article", "rfc_adr_memo"],
        "local_rel": None,
        "dest_filename": "HS_UNR_Chotyry_Universaly_1917_1918_uk.epub",
        "notes": "Chotyry derzhavotvorchi universaly UTsR: evolyutsiya vid avtonomiyi do nezalezhnosti UNR.",
    },
    {
        "id": "hs_dzyuba_internatsionalizm_chy_rusyfikatsiya_1965_uk",
        "title": "Internatsionalizm chy rusyfikatsiya?",
        "author": "Ivan Dzyuba",
        "lang": "uk",
        "pub_year": 1965,
        "hearts": 3,
        "in_reading_list": False,
        "category": "CAT-11",
        "targets": ["article", "debate_qa", "book"],
        "local_rel": None,
        "dest_filename": "HS_Dzyuba_Ivan_Internatsionalizm_chy_Rusyfikatsiya_1965_uk.epub",
        "notes": "Fundamentalnyy traktat shistdesyatnytstva: arhumentatsiya proty imperskoyi asymilyatsiyi.",
    },
    {
        "id": "hs_chornovil_lykho_z_rozumu_1967_uk",
        "title": "Lykho z rozumu (Portrety dvadtsyaty 'zlochyntsiv')",
        "author": "V'yacheslav Chornovil",
        "lang": "uk",
        "pub_year": 1967,
        "hearts": 3,
        "in_reading_list": False,
        "category": "CAT-11",
        "targets": ["article", "debate_qa", "book"],
        "local_rel": None,
        "dest_filename": "HS_Chornovil_Vyacheslav_Lykho_z_Rozumu_1967_uk.pdf",
        "notes": "Dokumentalno-publitsystychnyy manifest zakhystu represovanykh ukrayinskykh dysydentiv.",
    },
    # --- 20TH/21ST-CENTURY CANON CATALOG ENTRIES (<= 2022, CAT-11) ---
    {
        "id": "hs_safire_lend_me_your_ears_2004",
        "title": "Lend Me Your Ears: Great Speeches in History",
        "author": "William Safire (ed.)",
        "lang": "en",
        "pub_year": 2004,
        "hearts": 3,
        "in_reading_list": False,
        "category": "CAT-11",
        "targets": ["speech", "article", "book"],
        "local_rel": None,
        "dest_filename": "HS_Safire_William_Lend_Me_Your_Ears_2004_en.epub",
        "notes": "Naypovnisha suchasna antolohiya istorychnykh promov iz rytorychnym analizom Vilyama Safira.",
    },
    {
        "id": "hs_montefiore_speeches_that_changed_the_world_2005",
        "title": "Speeches That Changed the World",
        "author": "Simon Sebag Montefiore",
        "lang": "en",
        "pub_year": 2005,
        "hearts": 2,
        "in_reading_list": False,
        "category": "CAT-11",
        "targets": ["speech", "article"],
        "local_rel": None,
        "dest_filename": "HS_Montefiore_Speeches_That_Changed_the_World_2005_en.epub",
        "notes": "Klyuchovi promovy svitovoyi istoriyi ta yikhniy vplyv na perebih politychnykh kryz.",
    },
    {
        "id": "hs_macarthur_twentieth_century_speeches_1999",
        "title": "The Penguin Book of Twentieth-Century Speeches",
        "author": "Brian MacArthur (ed.)",
        "lang": "en",
        "pub_year": 1999,
        "hearts": 2,
        "in_reading_list": False,
        "category": "CAT-11",
        "targets": ["speech", "article"],
        "local_rel": None,
        "dest_filename": "HS_MacArthur_Brian_Twentieth_Century_Speeches_1999_en.epub",
        "notes": "Antolohiya holovnykh promov XX stolittya: Cherchyll, Ruzvelt, Kinh, Mandela, Havel.",
    },
    {
        "id": "hs_mandela_i_am_prepared_to_die_1964",
        "title": "I Am Prepared to Die (Statement from the Dock at the Rivonia Trial)",
        "author": "Nelson Mandela",
        "lang": "en",
        "pub_year": 1964,
        "hearts": 3,
        "in_reading_list": False,
        "category": "CAT-11",
        "targets": ["speech", "debate_qa"],
        "local_rel": None,
        "dest_filename": "HS_Mandela_Nelson_I_Am_Prepared_to_Die_1964_en.pdf",
        "notes": "Sudova promova-manifest Nelsona Mandely: hidnist, etos i hotovnist do zhertvy zarady svobody.",
    },
    {
        "id": "hs_mlk_i_have_a_dream_birmingham_1963",
        "title": "I Have a Dream & Letter from Birmingham Jail",
        "author": "Martin Luther King Jr.",
        "lang": "en",
        "pub_year": 1963,
        "hearts": 3,
        "in_reading_list": False,
        "category": "CAT-11",
        "targets": ["speech", "article"],
        "local_rel": None,
        "dest_filename": "HS_King_Martin_Luther_I_Have_a_Dream_Birmingham_1963_en.pdf",
        "notes": "Rytm anafory, muzychnist movy ta moralna arhumentatsiya nenasylnytskoho sprotyvu.",
    },
    {
        "id": "hs_havel_power_of_the_powerless_1978",
        "title": "The Power of the Powerless (Moc bezmocnych)",
        "author": "Vaclav Havel",
        "lang": "en",
        "pub_year": 1978,
        "hearts": 3,
        "in_reading_list": False,
        "category": "CAT-11",
        "targets": ["article", "speech", "book"],
        "local_rel": None,
        "dest_filename": "HS_Havel_Vaclav_Power_of_the_Powerless_1978_en.pdf",
        "notes": "Klasychne ese-manifest skhidnoyevropeyskoho dysydentstva pro 'zhyttya u pravdi'.",
    },
    {
        "id": "hs_jfk_inaugural_and_berlin_speeches_1963",
        "title": "Inaugural Address & 'Ich bin ein Berliner'",
        "author": "John F. Kennedy",
        "lang": "en",
        "pub_year": 1963,
        "hearts": 2,
        "in_reading_list": False,
        "category": "CAT-11",
        "targets": ["speech"],
        "local_rel": None,
        "dest_filename": "HS_Kennedy_John_F_Inaugural_and_Berlin_1963_en.pdf",
        "notes": "Antyteza ta khiazm u politychnomu krasnomovstvi ('Ne pytay, shcho krayina mozhe zrobyty dlya tebe...').",
    },
    {
        "id": "hs_fdr_four_freedoms_fireside_chats_1941",
        "title": "The Four Freedoms & Fireside Chats",
        "author": "Franklin D. Roosevelt",
        "lang": "en",
        "pub_year": 1941,
        "hearts": 2,
        "in_reading_list": False,
        "category": "CAT-11",
        "targets": ["speech", "article"],
        "local_rel": None,
        "dest_filename": "HS_Roosevelt_Franklin_Four_Freedoms_1941_en.pdf",
        "notes": "Radiorytoryka doviry ta mobilizatsiyi natsiyi cherez obraz chotyrokh svobod.",
    },
    {
        "id": "hs_de_gaulle_appel_18_juin_1940",
        "title": "Appel du 18 Juin (Appeal of 18 June)",
        "author": "Charles de Gaulle",
        "lang": "en",
        "pub_year": 1940,
        "hearts": 2,
        "in_reading_list": False,
        "category": "CAT-11",
        "targets": ["speech"],
        "local_rel": None,
        "dest_filename": "HS_De_Gaulle_Charles_Appel_18_Juin_1940_en.pdf",
        "notes": "Korotke radiozvernennya oporu: yak kilka abzatsiv zminyuyut politychnu sub'yektnist natsiyi.",
    },
    {
        "id": "hs_gandhi_quit_india_speeches_1942",
        "title": "Quit India Speeches & Hind Swaraj",
        "author": "Mahatma Gandhi",
        "lang": "en",
        "pub_year": 1942,
        "hearts": 2,
        "in_reading_list": False,
        "category": "CAT-11",
        "targets": ["speech", "article"],
        "local_rel": None,
        "dest_filename": "HS_Gandhi_Mahatma_Quit_India_Speeches_1942_en.pdf",
        "notes": "Rytoryka satyahrakhy: poyednannya moralnoyi tverdosti, prostoty y masovoyi solidarnosti.",
    },
    {
        "id": "hs_sieyes_what_is_the_third_estate_1789",
        "title": "What Is the Third Estate? (Qu'est-ce que le Tiers-Etat?)",
        "author": "Emmanuel-Joseph Sieyes",
        "lang": "en",
        "pub_year": 1789,
        "hearts": 2,
        "in_reading_list": False,
        "category": "CAT-11",
        "targets": ["article", "debate_qa"],
        "local_rel": None,
        "dest_filename": "HS_Sieyes_What_Is_the_Third_Estate_1789_en.pdf",
        "notes": "Pamflet Frantsuzkoyi revolyutsiyi: triada rytorychnykh zapytan na pochatku tekstu.",
    },
    {
        "id": "hs_jobs_stanford_commencement_2005",
        "title": "Stanford Commencement Address ('Stay Hungry, Stay Foolish')",
        "author": "Steve Jobs",
        "lang": "en",
        "pub_year": 2005,
        "hearts": 3,
        "in_reading_list": False,
        "category": "CAT-11",
        "targets": ["speech", "presentation"],
        "local_rel": None,
        "dest_filename": "HS_Jobs_Steve_Stanford_Commencement_2005_en.pdf",
        "notes": "Trychastynna opovidna struktura ('connecting the dots', lyubov i vtrata, smert) yak vzirets XXI st.",
    },
]


ARCHIVE_SOURCES: dict[str, dict[str, Any]] = {
    "hs_bryan_worlds_famous_orations_1906_en": {
        "archive_ids": ["worldsfamousorat0000will_w4v4", "worldsfamousorat07will"],
        "query": 'title:("World\'s Famous Orations") AND creator:(Bryan) AND year:[1700 TO 2022] AND mediatype:(texts)',
    },
    "hs_brewer_worlds_best_orations_1899_en": {
        "archive_ids": ["worldsbestoratio08brewuoft", "worldsbestorati01schugoog"],
        "query": 'title:("World\'s Best Orations") AND creator:(Brewer) AND year:[1700 TO 2022] AND mediatype:(texts)',
    },
    "hs_cody_worlds_greatest_orations_1904_en": {
        "archive_ids": ["selectionfromwor0000sher"],
        "query": 'title:("World\'s Great Orations" OR "Greatest Orations") AND creator:(Cody) AND year:[1700 TO 2022] AND mediatype:(texts)',
    },
    "hs_depew_library_of_oratory_1902_en": {
        "archive_ids": ["libraryoforatory07depeuoft", "oratory13depeuoft"],
        "query": 'title:("Library of Oratory") AND creator:(Depew) AND year:[1700 TO 2022] AND mediatype:(texts)',
    },
    "hs_adams_representative_british_orations_1884_en": {
        "archive_ids": ["representativebr00adamuoft", "representativebr02adam"],
        "query": 'title:("Representative British Orations") AND year:[1700 TO 2022] AND mediatype:(texts)',
    },
    "hs_johnston_american_orations_1896_en": {
        "archive_ids": ["americanoration02woodgoog", "cu31924024834412"],
        "query": 'title:("American Orations") AND creator:(Johnston) AND year:[1700 TO 2022] AND mediatype:(texts)',
    },
    "hs_paine_common_sense_1776_en": {
        "archive_ids": ["commonsense50pain", "commonsenseaddre00pain_3"],
        "query": 'title:("Common Sense") AND creator:(Paine) AND year:[1776 TO 1950] AND mediatype:(texts)',
    },
    "hs_hamilton_madison_jay_federalist_1788_en": {
        "archive_ids": ["federalistonnew01jaygoog", "federalistacomm02jaygoog"],
        "query": 'title:("The Federalist") AND creator:(Hamilton) AND year:[1788 TO 1950] AND mediatype:(texts)',
    },
    "hs_burke_conciliation_and_reflections_en": {
        "archive_ids": ["speechamerica00burkrich", "india.history.resource.110842"],
        "query": 'title:("Conciliation with America") AND creator:(Burke) AND year:[1775 TO 1950] AND mediatype:(texts)',
    },
    "hs_mill_on_liberty_1859_en": {
        "archive_ids": ["johnstuartmillt02millgoog", "in.ernet.dli.2015.31042"],
        "query": 'title:("On Liberty") AND creator:(Mill) AND year:[1859 TO 1950] AND mediatype:(texts)',
    },
    "hs_douglass_orations_fourth_of_july_1852_en": {
        "archive_ids": ["mybondagemyfreed6062doug", "DKC0119"],
        "query": 'title:("My Bondage and My Freedom") AND creator:(Douglass) AND year:[1855 TO 1950] AND mediatype:(texts)',
    },
    "hs_zola_jaccuse_dreyfus_1898_en": {
        "archive_ids": ["laffairedreyfus00zola"],
        "query": 'title:("L\'affaire Dreyfus" OR "Dreyfus") AND creator:(Zola) AND year:[1898 TO 1950] AND mediatype:(texts)',
    },
    "hs_thucydides_pericles_funeral_oration_en": {
        "archive_ids": ["historyofpelop00thucuoft", "historypeloponn05arnogoog"],
        "query": 'title:("History of the Peloponnesian War") AND creator:(Thucydides) AND year:[1800 TO 1950] AND mediatype:(texts)',
    },
    "hs_luther_ninety_five_theses_primary_works_en": {
        "archive_ids": ["luthersprimarywx00luthuoft", "ninetyfivetheses0036mart"],
        "query": 'title:("Primary Works" OR "Ninety-five Theses") AND creator:(Luther) AND year:[1800 TO 1950] AND mediatype:(texts)',
    },
    "hs_wilson_war_addresses_fourteen_points_1918_en": {
        "archive_ids": ["presidentwilson00wilsgoog", "preswilsonstate00newyrich"],
        "query": 'title:("State Papers and Addresses" OR "War Addresses") AND creator:(Wilson) AND year:[1914 TO 1925] AND mediatype:(texts)',
    },
    "hs_dzyuba_internatsionalizm_chy_rusyfikatsiya_1965_uk": {
        "archive_ids": ["dzyuba2005", "ivan-dzyuba-internationalism-or-russification-a-study-in-the-soviet-nationalitie"],
        "query": 'title:("Internatsionalizm chy rusyfikatsiya") AND year:[1965 TO 2022] AND mediatype:(texts)',
    },
}


WIKISOURCE_SOURCES: dict[str, dict[str, Any]] = {
    "hs_orlyk_konstytutsiya_1710_uk": {
        "api": "https://uk.wikisource.org/w/api.php",
        "pages": ["Konstytutsiya Pylypa Orlyka"],
        "lang": "uk",
    },
    "hs_kostomarov_knyha_buttya_ukrainskoho_narodu_1846_uk": {
        "api": "https://uk.wikisource.org/w/api.php",
        "pages": ["Knyhy bytiya ukrayinskoho narodu (1921)/Knyhy bytiya ukrayinskoho narodu"],
        "lang": "uk",
    },
    "hs_mikhnovsky_samostiyna_ukraina_1900_uk": {
        "api": "https://uk.wikisource.org/w/api.php",
        "pages": ["Samostiyna Ukrayina (Mikhnovskyy, 1900)"],
        "lang": "uk",
    },
    "hs_unr_chotyry_universaly_1917_1918_uk": {
        "api": "https://uk.wikisource.org/w/api.php",
        "pages": [
            "Pershyy Universal Ukrayinskoyi Tsentralnoyi Rady",
            "Druhyy Universal Ukrayinskoyi Tsentralnoyi Rady",
            "Tretiy Universal Ukrayinskoyi Tsentralnoyi Rady",
            "Chetvertyy Universal Ukrayinskoyi Tsentralnoyi Rady",
        ],
        "lang": "uk",
    },
}


def _existing_hs_book(dest: Path) -> Path | None:
    for cand in (dest, dest.with_suffix(".epub"), dest.with_suffix(".pdf"), dest.with_suffix(".djvu")):
        if cand.is_file() and cand.stat().st_size >= MIN_BOOK_BYTES:
            return cand
    return None


def _try_archive_identifier(ident: str, dest: Path, min_pages: int = 2) -> dict[str, Any] | None:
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
            and "encrypted" not in f.get("name", "").lower()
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
    return None


def _clean_wikisource_html(raw_html: str) -> str:
    soup = BeautifulSoup(raw_html, "html.parser")
    for sel in (
        ".mw-editsection",
        ".ws-noexport",
        ".noprint",
        "#toc",
        ".toc",
        "table.ambox",
        "style",
        "script",
    ):
        for el in soup.select(sel):
            el.decompose()
    return str(soup)


def _compile_wikisource_epub(item: dict[str, Any], spec: dict[str, Any], dest: Path) -> dict[str, Any] | None:
    if not PANDOC_BIN.is_file():
        return None
    sections: list[str] = []
    source_urls: list[str] = []
    api_url = spec["api"]
    for page_title in spec["pages"]:
        resp = requests.get(
            api_url,
            params={"action": "parse", "page": page_title, "prop": "text", "format": "json"},
            headers=HEADERS,
            timeout=REQUEST_TIMEOUT_S,
        )
        if resp.status_code != 200:
            continue
        payload = resp.json()
        if "parse" not in payload:
            continue
        html_fragment = _clean_wikisource_html(payload["parse"]["text"]["*"])
        sections.append(f"<section><h1>{page_title}</h1>\n{html_fragment}\n</section>")
        source_urls.append(f"https://uk.wikisource.org/wiki/{page_title.replace(' ', '_')}")

    if not sections:
        return None

    full_html = (
        "<!DOCTYPE html>\n"
        f'<html lang="{spec.get("lang", "uk")}">\n'
        "<head><meta charset=\"utf-8\">"
        f"<title>{item['title']}</title></head>\n"
        "<body>\n"
        + "\n<hr/>\n".join(sections)
        + "\n</body></html>\n"
    )

    with tempfile.TemporaryDirectory(prefix="hs_ws_") as tmpdir:
        tmp = Path(tmpdir)
        html_path = tmp / "source.html"
        epub_path = tmp / "out.epub"
        html_path.write_text(full_html, encoding="utf-8")
        res = subprocess.run(
            [
                str(PANDOC_BIN),
                str(html_path),
                "-f",
                "html",
                "-t",
                "epub",
                "--metadata",
                f"title={item['title']}",
                "--metadata",
                f"author={item['author']}",
                "--metadata",
                f"lang={spec.get('lang', 'uk')}",
                "-o",
                str(epub_path),
            ],
            stdin=subprocess.DEVNULL,
            capture_output=True,
            text=True,
            timeout=90,
            shell=False,
        )
        if res.returncode != 0 or not epub_path.is_file():
            return None
        data = epub_path.read_bytes()
        meta = validate_book_bytes(data, ".epub")
        final_dest = dest.with_suffix(".epub")
        part = final_dest.with_name(final_dest.name + ".part")
        part.write_bytes(data)
        os.replace(part, final_dest)
        return {
            "filename": final_dest.name,
            "sha256": hashlib.sha256(data).hexdigest(),
            "bytes": len(data),
            "resolved_url": "; ".join(source_urls),
            **meta,
        }


def fetch_historic_speeches_canon(dest_dir: Path = COMMUNICATION_LIBRARY_DIR) -> Path:
    """Download and validate pre-2022 historic speeches & manifestos into dest_dir."""
    _ = resolve_tqr_home()
    dest_dir.mkdir(parents=True, exist_ok=True)

    entry_by_id = {e["id"]: e for e in HISTORIC_SPEECHES_CATALOG_ENTRIES}
    records: list[dict[str, Any]] = []

    for slug, spec in ARCHIVE_SOURCES.items():
        item = entry_by_id[slug]
        dest = dest_dir / item["dest_filename"]
        existing = _existing_hs_book(dest)
        if existing is not None:
            records.append({**item, "actual_filename": existing.name, "status": "already_exists"})
            print(f"[EXISTS][Archive] {existing.name}")
            continue

        downloaded_info: dict[str, Any] | None = None
        for ident in spec.get("archive_ids", []):
            downloaded_info = _try_archive_identifier(ident, dest)
            if downloaded_info:
                break

        if not downloaded_info and spec.get("query"):
            try:
                adv = requests.get(
                    "https://archive.org/advancedsearch.php",
                    params={"q": spec["query"], "fl[]": ["identifier", "title"], "rows": 5, "output": "json"},
                    headers=HEADERS,
                    timeout=REQUEST_TIMEOUT_S,
                )
                if adv.status_code == 200:
                    for doc in adv.json().get("response", {}).get("docs", []):
                        ident = doc.get("identifier")
                        if ident:
                            downloaded_info = _try_archive_identifier(ident, dest)
                            if downloaded_info:
                                break
            except (requests.RequestException, ValueError, KeyError, TypeError) as exc:
                logging.getLogger(__name__).warning("Archive search failed for %s: %s", slug, exc)

        if downloaded_info:
            records.append(
                {
                    **item,
                    "actual_filename": downloaded_info["filename"],
                    "source_url": downloaded_info["resolved_url"],
                    "sha256": downloaded_info["sha256"],
                    "bytes": downloaded_info["bytes"],
                    "status": "downloaded",
                }
            )
            print(f"[OK][Archive] {downloaded_info['filename']} ({downloaded_info['bytes'] // 1024} KB)")
        else:
            records.append({**item, "actual_filename": None, "status": "skipped"})
            print(f"[SKIP][Archive] {item['dest_filename']}")

    for slug, ws_spec in WIKISOURCE_SOURCES.items():
        item = entry_by_id[slug]
        dest = dest_dir / item["dest_filename"]
        existing = _existing_hs_book(dest)
        if existing is not None:
            records.append({**item, "actual_filename": existing.name, "status": "already_exists"})
            print(f"[EXISTS][Wikisource] {existing.name}")
            continue

        compiled_info = _compile_wikisource_epub(item, ws_spec, dest)
        if compiled_info:
            records.append(
                {
                    **item,
                    "actual_filename": compiled_info["filename"],
                    "source_url": compiled_info["resolved_url"],
                    "sha256": compiled_info["sha256"],
                    "bytes": compiled_info["bytes"],
                    "status": "downloaded",
                }
            )
            print(f"[OK][Wikisource->EPUB] {compiled_info['filename']} ({compiled_info['bytes'] // 1024} KB)")
        else:
            records.append({**item, "actual_filename": None, "status": "skipped"})
            print(f"[SKIP][Wikisource] {item['dest_filename']}")

    manifest_path = dest_dir / "DOWNLOADED_HISTORIC_SPEECHES.json"
    part = manifest_path.with_suffix(".json.part")
    part.write_text(json.dumps(records, indent=2, ensure_ascii=False) + "\n", encoding="utf-8")
    os.replace(part, manifest_path)
    print(f"\nHistoric speeches manifest written: {len(records)} records -> {manifest_path}")
    return manifest_path


if __name__ == "__main__":
    fetch_historic_speeches_canon()
