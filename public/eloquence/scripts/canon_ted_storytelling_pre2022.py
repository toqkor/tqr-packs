"""TED Peers & Storytelling Canon (<= 2022): catalog entries and open-access downloader."""

from __future__ import annotations

import hashlib
import json
import logging
import os
from pathlib import Path
from typing import Any
from urllib.parse import urljoin

import requests

try:
    from bs4 import BeautifulSoup
except ImportError:  # optional dependency
    BeautifulSoup = None
try:
    from .sync_communication_library import COMMUNICATION_LIBRARY_DIR, validate_book_bytes
except ImportError:
    from sync_communication_library import COMMUNICATION_LIBRARY_DIR, validate_book_bytes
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


TED_STORYTELLING_TARGETS: list[dict[str, Any]] = [
    {
        "id": "tp_campbell_hero_with_a_thousand_faces_1949",
        "title": "The Hero with a Thousand Faces",
        "author": "Joseph Campbell",
        "lang": "en",
        "hearts": 3,
        "pub_year": 1949,
        "category": "CAT-08",
        "dest_filename": "TS_Campbell_Joseph_Hero_with_a_Thousand_Faces_1949_en.pdf",
        "targets": ["speech", "article", "book", "presentation"],
        "archive_ids": ["herowiththousand00camp", "herowiththousand00camp_0"],
        "archive_query": 'title:"Hero with a Thousand Faces" AND creator:"Campbell" AND mediatype:texts AND year:[1949 TO 2022] AND (language:eng OR language:English)',
        "direct_urls": [
            "https://vertexaisearch.cloud.google.com/grounding-api-redirect/AUZIYQGtOTrsVF2I2JAejFflPF_JGA12ApX-p4lKAsiQqg73-hcp8GhGyWrfC1rh0ewRNHME5pFoKkTdk-GxvzZ-NS9CjO2BgvWoTRJTZeiYPRC8JVxcqU1TeB-W8izQmvJXmt-J7TV80x-wOCmjEtxmbm7UH2wZ4yISJErlj_DTAO0Vh3ULZdoiiIhTbxpRE5Vwen3eIbMJKKnKk6PVSnEgFy9pC6sRX9nfLlJUk389Ie6oJkhKquSBZSz8eMe0FmLbnE-yxRMekKBL7FgtnA==",
            "https://vertexaisearch.cloud.google.com/grounding-api-redirect/AUZIYQF2xOG89o-fDuiEDFMUFM5k5sRHkEVwkOHZB2i9Rwyy3x1g0ssi5eugGBz--A987mKcTkEPmdXj_r-K3ZQil-ImiSlX1R-CfIat_QAY-B5RIqIK7UAJSsZ25SitVrcjFO5sKu3vhv8ICErggpNvoI9Lc3SbeZkn8ri_vk-m2ObtxEAc3NtrJU4TQbyPPUt537AWGecYk8tK7fW2N46gVWh9KwyhODIrw5CAQU19TzSIMGNunNk=",
            "https://vertexaisearch.cloud.google.com/grounding-api-redirect/AUZIYQFGXDTs_RU_1BixGKIFxMVVRxfmI5q-yB7A009E5417LclAFLR76TsA3GdDWVvzuGuFtAuXsYJq4HgOZJoFnnxC4I3bNVX7uCZ1bmorNKxY_GrTvd0yrm-RPOJeg1DAfC4iJZHEaSMio2x76HmBWz5iXAVUOHNEXgSrL0OMluYiOkmgHOQm0dFdYE9n-G0amRoBt0j3QIHaxiEaVFVyk0w=",
        ],
        "notes": "Monomif ta arkhetypova struktura Podorozhi Heroya (1949): poklyk, porih, vyprobuvannya, transformatsiya y povernennya z darom.",
    },
    {
        "id": "tp_mckee_story_1997",
        "title": "Story: Substance, Structure, Style, and the Principles of Screenwriting",
        "author": "Robert McKee",
        "lang": "en",
        "hearts": 3,
        "pub_year": 1997,
        "category": "CAT-08",
        "dest_filename": "TS_McKee_Robert_Story_1997_en.pdf",
        "targets": ["speech", "article", "book", "presentation"],
        "archive_ids": ["robertmckeestorypdf0000unse"],
        "archive_query": 'title:"Story" AND creator:"Robert McKee" AND year:[1997 TO 2022]',
        "direct_urls": [
            "https://vertexaisearch.cloud.google.com/grounding-api-redirect/AUZIYQGmXQOvlqRqb9mhy7x_m8FakIHaP7EkFUXRVNQ1uu84zoy0Dg2EW0dVt2LT0ske1cG3VasPmfXZmoJ1bTsxwGxMmY4MStmYGUM0XYadGaZ_TdJICpk5Nha8zeXj81LU_9zortyJmYlXU09dj0FjsRpEURl9Dq0JPAGx-M9VbtefxoeniJtVDNyurabkKZX06-4ssLtKBBdyDl7RNBxkaIMcWOfyje3lY--g9r61woNi5syaMQ9w_O9JyFcNYfo4PW5TkY-BqlMAdv_QuII0GpLj8JbRvCzamwK2t8NNQRfztaVwoNa9mlhGfaoVQaMAoY2aFyyZH-IQDUpxBcodPR_MyQ==",
        ],
        "notes": "Fundamentalna teoriya dramaturhiyi ta arky zmin (1997): intsydent, shcho zapuskaye istoriyu, prohresyvne uskladnennya, kryza, kulminatsiya y rozv'yazka.",
    },
    {
        "id": "tp_goldstein_martin_cialdini_yes_50_60_ways_2008",
        "title": "Yes! 50 Scientifically Proven Ways to Be Persuasive",
        "author": "Noah J. Goldstein, Steve J. Martin, Robert B. Cialdini",
        "lang": "ru",
        "hearts": 3,
        "pub_year": 2008,
        "category": "CAT-04",
        "dest_filename": "TS_Goldstein_Martin_Cialdini_Yes_50_Ways_2008_en.pdf",
        "targets": ["email", "website", "social_media_post", "speech"],
        "archive_ids": [],
        "archive_query": 'title:"Scientifically Proven Ways to Be Persuasive" AND year:[2008 TO 2022]',
        "direct_urls": [
            "https://vertexaisearch.cloud.google.com/grounding-api-redirect/AUZIYQHXyFPtEUINXW_UrMkw-1oXlcf5NxbLD7b_ZjIX3jUIPA6py27lyBsTEPnvqPVvQIhDevFFA_Jva5dXhrCa5yIMC_83LqHZ0MfPMBiglnONl4wg5vaMTGgCL3LTC-Glji5Yzst1OWKHDJDnDuZZ-7l3KgWKh8GcCLvgZx64LFYebd9qCoKT7gXypElCPRF8d5Ruvx1yj681v-4R8EzOMBGBbS3Z-mK91cY=",
            "https://vertexaisearch.cloud.google.com/grounding-api-redirect/AUZIYQFgGPzC_2_k5KHTB9Q78oLi2F4T0msxLCKKsXW4w2TckepX6j-WVpkGXkC6pg_xUlAPyTFR4mgDqrKKKXjz3LfiNp6Q51absI5txsdSqePBhXCvrbqsEd09VYiKa0jFw01aF_WwYtnp6Zh_d3wX_oom6H2hg9kX6CPY_GIn62SWG-8_XepBgi3sVtVO_iEX6xLW5JVmkg7pHz_ziFsQvmz1qtxFf_sOb9IF57F9XS3m3WNt2eL4MHynrobW74vNM_5Fn5k=",
        ],
        "notes": "50 eksperymentalno dovedenykh mikro-interventsiy sotsialnoho dokazu, vzayemnosti, defitsytu ta kohnityvnoho freyminhu (2008).",
    },
    {
        "id": "tp_gallo_talk_like_ted_2014",
        "title": "Talk Like TED: The 9 Public-Speaking Secrets of the World's Top Minds",
        "author": "Carmine Gallo",
        "lang": "en",
        "hearts": 3,
        "pub_year": 2014,
        "category": "CAT-01",
        "dest_filename": "TS_Gallo_Carmine_Talk_Like_TED_2014_en.pdf",
        "targets": ["speech", "presentation", "social_media_post"],
        "archive_ids": [],
        "archive_query": 'title:"Talk Like TED" AND mediatype:texts AND year:[2014 TO 2022]',
        "direct_urls": [
            "https://vertexaisearch.cloud.google.com/grounding-api-redirect/AUZIYQG53In5MQu1NGoFxt2ECcLTzrPFCqphFKGGUeb4lu_Dc_7p9HjrzrM27qk_EA-uITD_mMjPs2zJedaOsgm124mcXyShrh4szQzotcRDJg_9yr6LVRavi2-gIVvjOcBBqTIxAdr9r80=",
            "https://vertexaisearch.cloud.google.com/grounding-api-redirect/AUZIYQGE-LEHtgcojHPHCaAQEPVdlGHJLkYBf47IIZGpvrF-ipNVbxZ7wfiO2ISyXiElNEO-QMQWO8BU1G00XGYj1mZN67IJGNE6VFVsSmrcP_5D9BAF_MSW54x9CbdI2U-TwDkuk529dG1qlDOOZnSYRZjOQDTedWyLyRm2g8WL3dsf7LpFCQvuhtxYoiRUAJoWvN9izmmoWlTIve1yIMVSWBR3MA69Sf4490R2tRxHUbXISgVEkI12qV_6zQcV9mTRqyYcoF0yZJTRDg==",
        ],
        "notes": "Analiz 500+ vystupiv TED (2014): emotsiyna, novatorska ta pam'yatna podacha, pravylo 18 khvylyn i multysensornyy storitelinh.",
    },
    {
        "id": "tp_duarte_resonate_2010",
        "title": "Resonate: Present Visual Stories that Transform Audiences",
        "author": "Nancy Duarte",
        "lang": "en",
        "hearts": 3,
        "pub_year": 2010,
        "category": "CAT-07",
        "dest_filename": "TS_Duarte_Nancy_Resonate_2010_en.pdf",
        "targets": ["presentation", "speech"],
        "archive_ids": ["resonatepresentv00duar"],
        "archive_query": 'title:"Resonate" AND "Duarte" AND mediatype:texts AND year:[2010 TO 2022]',
        "direct_urls": [],
        "notes": "Arkhitektura prezentatsiy cherez kontrast 'What is' vs 'What could be' ta Sparkline-rytm emotsiynoho rezonansu (2010).",
    },
    {
        "id": "tp_sinek_start_with_why_2009_en",
        "title": "Start with Why: How Great Leaders Inspire Everyone to Take Action",
        "author": "Simon Sinek",
        "lang": "en",
        "hearts": 3,
        "pub_year": 2009,
        "category": "CAT-01",
        "dest_filename": "TS_Sinek_Simon_Start_with_Why_2009_en.pdf",
        "targets": ["speech", "presentation", "website", "social_media_post"],
        "archive_ids": ["startwithwhyhowg00sine"],
        "archive_query": 'title:"Start with Why" AND creator:"Sinek" AND year:[2009 TO 2022] AND (language:eng OR language:English)',
        "direct_urls": [],
        "notes": "Zolote Kolo (Why -> How -> What) ta biolohiya natkhnennya v liderskykh promovakh i TED-vystupakh (2009).",
    },
    {
        "id": "tp_reynolds_presentation_zen_2008",
        "title": "Presentation Zen: Simple Ideas on Presentation Design and Delivery",
        "author": "Garr Reynolds",
        "lang": "en",
        "hearts": 3,
        "pub_year": 2008,
        "category": "CAT-07",
        "dest_filename": "TS_Reynolds_Garr_Presentation_Zen_2008_en.pdf",
        "targets": ["presentation", "speech"],
        "archive_ids": ["presentationzens0002reyn", "presentationzend0000reyn"],
        "archive_query": 'title:"Presentation Zen" AND mediatype:texts AND year:[2008 TO 2022]',
        "direct_urls": [],
        "notes": "Minimalizm slaydiv, vizualna chystota, pravylo odnoho povidomlennya na slayd ta pryrodna prysutnist spikera (2008).",
    },
    {
        "id": "tp_heath_prylipy_made_to_stick_uk_ru",
        "title": "Made to Stick: Why Some Ideas Survive and Others Die",
        "author": "Chip Heath, Dan Heath",
        "lang": "en",
        "hearts": 3,
        "pub_year": 2007,
        "category": "CAT-08",
        "dest_filename": "TS_Heath_Chip_Dan_Made_to_Stick_2007_en.pdf",
        "targets": ["article", "speech", "presentation", "social_media_post"],
        "archive_ids": ["madetostickwhyso00heat"],
        "archive_query": 'title:"Made to Stick" AND mediatype:texts AND year:[2007 TO 2022]',
        "direct_urls": [],
        "notes": "Matrytsya SUCCESs (Simple, Unexpected, Concrete, Credible, Emotional, Stories) dlya idey, shcho prylypayut (2007).",
    },
    {
        "id": "tp_storr_science_of_storytelling_2019",
        "title": "The Science of Storytelling",
        "author": "Will Storr",
        "lang": "en",
        "hearts": 3,
        "pub_year": 2019,
        "category": "CAT-08",
        "dest_filename": "TS_Storr_Will_Science_of_Storytelling_2019_en.pdf",
        "targets": ["article", "book", "speech", "social_media_post"],
        "archive_ids": [],
        "archive_query": 'title:"Science of Storytelling" AND mediatype:texts AND year:[2019 TO 2022]',
        "direct_urls": [],
        "notes": "Neyrobiolohiya opovidi (2019): model peredbachuvalnoho mozku, sakralna vada personazha (Sacred Flaw) ta moment zminy.",
    },
    {
        "id": "tp_dicks_storyworthy_2018",
        "title": "Storyworthy: Engage, Teach, Persuade, and Change Your Life Through the Power of Storytelling",
        "author": "Matthew Dicks",
        "lang": "en",
        "hearts": 3,
        "pub_year": 2018,
        "category": "CAT-08",
        "dest_filename": "TS_Dicks_Matthew_Storyworthy_2018_en.pdf",
        "targets": ["speech", "social_media_post", "article"],
        "archive_ids": [],
        "archive_query": 'title:"Storyworthy" AND creator:"Dicks" AND year:[2018 TO 2022]',
        "direct_urls": [],
        "notes": "Praktykum chempiona The Moth (2018): p'yatysekundnyy moment transformatsiyi, Homework for Life, stavky ta kontrast pochatku y finalu.",
    },
    {
        "id": "tp_gottschall_storytelling_animal_2012",
        "title": "The Storytelling Animal: How Stories Make Us Human",
        "author": "Jonathan Gottschall",
        "lang": "en",
        "hearts": 2,
        "pub_year": 2012,
        "category": "CAT-08",
        "dest_filename": "TS_Gottschall_Jonathan_Storytelling_Animal_2012_en.pdf",
        "targets": ["article", "book", "speech"],
        "archive_ids": ["storytellinganim00gott"],
        "archive_query": 'title:"Storytelling Animal" AND mediatype:texts AND year:[2012 TO 2022]',
        "direct_urls": [],
        "notes": "Evolyutsiyna psykholohiya storitelinhu (2012): chomu istoriyi diyut yak symulyator sotsialnykh zahroz i formuyut moral.",
    },
    {
        "id": "tp_voss_never_split_the_difference_2016_en",
        "title": "Never Split the Difference: Negotiating As If Your Life Depended On It",
        "author": "Chris Voss, Tahl Raz",
        "lang": "en",
        "hearts": 3,
        "pub_year": 2016,
        "category": "CAT-03",
        "dest_filename": "TS_Voss_Chris_Never_Split_the_Difference_2016_en.pdf",
        "targets": ["debate_qa", "chat_slack", "email", "speech"],
        "archive_ids": [],
        "archive_query": 'title:"Never Split the Difference" AND creator:"Voss" AND year:[2016 TO 2022]',
        "direct_urls": [
            "https://vertexaisearch.cloud.google.com/grounding-api-redirect/AUZIYQF-4H1Y6hJH5bbxm4OVGdbwa1DiXtSrhonVE5s8LuJXw_CiLd60_3q6zZis7dB1ZcZ2kIQ9Zbfj90S0Th3axm1Gld_dwvtdE5BAk-BlexyI4WrJnMmdSriycRR7q5U=",
        ],
        "notes": "Taktychna empatiya perehovirnyka FBR (2016): markuvannya emotsiy (labeling), dzerkalyuvannya, kalibrovani zapytannya 'How/What' ta 'That's right'.",
    },
    {
        "id": "tp_berger_zarazlyvyy_contagious_uk_ru",
        "title": "Contagious: Why Things Catch On",
        "author": "Jonah Berger",
        "lang": "en",
        "hearts": 2,
        "pub_year": 2013,
        "category": "CAT-04",
        "dest_filename": "TS_Berger_Jonah_Contagious_2013_en.pdf",
        "targets": ["social_media_post", "website", "article"],
        "archive_ids": ["contagiouswhythi0000berg", "contagiouswhythi0000berg_p9o0"],
        "archive_query": 'title:"Contagious" AND "Jonah Berger" AND mediatype:texts AND year:[2013 TO 2022]',
        "direct_urls": [],
        "notes": "Shist drayveriv viralnosti STEPPS (2013): Social Currency, Triggers, Emotion, Public, Practical Value, Stories.",
    },
    {
        "id": "tp_heinrichs_thank_you_for_arguing_2007",
        "title": "Thank You for Arguing: What Aristotle, Lincoln, and Homer Simpson Can Teach Us About the Art of Persuasion",
        "author": "Jay Heinrichs",
        "lang": "en",
        "hearts": 3,
        "pub_year": 2007,
        "category": "CAT-02",
        "dest_filename": "TS_Heinrichs_Jay_Thank_You_for_Arguing_2007_en.pdf",
        "targets": ["debate_qa", "speech", "article", "email"],
        "archive_ids": [],
        "archive_query": 'title:"Thank You for Arguing" AND mediatype:texts AND year:[2007 TO 2022]',
        "direct_urls": [],
        "notes": "Suchasnyy posibnyk iz klasychnoyi rytoryky (2007): etos, pafos, lohos, sofistyka, kairos ta vyhrash u superechtsi bez vorozhosti.",
    },
    {
        "id": "tp_carnegie_how_to_win_friends_3in1_1936",
        "title": "How to Win Friends and Influence People",
        "author": "Dale Carnegie",
        "lang": "ru",
        "hearts": 3,
        "pub_year": 1936,
        "category": "CAT-05",
        "dest_filename": "TS_Carnegie_Dale_How_to_Win_Friends_1936_en.pdf",
        "targets": ["slack_messengers", "email", "speech", "debate_qa"],
        "archive_ids": [],
        "archive_query": 'title:"How to Win Friends and Influence People" AND creator:"Carnegie" AND year:[1936 TO 2022]',
        "direct_urls": [
            "https://vertexaisearch.cloud.google.com/grounding-api-redirect/AUZIYQEwQlEKx87hR4PXLNOLEbMIayVhB7iMGC2ohOT4awtv1rPj4PliFxJr-71ECI-aXU7S5kNSO-avWiD_VH8DMwgOHNrmRPEWDdt5m-pZzxwTc5MWBH25J4QMXQEf3GyvCm_d6mX1uBiwQjkBqmbk_wzTqiXRVzWFP46a6CB8YMn2WQkhQ893BpiSfH10998MahLhH4x2FGWIiiB1kg==",
        ],
        "notes": "Klasyka mizhosobystisnoho vplyvu ta empatiyi (1936): shchyryy interes do spivrozmovnyka, povaha do hidnosti ta zhoda bez konfrontatsiyi.",
    },
]


def _make_catalog_entries() -> list[dict[str, Any]]:
    entries: list[dict[str, Any]] = []
    for item in TED_STORYTELLING_TARGETS:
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


TED_STORYTELLING_CATALOG_ENTRIES: list[dict[str, Any]] = _make_catalog_entries()


def _existing_book(dest: Path) -> Path | None:
    for cand in (dest, dest.with_suffix(".pdf"), dest.with_suffix(".epub"), dest.with_suffix(".djvu")):
        if cand.is_file():
            return cand
    return None


def _extract_pdf_links_from_html(html_bytes: bytes, base_url: str) -> list[str]:
    soup = BeautifulSoup(html_bytes, "html.parser")
    links: list[str] = []
    for a in soup.find_all("a", href=True):
        href = str(a["href"]).strip()
        if ".pdf" in href.lower():
            links.append(urljoin(base_url, href))
    return links[:5]


def _download_verified(
    url: str,
    dest: Path,
    expected_ext: str,
    min_pages: int = 10,
    follow_html_pdf: bool = True,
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
            if follow_html_pdf and "text/html" in resp.headers.get("Content-Type", "").lower():
                for pdf_url in _extract_pdf_links_from_html(data, resp.url):
                    res = _download_verified(pdf_url, dest, ".pdf", min_pages=min_pages, follow_html_pdf=False)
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
    except Exception:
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
            info = _download_verified(dl_url, dest, Path(fname).suffix, min_pages=min_pages, follow_html_pdf=False)
            if info:
                return info
    except Exception:
        return None
    return None


def fetch_ted_storytelling_canon(dest_dir: Path = COMMUNICATION_LIBRARY_DIR) -> Path:
    """Download and validate open-access pre-2022 TED peers & storytelling canon into dest_dir."""
    _ = resolve_tqr_home()
    dest_dir.mkdir(parents=True, exist_ok=True)
    records: list[dict[str, Any]] = []

    for item in TED_STORYTELLING_TARGETS:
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

    manifest_path = dest_dir / "DOWNLOADED_TED_STORYTELLING.json"
    part = manifest_path.with_name(manifest_path.name + ".part")
    part.write_text(json.dumps(records, indent=2, ensure_ascii=False) + "\n", encoding="utf-8")
    os.replace(part, manifest_path)
    print(f"\nManifest written: {manifest_path} (total={len(records)})")
    return manifest_path


if __name__ == "__main__":
    fetch_ted_storytelling_canon()
