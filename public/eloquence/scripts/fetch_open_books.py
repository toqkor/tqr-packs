"""Discover, download, validate, and manifest open-access uk/en/ru communication books."""

from __future__ import annotations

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

# Grounding redirect URLs from search_web for Ukrainian .edu.ua & Open Textbook Library
SEARCH_REDIRECT_CANDIDATES: list[dict[str, Any]] = [
    {
        "id": "vntu_rytoryka_dilovoho_spilkuvannya_uk",
        "title": "Rytoryka dilovoho spilkuvannya (naukova pratsya VNTU)",
        "author": "Vinnytskyy natsionalnyy tekhnichnyy universytet",
        "lang": "uk",
        "hearts": 0,
        "category": "CAT-01",
        "targets": ["speech", "email"],
        "dest_filename": "VNTU_Rytoryka_dilovoho_spilkuvannya_uk.pdf",
        "url": "https://vertexaisearch.cloud.google.com/grounding-api-redirect/AUZIYQGkZykmrAYTTBUWyXn5sdIlVQtDGHKvGbT2ryJZhs6TN0QDmn-ljUmjGO90Wo5cgZaUriwByDsmy0QNF9kUWqstN5aJp8mu49X_ctYOrjcbjd-29NB5BWyOPm0_A3Vfxn8mtWlAubNBqtlVhhULjxRf2JZL6Qh2c3Sq6X4NAWgTaHj_nlrvW3Jf1PygMfF81u7w7C_x0nnpAg==",
        "notes": "Ukrayinske doslidzhennya rytoryky dilovoho spilkuvannya.",
    },
    {
        "id": "dduvs_rytoryka_posibnyk_uk",
        "title": "Rytoryka: navchalni materialy (DDUVS)",
        "author": "Dniprovskyy derzhavnyy universytet vnutrishnikh sprav",
        "lang": "uk",
        "hearts": 0,
        "category": "CAT-02",
        "targets": ["speech", "debate_qa"],
        "dest_filename": "DDUVS_Rytoryka_uk.pdf",
        "url": "https://vertexaisearch.cloud.google.com/grounding-api-redirect/AUZIYQHVEgffCwBU3aKfMpJXFRtdts9eMuo8oz6A34j4zQ6gttOtd2s-v6vfmTQPLgwsn7O8Yi9-ZyMMZcAz6r6GD8nWxBRjHQs9mo-ryxCMES37LIy8cZ5VdAlUyq6rUtUcs3We5la3I3BipagFCT2XpigzaX12qJDpAZWHwZaeiZECqjvtv-rkqj1-YBEqCnPa-P1gmlk8",
        "notes": "Zakony keruvannya myslennyevo-movlennyevoyu diyalnistyu ta perekonannya.",
    },
    {
        "id": "duikt_oratorske_mystetstvo_uk",
        "title": "Oratorske mystetstvo (DUIKT)",
        "author": "Derzhavnyy universytet informatsiyno-komunikatsiynykh tekhnolohiy",
        "lang": "uk",
        "hearts": 0,
        "category": "CAT-01",
        "targets": ["speech", "presentation"],
        "dest_filename": "DUIKT_Oratorske_mystetstvo_uk.pdf",
        "url": "https://vertexaisearch.cloud.google.com/grounding-api-redirect/AUZIYQFMnulD-zOZnPninJs7LF0q36wYx8YpJt60sbO_EEUoiGRXLs6iI0itl680jjFsO1YLL-epwQoI89YWiSPdd0czB4NMYS84wCddKdN2ILCXVqJMAifVZCh4oAKEc6JH7wydPv_7IjQ=",
        "notes": "Publichne movlennya, politychna, dilova ta sudova rytoryka.",
    },
    {
        "id": "lnu_osnovy_konfliktolohii_ta_perehovoriv_uk",
        "title": "Osnovy konfliktolohiyi ta teoriyi perehovoriv (LNU)",
        "author": "Lvivskyy natsionalnyy universytet imeni Ivana Franka",
        "lang": "uk",
        "hearts": 0,
        "category": "CAT-03",
        "targets": ["negotiation", "facilitation"],
        "dest_filename": "LNU_Osnovy_konfliktolohii_ta_teorii_perehovoriv_uk.pdf",
        "url": "https://vertexaisearch.cloud.google.com/grounding-api-redirect/AUZIYQFqzY1oC-RtRbixA4srw9n2ZtJfhc6tUBuMbInitMDJoX4NeMebGopTZdk3ZTxfXgUWUZUhSOZMPCead0HnEmiB1l8qDtB0nZpNfUw78qUqlAbNJqLIfxgCEcxMwolMRmmGLbqJlXYlpBYPbYItirvY50g8Tnrwu5V_03_S7H7iiA==",
        "notes": "Ukrayinskyy posibnyk iz konfliktolohiyi ta perehovornykh protsesiv.",
    },
    {
        "id": "nadpsu_kultura_naukovoho_movlennya_uk",
        "title": "Kultura naukovoho movlennya: navchalnyy posibnyk",
        "author": "NADPSU",
        "lang": "uk",
        "hearts": 0,
        "category": "CAT-08",
        "targets": ["research", "article", "book"],
        "dest_filename": "NADPSU_Kultura_naukovoho_movlennya_uk.pdf",
        "url": "https://vertexaisearch.cloud.google.com/grounding-api-redirect/AUZIYQHIW5xmKmwGOvTMY5BTXC2fff3P4XoNu9WGlOFehEwX8GKemchONv5RaLDU_mjRpCT54ZuTSkGCpESczclT0OJZzdlg8Scmud35OPI2jJ5gZ6yTqj-m1au05j615C8ZY__6N5IVFWXOsMXUlSF5BTUH1bvgm41bML8XFX1SOlRY2wwVQWcuni4uFB8N6WCqvR6dtCo5Jw==",
        "notes": "Kultura naukovoho stylyu, leksychni ta syntaksychni normy.",
    },
    {
        "id": "karazin_osnovy_kultury_movlennya_uk",
        "title": "Osnovy kultury movlennya (KhNU im. V.N. Karazina)",
        "author": "Kharkivskyy natsionalnyy universytet imeni V.N. Karazina",
        "lang": "uk",
        "hearts": 0,
        "category": "CAT-01",
        "targets": ["speech", "email"],
        "dest_filename": "Karazin_Osnovy_kultury_movlennya_uk.pdf",
        "url": "https://vertexaisearch.cloud.google.com/grounding-api-redirect/AUZIYQEVwmdkxJngFrq3lCibPjLn9_KeyTlFD229ju2VgC5biNLnMq4Qgx7a65kK3vobwb8M2s57hHv4Zg3--qEl5Jh_MDoHHKznn5WmZiKEpOOcmvJdMISu2Jd_aouikguwIlVHuQ9Z-xq0WVZXm3Eclv-BC0WpVVErXsZpqHJWmRc2qZfZuAcrglM_",
        "notes": "Tekhnika movlennya ta kultura dilovoho spilkuvannya.",
    },
    {
        "id": "uni_sport_konfliktolohiya_uk",
        "title": "Konfliktolohiya: navchalnyy posibnyk",
        "author": "T.V. Petrovska, O.M. Kurdybakha",
        "lang": "uk",
        "hearts": 0,
        "category": "CAT-03",
        "targets": ["negotiation", "facilitation"],
        "dest_filename": "Petrovska_Kurdybakha_Konfliktolohiya_uk.pdf",
        "url": "https://vertexaisearch.cloud.google.com/grounding-api-redirect/AUZIYQH4wVHZ3jlkAqwyhOElvje8VTww-t8qxWRM5Lu2f6-r2OdGiVPQkTf4dwkpcS6N95vtWH1reqpWBY8Y0Vrveb0q0AeSKAV0WbOuQzJQO6NdNpp59CuHoztelsqI0ZL7Uto6bK-WEPFUV70biUWpF8uyx1-W1e_rPYkZ_Jfb3oMyMoUqsl3jeTfyxthfyKNqTb4z8b2exZmfWw0OYH69GCP8ZX6YVBj6BraMtOKvqijS7nFo0KAY1F-_nn1g_kLrMo_fgp-A7gvQ4NJaEVWE2TmglEpRzvhA17Jm-HQjSnN25Ri3dcyXk243R00LWNU2poxCpm5W3eM4BN5vA3zB6FjQaM5Nk7y7yZUmsleLQNH6gDFdcFoog-41UplirDt5MC2ONEJZTxpdcJnWWd-jgwJ6tUp5jgR0nZ0K73wL6p2gt5zFFdXdUXlljwYYVg==",
        "notes": "Psykholohichni aspekty upravlinnya konfliktamy ta yikh vyrishennya.",
    },
    {
        "id": "toman_mystetstvo_hovoryty_uk",
        "title": "Mystetstvo hovoryty",
        "author": "Irzhi Toman",
        "lang": "uk",
        "hearts": 0,
        "category": "CAT-05",
        "targets": ["speech", "facilitation", "negotiation"],
        "dest_filename": "Toman_Jiri_Mystetstvo_hovoryty_uk.pdf",
        "url": "https://vertexaisearch.cloud.google.com/grounding-api-redirect/AUZIYQGCuEF0PbElYGD3ENPoLzRsGhH7gTdQcH8dIXqeBKe6qzb4e2etZSsZhv6B5Yun6lGXJDxIVXZkpaNiQH1Sv3mdyzvaVOT8rQwK3zENfoNKjy-XMhRq7OQTdfokBtQmwti3BOH5Ow==",
        "notes": "Praktychnyy posibnyk iz psykholohiyi spilkuvannya, vedennya dialohu ta podolannya bar'yeriv.",
    },
    {
        "id": "tokmakova_oratorske_mystetstvo_uk",
        "title": "Oratorske mystetstvo: pidruchnyk",
        "author": "V.M. Tokmakova",
        "lang": "uk",
        "hearts": 0,
        "category": "CAT-01",
        "targets": ["speech", "debate_qa"],
        "dest_filename": "Tokmakova_VM_Oratorske_mystetstvo_uk.pdf",
        "url": "https://vertexaisearch.cloud.google.com/grounding-api-redirect/AUZIYQHUWhAXJ_1HEO7Z2x55bdvnp71irrAdOiPZUkJkkwsGHWBROu3-ZZy43DDEY1bxGc26DowMUevLsPav1H4D0lXX-OdnjxgabBT7Wt3wglTo5x0YLmK4et7zW-uVaKxSL6Eqt0r4tOXRhX21khZauw==",
        "notes": "Pidruchnyk MON Ukrayiny z oratorskoyi maysternosti ta sudovoho krasnomovstva.",
    },
    {
        "id": "matsko_rytoryka_uk",
        "title": "Rytoryka: navchalnyy posibnyk",
        "author": "L.I. Matsko, O.M. Matsko",
        "lang": "uk",
        "hearts": 0,
        "category": "CAT-02",
        "targets": ["speech", "article", "book"],
        "dest_filename": "Matsko_LI_Rytoryka_uk.pdf",
        "url": "https://vertexaisearch.cloud.google.com/grounding-api-redirect/AUZIYQFkDVKvmjqm2GZDv96y09P8vcwbc1h_Vyfwo0boJROsNOkXcZKxC4CrQfXO0XJBddAvhPd75fCNsxzwGQbU88lcyB6OPNWdpBpRGsynVc7GavxojRSVNnR-GV1ipcOOY8zy4vrAS1XQjMsjo1Z-h_7D6bXvYpLvSbr0ybGNA64C2d5sVGyMA1UxEbi8a-j5vXybHGqD",
        "notes": "Klasychnyy ukrayinskyy universytetskyy pidruchnyk z rytoryky.",
    },
    {
        "id": "enterprise_ops_comm_for_success_en",
        "title": "enterprise Communication for Success",
        "author": "Scott McLean (University of Minnesota Libraries Publishing)",
        "lang": "en",
        "hearts": 0,
        "category": "CAT-05",
        "targets": ["email", "presentation", "speech", "slack_messengers"],
        "dest_filename": "McLean_Scott_enterprise_ops_Communication_for_Success_en.pdf",
        "url": "https://hdl.handle.net/11310/5037",
        "notes": "Povnyy vidkrytyy pidruchnyk iz dilovoho pysma, prezentatsiy ta mizhosobystisnoyi komunikatsiyi.",
    },
    {
        "id": "fedorov_slovar_mediagramotnosti_2010",
        "title": "Slovar termynov po medyaobrazovanyyu, medyapedahohyke, medyahramotnosty, medyakompetentnosty",
        "author": "A.V. Fedorov",
        "lang": "ru",
        "hearts": 0,
        "category": "CAT-09",
        "targets": ["research", "article"],
        "dest_filename": "Fedorov_AV_Slovar_terminov_po_mediaobrazovaniyu_2010_ru.pdf",
        "url": "https://www.ifap.ru/library/book482.pdf",
        "notes": "Terminolohichnyy slovnyk iz mediahramotnosti (zi spysku [Sotsialni komunikatsiyi]).",
    },
    {
        "id": "partyko_zahalne_redahuvannya_uk",
        "title": "Zahalne redahuvannya: normatyvni osnovy",
        "author": "Z.V. Partyko",
        "lang": "uk",
        "hearts": 0,
        "category": "CAT-08",
        "targets": ["article", "book"],
        "dest_filename": "Partyko_ZV_Zahalne_redahuvannya_2006_uk.pdf",
        "url": "https://vertexaisearch.cloud.google.com/grounding-api-redirect/AUZIYQGD1awocRieMLi62RArAWnIWukxzkO356TPhUzJBQ7i23sbOcQNp6CR0wUAss_g-srzLBMQZJAiAD8-gGqnJAtNK4cB36zL5FibyrwUWWmsOWg87BHEY6TNvMa6KJ-Shy-D5G_h2Ho=",
        "notes": "Navchalnyy posibnyk iz normatyvnykh osnov redahuvannya (Lviv: Afisha, 2006).",
    },
    {
        "id": "shvetsova_vodka_dokumentoznavstvo_uk",
        "title": "Dokumentoznavstvo: slovnyk-dovidnyk terminiv i ponyat",
        "author": "H.M. Shvetsova-Vodka",
        "lang": "uk",
        "hearts": 0,
        "category": "CAT-09",
        "targets": ["docs_runbook", "research"],
        "dest_filename": "Shvetsova_Vodka_HM_Dokumentoznavstvo_2012_uk.pdf",
        "url": "https://vertexaisearch.cloud.google.com/grounding-api-redirect/AUZIYQE0IsbWntJUEy-iYyyWjWQ-Qr69w1zS49pYFe_zKMYMkG7ZANojt-KX6vynKzWmS5apWc37r7uyFFNRsYmuk78zsewocnvi9_i3F8GUAWFDRvroGbxZtbXw819exI_RiS--Dh0orOM=",
        "notes": "Terminolohichnyy slovnyk iz dokumentoznavstva (K.: Znannya, 2012).",
    },
    # --- PRE-2022 DIALOGUE & CONVERSATION CANON (<= 2022) ---
    {
        "id": "grice_logic_and_conversation_1975_en",
        "title": "Logic and Conversation (Cooperative Principle & Maxims)",
        "author": "H. Paul Grice",
        "lang": "en",
        "hearts": 2,
        "category": "CAT-05",
        "targets": ["ai_chat_response", "email", "slack_messengers", "debate_qa"],
        "dest_filename": "Grice_HP_Logic_and_Conversation_1975_en.pdf",
        "urls": [
            "https://vertexaisearch.cloud.google.com/grounding-api-redirect/AUZIYQEqx-39_EOtEKYSaD4OUzDcgjLy8LSDeo3yuikrxhmjM0WWGdhPmIigf2z1OPtes9DhqFmeiZzXbvCu_GcW9K_ehVo28zOeuOYC0ty91vg9EW8ULngfvOOLifPDscivv4yvzrxFjvsFuOlSJg84qePUHKn7syIEJ71XOOysnZNX-V3hTAJQmELGXA==",
            "https://vertexaisearch.cloud.google.com/grounding-api-redirect/AUZIYQHk5cBzV-Du4hrgYo4FGZlQin9IKf9XkoojnFKIP-BTPjLla8IHlNabbSfXYH3jkdVKTnlh1qFXWfWJ17j-9I78XKhIiuXs2Oyb1voeUrPKW9RKdcz8cprefFhEHJi2y4DEhO-NdqT36Ns5Mzd4QdlZlSQ=",
            "https://vertexaisearch.cloud.google.com/grounding-api-redirect/AUZIYQEuSH8BkbPA5I-RRJiq2uWvn2aEi77H_nytIJwW3WK1F_bgJNzpROfRpFLtdo2aUjQL5PkR8pxcc0kEy0tGD9csNmcjjUDUVskoxk0j8EIHIw1NMiPNRTLe_5COdOOA-rk0IlcDdAPBbTbwkmsaJ9oenjvQj_L9VWMnh72fz7iz",
        ],
        "min_pages": 2,
        "notes": "Pryntsyp kooperatsiyi ta 4 maksymy Hraysa (1975).",
    },
    {
        "id": "bohm_on_dialogue_proposal_en",
        "title": "Dialogue -- A Proposal / On Dialogue",
        "author": "David Bohm, Donald Factor, Peter Garrett",
        "lang": "en",
        "hearts": 2,
        "category": "CAT-05",
        "targets": ["facilitation", "negotiation", "debate_qa"],
        "dest_filename": "Bohm_David_On_Dialogue_Proposal_1991_en.pdf",
        "urls": [
            "https://vertexaisearch.cloud.google.com/grounding-api-redirect/AUZIYQFlqMrLY3FnqdqAilgp2acn3sBVHfu5Rw4489oCudMKmCfihVenqgLNjN7ulgovH5_K69xLhXYWZETqTxFy0oYKijXv-QIm94lrQN-SCWz9Alp3FZHV9CRjGHSvze4syap274FuEvI-R-583T8qq6OP2tK2M8ODTBYBKMppo7h0kKt-WX4U90ObsvoH9ordkKkwTgnjTGHvURtl0HcMp_tJ--wO-vz6UAiT4nKmbEotTPGTo5o3_aS61uCfqlMpdWeVWLYGP_x9A7g_ukh3zM550fatXx_CSNr9VWUZiKnliSmMTt0=",
            "https://vertexaisearch.cloud.google.com/grounding-api-redirect/AUZIYQFHYKnBOUJmx1j-LNbose4I3j5hT2EbnvJ0qD0XHtXcKRWF48wX8ZxIbJfIdl00MW5NZu5V0x-fU-gXerS5vIizAk6atvCjw5mgEcI5h2Tuxx7_rayGlL3Nni9U1m1FoZ_li7KTei2bUc0KOfLtK8izdUdyFwzrtkhFXku6-r8=",
            "https://vertexaisearch.cloud.google.com/grounding-api-redirect/AUZIYQFUBQfcTWS3tYzdmoUnJk_TMgWezbGK1Laka4gFiZS6JtrXtEDUBE6fXzVmQpE2_WeApPvb9MZ0zWFBE09YUbDNE_7RMWJSQLdTQByb0ldt5sLEHmgzG6FFMyopZgP1d6yi7aHOEfaNoyT14t85JGm8YJo=",
        ],
        "min_pages": 2,
        "notes": "Teoriya kolektyvnoho myslennya Devida Boma (1991/1996).",
    },
    {
        "id": "rogers_farson_active_listening_1957_en",
        "title": "Active Listening",
        "author": "Carl R. Rogers, Richard E. Farson",
        "lang": "en",
        "hearts": 2,
        "category": "CAT-05",
        "targets": ["facilitation", "negotiation", "slack_messengers"],
        "dest_filename": "Rogers_Carl_Farson_Richard_Active_Listening_1957_en.pdf",
        "urls": [
            "https://vertexaisearch.cloud.google.com/grounding-api-redirect/AUZIYQEF1qOSFgDoi8MY1XT5DWQEGs_lLp04BqbUBwO8-i8iGBwdpZCFsCgiMWEMBG_pZj0S9Dt3jJgKscxokt-zRUSZxkqr0nRWInqhI7ANndIB3IEsTazF33X8zLaH0gxNOJqqH7IDJLtKlQutP0tzTrpb7AP6ni-kxEqBgx8lABLIrPvqhWGbNeHyIS-faRR9xsEchmVDFPp835k4PTwZJgCMJPAIEJh0X2lpOGOFvM8=",
            "https://vertexaisearch.cloud.google.com/grounding-api-redirect/AUZIYQHlIY84VUDDwf0vfS9Mo4tY7ULffFQ8RTJzt4YV4nv7N7F7lCalcg9ojndgVQwRWAayhWWyAz8DOryXFN4Bg8rU1P6PMCeu3WOOJ0wHTjbQovKKHuXJ4VyipXJ7gZvJU1Y5i7XxSlhhO4As8rggF6zX6S3GfIsw5NbVCEtwHQZXjH7YbOOmTAePIWQ=",
            "https://vertexaisearch.cloud.google.com/grounding-api-redirect/AUZIYQEPTLP-hmW_Be2INqGSneMwWCz5qS5F5vgbUSAixQ36bX9AffYwrH2OZLdOt3EFXlTQcaPkvB9kAvm6doM8RjZQDtZNvWWUv2u2rOkytjJj0oFHBY-4Z3Bd0i8pnG6cl_fI3ZWpLKeCtulvdpMsnyT7IUI=",
        ],
        "min_pages": 2,
        "notes": "Pershodzherelo metodu aktyvnoho slukhannya (1957).",
    },
    {
        "id": "goffman_presentation_of_self_1956_en",
        "title": "The Presentation of Self in Everyday Life",
        "author": "Erving Goffman",
        "lang": "en",
        "hearts": 1,
        "category": "CAT-05",
        "targets": ["facilitation", "speech", "negotiation"],
        "dest_filename": "Goffman_Erving_Presentation_of_Self_in_Everyday_Life_1956_en.pdf",
        "urls": [
            "https://vertexaisearch.cloud.google.com/grounding-api-redirect/AUZIYQHs9cc2jbgRpK7k3kWH3d8EuJgJGRUwUCV4copFUcAJazmNri6582zeSx51kf9VY14tlJipoH35O0ZqBZjyFr6fj1Y-CY0vWafe7YbqNziWeCSuj1Dy6W0PrKyCwp9CMSVlV91feSgH0Hmvf3OFGb9LqamZNvOHNHKwdawL86sjvaA-TZB5ThPWoDefZchAjcl8D7T2n8kuPx2Tyq7eyXLoL5dO_uFHyAkBNZmx24SsD0JaqRs0U-JtuwDQGfZFRR1qKcCveyhYJGQm0JcNEVvu_bsse2rDMA-84jgJkMP9y4sVY9duHwsiU6zPdLsfGD9NAFvCsywPujdR6NAgy1weE7KSE1SEj_wDs6-VDD_wB8fX47WPetWhIp_Spz5QYt5yJEi5mPkD-FZvSjEZzzvvdGm6bxiMrzVJ4nxaX0fWf1bQCNcsxGQyDR_gZ7zRhAx9QdsM-tTwK4nvwQ==",
        ],
        "min_pages": 5,
        "notes": "Dramaturhiyna sotsiolohiya spilkuvannya Ervinha Hofmana (1956).",
    },
    {
        "id": "goffman_interaction_ritual_1967_en",
        "title": "Interaction Ritual: Essays on Face-to-Face Behavior (On Face-Work)",
        "author": "Erving Goffman",
        "lang": "en",
        "hearts": 1,
        "category": "CAT-05",
        "targets": ["negotiation", "facilitation", "slack_messengers"],
        "dest_filename": "Goffman_Erving_Interaction_Ritual_Face_Work_1967_en.pdf",
        "urls": [
            "https://vertexaisearch.cloud.google.com/grounding-api-redirect/AUZIYQFwYEld6YMKVRXVpsYe3sz9gnyPeWWRO9jU7_RyH42OWnIvR1ZoyhQwXuXytwUEaN2DJi-rRALezLOaP3nBm6AIkuUBg8tkptfAzKB6LSa7igoKW4OGNUc0Q4LuifvyLAteBG76d3eC5bHfBNJtlZnGC5frU2VIUvzyfovpDlCBueofs0ASx2JdfgH1R73JyKsJsspXypcLBLbwpiZSAH6jWLdgK9ac70D9Ycpr99iRGUd1H66ljbvpMg81mmUN2eVK7Qo9KMFQFZg6q02vw4LO_qjmOnFX1YM7zGArcCs9",
        ],
        "min_pages": 5,
        "notes": "Kontseptsiya zberezhennya oblychchya (face-work) u dialozi (1967).",
    },
    {
        "id": "sacks_schegloff_jefferson_turn_taking_1974_en",
        "title": "A Simplest Systematics for the Organization of Turn-Taking for Conversation",
        "author": "Harvey Sacks, Emanuel A. Schegloff, Gail Jefferson",
        "lang": "en",
        "hearts": 1,
        "category": "CAT-05",
        "targets": ["facilitation", "research", "debate_qa"],
        "dest_filename": "Sacks_Schegloff_Jefferson_Turn_Taking_in_Conversation_1974_en.pdf",
        "urls": [
            "https://vertexaisearch.cloud.google.com/grounding-api-redirect/AUZIYQG8qemecCb3KI4Xew_AdjA3El6nzb-pXKtlQnS6IgGmf5vqqXk0mIEB-7EMJ9bZUWsump9hKCVvOhpRCJiKs155gJ4PBk1IjolkH_exIu6R0Nx9X0kHiLe0anUSVqtm82f5r2CWWwwjyuTGNYp9ThOjiJYycdleifC8oPJgKPigKSfJanW4os-C_nHjHoDXtTi8Thpx3dSNf7EzlBo=",
        ],
        "min_pages": 5,
        "notes": "Konversatsiynyy analiz cherhovosti replik u rozmovi (1974).",
    },
    {
        "id": "bakhtin_estetika_slovesnogo_tvorchestva_ru",
        "title": "Estetyka slovesnoho tvorchestva (Problema rechevykh zhanrov)",
        "author": "M.M. Bakhtyn",
        "lang": "ru",
        "hearts": 2,
        "category": "CAT-05",
        "targets": ["article", "book", "facilitation"],
        "dest_filename": "Bakhtin_MM_Estetika_slovesnogo_tvorchestva_1979_ru.pdf",
        "urls": [
            "https://vertexaisearch.cloud.google.com/grounding-api-redirect/AUZIYQHUtqBhc5TLZB9eMdlu_00ot5Ak5lDSjSUkdoojPlhTnRA9wMP40IQ7cXUJm1KXs5DNfdNhbSz5SlsVI71viRnmdDyMN6LPIOQXZDgX2x4TRbxiMR6Un_fxVg==",
            "https://vertexaisearch.cloud.google.com/grounding-api-redirect/AUZIYQE_6IsIBjP-mExa1WpqmrE647CmMT6P_Yd6Xu5YXEsmmJ-87b_7KRlw4beNEJTfyuY2PqgESG3EutvJ8eyJne1E6xv4yc8hZfbR6xtX2xoKrnawW4qkvA6_40FznnZ8V3aMOLCfKumUrcwYocdXky3yXg==",
        ],
        "min_pages": 5,
        "notes": "Teoriya dialohizmu y movlennyevykh zhanriv M.M. Bakhtina (1979).",
    },
    {
        "id": "batsevych_osnovy_komunikatyvnoi_linhvistyky_2004_uk",
        "title": "Osnovy komunikatyvnoyi linhvistyky: pidruchnyk",
        "author": "F.S. Batsevych",
        "lang": "uk",
        "hearts": 2,
        "category": "CAT-05",
        "targets": ["research", "article", "facilitation"],
        "dest_filename": "Batsevych_FS_Osnovy_komunikatyvnoi_linhvistyky_2004_uk.pdf",
        "urls": [
            "https://vertexaisearch.cloud.google.com/grounding-api-redirect/AUZIYQFSqC6Lqr_3Cr0pFrnB66Icis4RrZIgmhcj9qXFjcpCE394C05zcUT41CIfOOqfyNsGCWTWJIa0-ymZ1IX0qEz7-UKip6IfWSn5-sMuJiI5_C2TBXSjecxKj8PXT4m_pdiSc9Z9RWf-N3AM3KpsuUhNYqOPeA==",
            "https://vertexaisearch.cloud.google.com/grounding-api-redirect/AUZIYQGO2RnDhT5oDQO18JNfadIIZIHY27yXeuYK7zvuKmuIwPt9rIle6Rp3Sjxou_G41pfaKKKnXuVdsnAaFjm8DuIdHsKCQYC5O-vjmrvCyT-mCthPBMe_kqJTKR6kwAnk4lrxM8Vba8rKAEvbuiDv0Q==",
        ],
        "min_pages": 5,
        "notes": "Fundamentalnyy ukrayinskyy kurs iz teoriyi dialohu ta komunikatyvnoyi linhvistyky (2004).",
    },
    {
        "id": "kaydalova_psykholohiya_spilkuvannya_2018_uk",
        "title": "Psykholohiya spilkuvannya: navchalnyy posibnyk",
        "author": "L.H. Kaydalova, L.V. Plyaka, N.V. Alokhina, V.S. Shapovalova",
        "lang": "uk",
        "hearts": 0,
        "category": "CAT-05",
        "targets": ["facilitation", "negotiation"],
        "dest_filename": "Kaydalova_LH_Psykholohiya_spilkuvannya_2018_uk.pdf",
        "urls": [
            "https://vertexaisearch.cloud.google.com/grounding-api-redirect/AUZIYQFk2Ie-d-cwhWR6cOUrmCOXHFtJQB0RY6GlqMX2X8vbJNa9Ye-tlc2VhI_eTpHe70ZTls6FQho9wT2saGuf1hXn0Ua1vOUWz3PtCnYnUAZ2PhqT2R7T3oRWBAUrbjCmF8TuSX9MJDgr7xC0kvWo5r5A6r1PH0rJbMGq4Qkun1HjohPWqUTro8gSLeYYJEHAXEPVIUTJM_ujxRI0L8Sx06WCBa_OV_L0rgV01BgK9yFl9MZuTFbCCxmjYTha2MG3ynximEdrP9qIIRphmeC8PIDs1YMCthCGCm_pIyz6JFvNCzkl_KaGVVuSfNI9BrB4GAZ3H1PE_G8qrGd4eY5xi0VI6PgLiCCkJioHE3j4BdCsi3xcOh6I-43pENZosFRB0JChFFpQ91k79LUmqHyHi1MU-0JtFiGceBUGHjqOHwrJ6eDPw4KHEyEigBdFDS8tEbIlqSak4NSeDA==",
        ],
        "min_pages": 5,
        "notes": "Ukrayinskyy posibnyk iz psykholohiyi spilkuvannya (NFaU, 2018).",
    },
    {
        "id": "avramenko_dilove_spilkuvannya_2015_uk",
        "title": "Dilove spilkuvannya: navchalnyy posibnyk",
        "author": "O.O. Avramenko, L.V. Yakovenko, V.Ya. Shyyka",
        "lang": "uk",
        "hearts": 0,
        "category": "CAT-05",
        "targets": ["email", "negotiation", "facilitation"],
        "dest_filename": "Avramenko_OO_Dilove_spilkuvannya_2015_uk.pdf",
        "urls": [
            "https://vertexaisearch.cloud.google.com/grounding-api-redirect/AUZIYQEy2J6etNWjibD75FeOhjH5ONAM5hI6Oin9gpswzFf759ob-N3OXspUODcJxPYYV1bRFCqL9Fyba3bqgZUY_oMU6hMdBVmptW8Y3Dv2OzTig1mdo-5Z5sMzFyZTLPBZI3L0KmnsTQtNONKEa50p_e1df6Vy9gdwRlyPsgsY_S-IgridNQPNT0dYsQ==",
            "https://vertexaisearch.cloud.google.com/grounding-api-redirect/AUZIYQHa-ExhZol7V6TRU3BkdSmBjSyoMDs42K_QzgdNMvo6EUhJGioUYd5MXdPV5lu6aT_3rOeB90BFxoByBwbVTiaOUw8z0u2YZv0mMwmYWNf6_m5c_E95MkwRAAVcd0t1ix6eYu2tGShrk1pLRcmi0Y8frlYA4RC9KO6yhCCmO4mp4IzlVcwRaQ==",
        ],
        "min_pages": 5,
        "notes": "Stratehiyi dilovoyi besidy ta komunikatyvnykh rishen (2015).",
    },
    {
        "id": "lesko_etyka_dilovykh_vidnosyn_2011_uk",
        "title": "Etyka dilovykh vidnosyn: navchalnyy posibnyk",
        "author": "O.Y. Lesko, M.D. Pryshchak, O.B. Zalyubivska, H.H. Ruzakova",
        "lang": "uk",
        "hearts": 0,
        "category": "CAT-05",
        "targets": ["negotiation", "facilitation", "email"],
        "dest_filename": "Lesko_OY_Etyka_dilovykh_vidnosyn_2011_uk.pdf",
        "urls": [
            "https://vertexaisearch.cloud.google.com/grounding-api-redirect/AUZIYQGG_-jEvtKJfk6nb8ZCQI3hR86EKpfzA4DBhdt-puFKpufosmFsMS39cIDjRoz0-E2M3F5f39mCnsLKBDQiUTKnRwyab4RpCydjY5VFH4K1B9oA1axFglJoaM7tnwCCUIpqI_KETMBdFPJrX76ybf64Gf2H4x0fjZcD_a2W98RHPweXeULC",
        ],
        "min_pages": 5,
        "notes": "Pravyla dilovoyi besidy ta profesiynoyi vzayemodiyi (VNTU, 2011).",
    },
    {
        "id": "hrytsenko_etyka_dilovoho_spilkuvannya_2007_uk",
        "title": "Etyka dilovoho spilkuvannya: navchalnyy posibnyk",
        "author": "T.B. Hrytsenko, T.D. Ishchenko, T.F. Melnychuk",
        "lang": "uk",
        "hearts": 0,
        "category": "CAT-05",
        "targets": ["facilitation", "negotiation"],
        "dest_filename": "Hrytsenko_TB_Etyka_dilovoho_spilkuvannya_2007_uk.pdf",
        "urls": [
            "https://vertexaisearch.cloud.google.com/grounding-api-redirect/AUZIYQEQiijvKctH98nLybE2DDH9K_EQO0YLqAuASJcixofHrV9rGUGcviZ5D9KqVsKdqZsd2D_5Wz7mAK8Gsy75I2MCH2kB2CJIJQeH9tTjpQH8xwBfqpRC8WmdUTMCMZkhRliVvVKIx61ppPEZlyPE_018DHJ4G4flOavNQBViqcgCJEg9CwMtw-2G9RAN36WBhjGSLk-B2-pcToZUxmIThQxtdU1hVWQFIRr8jbpD6Fz9fkmJg72SE4NS4mwbuuK2hdbYNcNBqryqvIyaTWkolIwCDdjE-4dQ-s4gyZ6jEZWuWGdUoR65Og9DE2JoeeAOAWMz3A8AkBoG3RvKkUVUMzGR6XRL97JDg-wPncvgVMsQ4-4dbts7xmN4QiZyMdEW64LBKvOCFGdSSQ8YUy8zr4ixuttg2yIwmvdUlZyosrlzmILzlo5XdLzvRmd3KcZ089MoNhVeRag-ApUZsYOLa3gM9TmGDDYW827cT9uLPO8PQVqLmWx8AVUBfcycf9WMhlFc-_wNmMDZQ5XyATBYvPrUb8Lzj_iEPouQwHmOJG4vBj57RVNeGduRWUsGNLLaJajZA0nLspRad19jaIchTalakkAAqsD--btnVGBuxdoVjgst6vlss0an6udxynY=",
            "https://vertexaisearch.cloud.google.com/grounding-api-redirect/AUZIYQGqRGjMnWJPuvboOqrcOY0XS8XGUxhtp8v9lplGph0GYkOAxEPzq6GxzJq-ib1kCHZcEQ3VCCeXkBpTKIfuJ-agxPgmh8I4TvyyTZw9tRQSTN9oekPUApUbssBX5inIGi5amHZkxrDm-ise9S0brihgIBGhYgsJB4xjybL-cTHWLd1aBdg6XacrQGt4r92vYIV2QJYZeVdPFPAIqMFW3hdo7VzbYB-DesAilDJ4lrJVMXsdY5AMmJ3TvvY0M8ftBa6tkhpEh3M1yLO8x1aL_Dp9CNSceHSAKDUrinTXSSIkI-JSz6Ga5_FXU2LYBvjZ7dEj-CDifCGT3z4ndosDvJ5UDA_xj_GP4-UDks-mxiRlsRqnbXlXylwF6WJDnYBBMb4qr6W2afaRVSXTLN1OmTsqdV2zUl9-AzQ11Bu1BWJYWbi7CF_IrBXgTMVGrzljM0IdYmM=",
            "https://vertexaisearch.cloud.google.com/grounding-api-redirect/AUZIYQHyvCgPl4Oa6_Udy1HKWxTeCy-R_Qt_eXCZzT86YxCxR43S6k-bf3tl5UfqL89sogvVGYSH5K6sgT6oc_wrkKhla9TmfbKpLNYjySJdJ_fAjFWITpVKmtDEqg9YkqJd-yXJHJl4s9mIOWbzFrBZXaA6dw==",
        ],
        "min_pages": 5,
        "notes": "Kultura dilovoho spilkuvannya y dialohu (2007).",
    },
]

# Archive.org open-access queries (non-borrow, direct PDF/EPUB)
ARCHIVE_QUERIES: list[dict[str, Any]] = [
    {
        "query": 'title:("Institutes of Oratory") AND creator:(Quintilian) AND mediatype:texts',
        "id": "quintilian_institutes_of_oratory_en",
        "title": "Institutes of Oratory (Institutio Oratoria)",
        "author": "Quintilian",
        "lang": "en",
        "hearts": 0,
        "category": "CAT-02",
        "targets": ["speech", "article", "book"],
        "dest_filename": "Quintilian_Institutes_of_Oratory_en.pdf",
        "notes": "Povnyy rymskyy kurs vykhovannya oratora ta rytorychnykh fihur.",
    },
    {
        "query": 'title:("De Oratore" OR "On Oratory and Orators") AND creator:(Cicero) AND mediatype:texts',
        "id": "cicero_on_oratory_en",
        "title": "On Oratory and Orators (De Oratore)",
        "author": "Marcus Tullius Cicero",
        "lang": "en",
        "hearts": 0,
        "category": "CAT-02",
        "targets": ["speech", "article"],
        "dest_filename": "Cicero_On_Oratory_and_Orators_en.pdf",
        "notes": "Anhlomovne vydannya dialohiv Tsytserona pro oratorsku maysternist.",
    },
    {
        "query": 'title:("The Art of Public Speaking") AND creator:(Carnegie) AND mediatype:texts',
        "id": "carnegie_art_of_public_speaking_en",
        "title": "The Art of Public Speaking",
        "author": "Dale Carnegie, J. Berg Esenwein",
        "lang": "en",
        "hearts": 0,
        "category": "CAT-01",
        "targets": ["speech", "presentation"],
        "dest_filename": "Carnegie_Esenwein_Art_of_Public_Speaking_1915_en.epub",
        "notes": "Klasychnyy anhlomovnyy posibnyk (1915) z intonatsiyi, pauz i vpevnenosti na stseni.",
    },
    {
        "query": 'title:("The Rhetoric of Aristotle" OR "Rhetoric") AND creator:(Aristotle) AND mediatype:texts',
        "id": "aristotle_rhetoric_en",
        "title": "The Rhetoric of Aristotle",
        "author": "Aristotle",
        "lang": "en",
        "hearts": 1,
        "category": "CAT-02",
        "targets": ["speech", "article", "rfc_adr_memo"],
        "dest_filename": "Aristotle_Rhetoric_en.epub",
        "notes": "Anhliyskyy pereklad [Rytoryky] Aristotelya.",
    },
    {
        "query": 'title:("The Art of Controversy") AND creator:(Schopenhauer) AND mediatype:texts',
        "id": "schopenhauer_art_of_controversy_en",
        "title": "The Art of Controversy (Eristic Dialectic)",
        "author": "Arthur Schopenhauer",
        "lang": "en",
        "hearts": 0,
        "category": "CAT-06",
        "targets": ["debate_qa"],
        "dest_filename": "Schopenhauer_Arthur_Art_of_Controversy_en.epub",
        "notes": "38 stratahem sporu anhliyskoyu movoyu.",
    },
    {
        "query": 'title:("Areopagitica") AND creator:(Milton) AND mediatype:texts AND year:[1600 TO 2022]',
        "id": "milton_areopagitica_en",
        "title": "Areopagitica",
        "author": "John Milton",
        "lang": "en",
        "hearts": 0,
        "category": "CAT-02",
        "targets": ["speech", "article"],
        "dest_filename": "Milton_John_Areopagitica_en.epub",
        "notes": "Klasychna promova-pamflet na zakhyst svobody slova (1644).",
    },
    # --- PRE-2022 DIALOGUE & CONVERSATION CANON (ARCHIVE.ORG <= 2022) ---
    {
        "archive_ids": ["IAndThou"],
        "query": 'title:("I and Thou") AND creator:(Buber) AND mediatype:texts AND year:[1923 TO 2022]',
        "id": "buber_i_and_thou_en",
        "title": "I and Thou (Ich und Du, tr. Ronald Gregor Smith)",
        "author": "Martin Buber",
        "lang": "en",
        "hearts": 2,
        "category": "CAT-05",
        "targets": ["facilitation", "negotiation", "speech"],
        "dest_filename": "Buber_Martin_I_and_Thou_1937_en.pdf",
        "notes": "Fundamentalna filosofiya dialohu XX st. [Ya-Ty] (1923/1937).",
    },
    {
        "archive_ids": ["Yaity"],
        "query": 'title:("Ya y Ty") AND creator:(Buber) AND mediatype:texts AND year:[1923 TO 2022]',
        "id": "buber_ya_i_ty_ru",
        "title": "Ya y Ty",
        "author": "Martyn Buber",
        "lang": "ru",
        "hearts": 2,
        "category": "CAT-05",
        "targets": ["facilitation", "negotiation", "speech"],
        "dest_filename": "Buber_Martin_Ya_i_Ty_ru.pdf",
        "notes": "Rosiyskyy pereklad klasychnoho traktatu Martina Bubera (1923).",
    },
    {
        "archive_ids": ["dli.ministry.10198"],
        "query": 'title:("Between Man and Man") AND creator:(Buber) AND mediatype:texts AND year:[1947 TO 2022]',
        "id": "buber_between_man_and_man_en",
        "title": "Between Man and Man (Dialogue)",
        "author": "Martin Buber",
        "lang": "en",
        "hearts": 1,
        "category": "CAT-05",
        "targets": ["facilitation", "article", "speech"],
        "dest_filename": "Buber_Martin_Between_Man_and_Man_1947_en.pdf",
        "notes": "Typolohiya dialohu za Martinom Buberom (1947).",
    },
    {
        "archive_ids": ["principlesofarto00maharich"],
        "query": 'title:("Principles of the Art of Conversation") AND creator:(Mahaffy) AND mediatype:texts AND year:[1880 TO 2022]',
        "id": "mahaffy_principles_of_art_of_conversation_1887_en",
        "title": "The Principles of the Art of Conversation",
        "author": "J. P. Mahaffy",
        "lang": "en",
        "hearts": 1,
        "category": "CAT-05",
        "targets": ["facilitation", "speech", "negotiation"],
        "dest_filename": "Mahaffy_JP_Principles_of_the_Art_of_Conversation_1887_en.pdf",
        "notes": "Klasychnyy systemnyy traktat pro mystetstvo zhyvoyi besidy (1887).",
    },
    {
        "archive_ids": ["conversationwhat00conkrich"],
        "query": 'title:("Conversation: What to Say and How to Say It") AND creator:(Conklin) AND mediatype:texts AND year:[1910 TO 2022]',
        "id": "conklin_conversation_what_to_say_1912_en",
        "title": "Conversation: What to Say and How to Say It",
        "author": "Mary Greer Conklin",
        "lang": "en",
        "hearts": 0,
        "category": "CAT-05",
        "targets": ["facilitation", "speech"],
        "dest_filename": "Conklin_Mary_Conversation_What_to_Say_and_How_to_Say_It_1912_en.pdf",
        "notes": "Praktychnyy posibnyk iz pobudovy besidy (1912).",
    },
    {
        "query": 'title:("Letters to His Son") AND creator:(Chesterfield) AND mediatype:texts AND year:[1750 TO 2022]',
        "id": "chesterfield_letters_to_his_son_1774_en",
        "title": "Letters to His Son on the Art of Becoming a Man of the World",
        "author": "Lord Chesterfield (Philip Dormer Stanhope)",
        "lang": "en",
        "hearts": 1,
        "category": "CAT-05",
        "targets": ["negotiation", "facilitation", "email"],
        "dest_filename": "Chesterfield_Letters_to_His_Son_Art_of_Conversation_en.epub",
        "notes": "Arystokratychna shkola dyplomatychnoyi besidy y tonu (1774).",
    },
    {
        "query": 'title:("Essays of Montaigne" OR "Essays") AND creator:(Montaigne) AND mediatype:texts AND year:[1800 TO 2022]',
        "id": "montaigne_art_of_discussion_1588_en",
        "title": "Essays (incl. Of the Art of Discussion / Conferring, III.8)",
        "author": "Michel de Montaigne",
        "lang": "en",
        "hearts": 1,
        "category": "CAT-05",
        "targets": ["debate_qa", "facilitation", "article"],
        "dest_filename": "Montaigne_Essays_Art_of_Discussion_en.epub",
        "notes": "Ese Montenya [Pro mystetstvo besidy] (1588).",
    },
    {
        "query": 'title:("Book of the Courtier") AND creator:(Castiglione) AND mediatype:texts AND year:[1800 TO 2022]',
        "id": "castiglione_book_of_the_courtier_1528_en",
        "title": "The Book of the Courtier (Il Cortegiano)",
        "author": "Baldassare Castiglione",
        "lang": "en",
        "hearts": 0,
        "category": "CAT-05",
        "targets": ["speech", "facilitation"],
        "dest_filename": "Castiglione_Book_of_the_Courtier_en.pdf",
        "notes": "Renesansnyy dialoh pro sprezzatura ta kulturu rozmovy (1528).",
    },
    {
        "query": 'title:("Phaedrus") AND creator:(Plato) AND mediatype:texts AND year:[1800 TO 2022]',
        "id": "plato_phaedrus_en",
        "title": "Phaedrus",
        "author": "Plato",
        "lang": "en",
        "hearts": 1,
        "category": "CAT-02",
        "targets": ["speech", "article", "facilitation"],
        "dest_filename": "Plato_Phaedrus_en.epub",
        "notes": "Sokratychnyy dialoh Platona pro pryrodu perekonlyvoho slova.",
    },
    {
        "query": 'title:("Gorgias") AND creator:(Plato) AND mediatype:texts AND year:[1800 TO 2022]',
        "id": "plato_gorgias_phaedrus_en",
        "title": "Gorgias",
        "author": "Plato",
        "lang": "en",
        "hearts": 0,
        "category": "CAT-02",
        "targets": ["speech", "debate_qa"],
        "dest_filename": "Plato_Gorgias_en.epub",
        "notes": "Filosofska krytyka manipulyatyvnoyi rytoryky vs poshuk istyny.",
    },
    {
        "query": 'title:("Public Orations" OR "Orations of Demosthenes") AND creator:(Demosthenes) AND mediatype:texts AND year:[1800 TO 2022]',
        "id": "demosthenes_orations_en",
        "title": "The Public Orations of Demosthenes",
        "author": "Demosthenes",
        "lang": "en",
        "hearts": 1,
        "category": "CAT-02",
        "targets": ["speech", "debate_qa"],
        "dest_filename": "Demosthenes_Orations_en.epub",
        "notes": "Anhliyskyy pereklad promov Demosfena.",
    },
    {
        "query": 'title:("Speeches and Letters of Abraham Lincoln") AND creator:(Lincoln) AND mediatype:texts AND year:[1860 TO 2022]',
        "id": "lincoln_speeches_letters_en",
        "title": "Speeches and Letters of Abraham Lincoln (1832-1865)",
        "author": "Abraham Lincoln",
        "lang": "en",
        "hearts": 1,
        "category": "CAT-01",
        "targets": ["speech", "email"],
        "dest_filename": "Lincoln_Abraham_Speeches_and_Letters_en.epub",
        "notes": "Hettisberzka promova ta zrazky lakonichnoho politychnoho krasnomovstva.",
    },
    {
        "query": 'title:("The Art of Conversation") AND creator:(Milton Wright) AND mediatype:texts AND year:[1930 TO 2022]',
        "id": "wright_milton_art_of_conversation_1936_en",
        "title": "The Art of Conversation and How to Apply Its Technique",
        "author": "Milton Wright",
        "lang": "en",
        "hearts": 0,
        "category": "CAT-05",
        "targets": ["facilitation", "negotiation"],
        "dest_filename": "Wright_Milton_Art_of_Conversation_1936_en.pdf",
        "notes": "Prykladna tekhnika zatsikavlennya spivrozmovnyka ta zhyvoho dialohu (1936).",
    },
]


def _existing_book(dest: Path) -> Path | None:
    for cand in (dest, dest.with_suffix(".pdf"), dest.with_suffix(".epub"), dest.with_suffix(".djvu")):
        if cand.is_file():
            return cand
    return None


def _fetch_search_redirects(dest_dir: Path) -> list[dict[str, Any]]:
    results: list[dict[str, Any]] = []
    for item in SEARCH_REDIRECT_CANDIDATES:
        dest = dest_dir / item["dest_filename"]
        existing = _existing_book(dest)
        if existing is not None:
            results.append({**item, "actual_filename": existing.name, "status": "already_exists"})
            continue
        urls = list(item.get("urls") or ([item["url"]] if item.get("url") else []))
        min_pages = int(item.get("min_pages", 5))
        info: dict[str, Any] | None = None
        for url in urls:
            info = download_verified_book(
                url,
                dest,
                Path(item["dest_filename"]).suffix,
                headers=HEADERS,
                validator=validate_book_bytes,
                timeout=REQUEST_TIMEOUT_S,
                min_bytes=MIN_BOOK_BYTES,
                max_bytes=MAX_BOOK_BYTES,
                min_pages=min_pages,
            )
            if info:
                break
        if info:
            results.append({**item, "actual_filename": info["filename"], "source_url": info["resolved_url"], "status": "downloaded"})
            print(f"[OK][Web] {info['filename']} ({info['bytes']//1024} KB, pages={info.get('pages', '-')})")
        else:
            print(f"[SKIP][Web] {item['dest_filename']}")
    return results


def _try_archive_identifier(ident: str, dest: Path, min_pages: int = 2) -> dict[str, Any] | None:
    meta_resp = requests.get(f"https://archive.org/metadata/{ident}", headers=HEADERS, timeout=REQUEST_TIMEOUT_S)
    if meta_resp.status_code != 200:
        return None
    files = meta_resp.json().get("files", [])
    # Prefer EPUB first, then PDF, then DjVu
    sorted_files = sorted(
        (
            f
            for f in files
            if f.get("name", "").lower().endswith((".epub", ".pdf", ".djvu")) and not f.get("private")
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


def _fetch_archive_org(dest_dir: Path) -> list[dict[str, Any]]:
    results: list[dict[str, Any]] = []
    for item in ARCHIVE_QUERIES:
        dest = dest_dir / item["dest_filename"]
        existing = _existing_book(dest)
        if existing is not None:
            results.append({**item, "actual_filename": existing.name, "status": "already_exists"})
            continue
        try:
            downloaded_info: dict[str, Any] | None = None
            for ident in item.get("archive_ids", []):
                downloaded_info = _try_archive_identifier(ident, dest)
                if downloaded_info:
                    break

            if not downloaded_info and item.get("query"):
                adv = requests.get(
                    "https://archive.org/advancedsearch.php",
                    params={"q": item["query"], "fl[]": ["identifier", "title"], "rows": 5, "output": "json"},
                    headers=HEADERS,
                    timeout=REQUEST_TIMEOUT_S,
                )
                if adv.status_code == 200:
                    docs = adv.json().get("response", {}).get("docs", [])
                    for d in docs:
                        ident = d.get("identifier")
                        if not ident:
                            continue
                        downloaded_info = _try_archive_identifier(ident, dest)
                        if downloaded_info:
                            break

            if downloaded_info:
                results.append(
                    {
                        **item,
                        "actual_filename": downloaded_info["filename"],
                        "source_url": downloaded_info["resolved_url"],
                        "status": "downloaded",
                    }
                )
                print(f"[OK][Archive] {downloaded_info['filename']} ({downloaded_info['bytes']//1024} KB)")
            else:
                print(f"[SKIP][Archive] {item['dest_filename']}")
        except (requests.RequestException, ValueError, KeyError, TypeError) as exc:
            logging.getLogger(__name__).warning("Archive fetch failed for %s: %s", item["dest_filename"], exc)
            print(f"[ERR][Archive] {item['dest_filename']}")
    return results


def _fetch_milne_oer_interpersonal(dest_dir: Path) -> list[dict[str, Any]]:
    """Fetch 2020 SUNY Milne OER textbook: Interpersonal Communication: A Mindful Approach."""
    dest = dest_dir / "Wrench_Jason_Interpersonal_Communication_Mindful_Approach_2020_en.pdf"
    item = {
        "id": "wrench_interpersonal_communication_mindful_2020_en",
        "title": "Interpersonal Communication: A Mindful Approach to Relationships",
        "author": "Jason S. Wrench, Narissra M. Punyanunt-Carter, Katherine S. Thweatt",
        "lang": "en",
        "hearts": 0,
        "category": "CAT-05",
        "targets": ["facilitation", "slack_messengers", "email"],
        "dest_filename": dest.name,
        "notes": "Vidkrytyy pidruchnyk SUNY (2020) z usvidomlenoho mizhosobystisnoho spilkuvannya.",
    }
    existing = _existing_book(dest)
    if existing is not None:
        return [{**item, "actual_filename": existing.name, "status": "already_exists"}]

    landing = "https://milneopentextbooks.org/interpersonal-communication-a-mindful-approach-to-relationships/"
    try:
        resp = requests.get(landing, headers=HEADERS, timeout=REQUEST_TIMEOUT_S)
        if resp.status_code == 200:
            soup = BeautifulSoup(resp.text, "lxml")
            candidates: list[str] = []
            for a in soup.find_all("a", href=True):
                href = urljoin(resp.url, str(a["href"]))
                low = href.lower()
                if any(tok in low for tok in (".pdf", ".epub", "type=pdf", "type=epub")):
                    candidates.append(href)
            for url in candidates:
                info = download_verified_book(
                    url,
                    dest,
                    ".pdf",
                    headers=HEADERS,
                    validator=validate_book_bytes,
                    timeout=REQUEST_TIMEOUT_S,
                    min_bytes=MIN_BOOK_BYTES,
                    max_bytes=MAX_BOOK_BYTES,
                    min_pages=10,
                )
                if info:
                    print(f"[OK][MilneOER] {info['filename']} ({info['bytes']//1024} KB)")
                    return [{**item, "actual_filename": info["filename"], "source_url": info["resolved_url"], "status": "downloaded"}]
    except (requests.RequestException, OSError, ValueError) as exc:
        logging.getLogger(__name__).warning("MilneOER fetch failed for %s: %s", dest.name, exc)
    print(f"[SKIP][MilneOER] {dest.name}")
    return []


def _fetch_yakubinskiy_1923_ru(dest_dir: Path) -> list[dict[str, Any]]:
    """Compile L.P. Yakubinsky's 1923 'O dialogicheskoy rechi' from ruthenia.ru into EPUB via pandoc."""
    dest = dest_dir / "Yakubinskiy_LP_O_dialogicheskoy_rechi_1923_ru.epub"
    item = {
        "id": "yakubinskiy_o_dialogicheskoy_rechi_1923_ru",
        "title": "O dyalohycheskoy rechy",
        "author": "L.P. Yakubynskyy",
        "lang": "ru",
        "hearts": 2,
        "category": "CAT-05",
        "targets": ["facilitation", "speech", "research"],
        "dest_filename": dest.name,
        "notes": "Persha fundamentalna linhvistychna pratsya pro dialoh (1923).",
    }
    if dest.is_file():
        return [{**item, "actual_filename": dest.name, "status": "already_exists"}]
    if not PANDOC_BIN.is_file():
        return []

    index_url = "https://www.ruthenia.ru/1920s/yakubinsky/dialog.htm"
    try:
        resp = requests.get(index_url, headers=HEADERS, timeout=REQUEST_TIMEOUT_S)
        if resp.status_code != 200:
            return []
        resp.encoding = resp.apparent_encoding or "windows-1251"
        soup = BeautifulSoup(resp.text, "lxml")
        chapter_urls: list[str] = []
        for a in soup.find_all("a", href=True):
            href = str(a["href"]).strip()
            if href.lower().endswith((".htm", ".html")):
                full = urljoin(index_url, href)
                if "yakubinsky" in full and full not in chapter_urls and full != index_url:
                    chapter_urls.append(full)
        if not chapter_urls:
            chapter_urls = [index_url]

        sections: list[str] = ["# O dyalohycheskoy rechy\n\n**Avtor:** L. P. Yakubynskyy (1923)\n"]
        for ch_url in chapter_urls[:20]:
            ch_resp = requests.get(ch_url, headers=HEADERS, timeout=REQUEST_TIMEOUT_S)
            if ch_resp.status_code != 200:
                continue
            ch_resp.encoding = ch_resp.apparent_encoding or "windows-1251"
            ch_soup = BeautifulSoup(ch_resp.text, "lxml")
            for tag in ch_soup(["script", "style"]):
                tag.decompose()
            parts: list[str] = []
            for el in ch_soup.find_all(["h1", "h2", "h3", "p", "blockquote"]):
                txt = el.get_text(" ", strip=True)
                if not txt or txt.startswith(("<<", ">>")):
                    continue
                if el.name in {"h1", "h2", "h3"}:
                    parts.append(f"## {txt}")
                else:
                    parts.append(txt)
            if parts:
                sections.append("\n\n".join(parts))

        md_text = "\n\n".join(sections)
        if len(md_text.split()) < 300:
            return []

        with tempfile.TemporaryDirectory(prefix="yakub_") as tmpdir:
            tmp = Path(tmpdir)
            md_in = tmp / "yakubinskiy.md"
            epub_out = tmp / dest.name
            md_in.write_text(md_text, encoding="utf-8")
            res = subprocess.run(
                [
                    str(PANDOC_BIN),
                    str(md_in),
                    "-f",
                    "markdown",
                    "-t",
                    "epub",
                    "--metadata",
                    "title=O dyalohycheskoy rechy (1923)",
                    "--metadata",
                    "author=L.P. Yakubynskyy",
                    "-o",
                    str(epub_out),
                ],
                stdin=subprocess.DEVNULL,
                capture_output=True,
                text=True,
                timeout=60,
                shell=False,
            )
            if res.returncode == 0 and epub_out.is_file():
                data = epub_out.read_bytes()
                validate_book_bytes(data, ".epub")
                part = dest.with_name(dest.name + ".part")
                part.write_bytes(data)
                os.replace(part, dest)
                print(f"[OK][Ruthenia->EPUB] {dest.name} ({len(data)//1024} KB)")
                return [{**item, "actual_filename": dest.name, "source_url": index_url, "status": "downloaded"}]
    except (requests.RequestException, subprocess.SubprocessError, OSError, ValueError) as exc:
        logging.getLogger(__name__).warning("Ruthenia fetch failed for %s: %s", dest.name, exc)
    print(f"[SKIP][Ruthenia] {dest.name}")
    return []


def fetch_all(dest_dir: Path = COMMUNICATION_LIBRARY_DIR) -> Path:
    """Run all open-access discovery & download batches and write DOWNLOADED_METADATA.json."""
    _ = resolve_tqr_home()
    dest_dir.mkdir(parents=True, exist_ok=True)
    all_records: list[dict[str, Any]] = []
    all_records.extend(_fetch_search_redirects(dest_dir))
    all_records.extend(_fetch_archive_org(dest_dir))
    all_records.extend(_fetch_milne_oer_interpersonal(dest_dir))
    all_records.extend(_fetch_yakubinskiy_1923_ru(dest_dir))
    fetch_krainikova_2024(dest_dir)

    meta_path = dest_dir / "DOWNLOADED_METADATA.json"
    part = meta_path.with_suffix(".json.part")
    part.write_text(json.dumps(all_records, indent=2, ensure_ascii=False) + "\n", encoding="utf-8")
    os.replace(part, meta_path)
    print(f"\nTotal fetched/verified open-access records: {len(all_records)} -> {meta_path}")
    return meta_path


def fetch_krainikova_2024(dest_dir: Path = COMMUNICATION_LIBRARY_DIR) -> bool:
    """Try fetching open-access PDF of Ryzhko, Krainikova, Krainikov (2024) without CAPTCHA bypass."""
    dest = dest_dir / "Ryzhko_Kraynikova_ShI_v_reklamniy_industrii_2024_uk.pdf"
    if dest.is_file():
        return True
    urls = [
        "https://vertexaisearch.cloud.google.com/grounding-api-redirect/AUZIYQHLOo5sTAqKZxxeWO8HisitVqETk85Xn3Ila9rEjCDseQ2WVedKjBIZEAZ38kzWF6NEDLqw18CtoUQ4_W0kiXijApcO-khjx889XhCoPpq7jXnFy_IXhv3R6nDkR7CvxdJ73Hixue3gH-GZLDtTBbD45Q8JRmEivGgUBRWpuPk8",
        "https://doi.org/10.32840/cpu2219-8741/2024.1(57).15",
        "https://www.researchgate.net/profile/Tetiana-Krainikova/publication/381321900_SI_V_REKLAMNIJ_INDUSTRII_KEJSI_TA_TENDENCII/links/66696448b769e769192d119f/SI-V-REKLAMNIJ-INDUSTRII-KEJSI-TA-TENDENCII.pdf",
    ]
    for url in urls:
        info = download_verified_book(
            url,
            dest,
            ".pdf",
            headers=HEADERS,
            validator=validate_book_bytes,
            timeout=REQUEST_TIMEOUT_S,
            min_bytes=MIN_BOOK_BYTES,
            max_bytes=MAX_BOOK_BYTES,
        )
        if info:
            print(f"[OK][Krainikova2024] {info['filename']} ({info['bytes']//1024} KB)")
            return True
    print("[SKIP][Krainikova2024] No direct non-gated PDF returned")
    return False


if __name__ == "__main__":
    import sys
    if "--only-krainikova" in sys.argv:
        fetch_krainikova_2024()
    else:
        fetch_all()
