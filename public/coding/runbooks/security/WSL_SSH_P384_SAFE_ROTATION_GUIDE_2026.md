---
type: Runbook
title: Bezpechne perevedennya WSL, GitHub i suchasnykh serveriv z Ed25519 na ECDSA P-384 (bez ryzyku dlya Ubuntu 26.04 ta Ubuntu 16.04)
description: Praktychna instruktsiya z perevirky stanu WSL Ubuntu 26.04.1 LTS / gemini-env, zaboronenykh hlobalnykh zmin ta bezshovnoyi rotatsiyi SSH-klyuchiv na ECDSA P-384 iz rezervnym kopiyuvannyam i vidkatom.
tags:
- editorial_corpus
- docs
- security
- pqc
- ssh
- wsl
status: stable
generated:
  by: agent:antigravity
  at: '2026-12-02T22:45:00Z'
stale_after: '2027-06-02'
---

# Bezpechne perevedennya WSL, GitHub i suchasnykh serveriv z `Ed25519` na `ECDSA P-384`

**Pov'yazanyy dokument:** [PQC_NSA_ADVISORY_2026_12_ASSESSMENT.md](PQC_NSA_ADVISORY_2026_12_ASSESSMENT.md)  
**Pryznachennya:** Operatsiynyy dovidnyk (bez zmin u systemnykh faylakh WSL chy na boyovomu serveri `Ubuntu 16.04`).

---

## 1. Chomu systemni konfihuratsiyi WSL ta `gemini-env` chipaty NE potribno

Za rezultatamy audytu robochoyi stantsiyi (`Ubuntu 26.04.1 LTS`):

* **Systemnyy stek ta Conda `gemini-env` uzhe na `OpenSSL 3.5.9`.** U hiltsi OpenSSL 3.5 hibrydnyy postkvantovyy obmin klyuchamy `X25519MLKEM768` uvimknenyy u bazovomu spysku hrup `ClientHello` za zamovchuvannyam. Otzhe, `curl`, `git` ta Python-pakety v `gemini-env` (`cryptography 50.0.2`, `requests`, `httpx`, `urllib3`) uzhe zakhyshchayut trafik iz suchasnymy serveramy bez zhodnykh pravok u `/etc/ssl/`.
* **Kliyent `OpenSSH 10.2p1` uzhe stavyt `mlkem768x25519-sha256` pershym** u `KexAlgorithms`.
* **Otochennya `miniconda3/envs/gemini-env` izolovane** vid systemnoho `/etc/ssl/openssl.cnf` i vykorystovuye vlasnu biblioteku `OpenSSL 3.5.9` + `certifi` / `truststore`.

### Choho robyty NE mozhna (ryzyk zlamaty WSL abo vtratyty SSH-dostup)

| Diya | Naslidok |
| :--- | :--- |
| Zhorstko vymykaty `X25519` abo `P-256` u `/etc/ssl/` chy `gemini-env` | Vidpadut `pip`, `conda`, `apt` i HTTPS-z'yednannya iz serveramy, yaki shche vykorystovuyut sertyfikaty `P-256` abo TLS 1.2 (zokrema z potochnym `encyclopedia.example.org` na `Ubuntu 16.04`). |
| Hlobalno zadavaty `RequiredRSASize 3072` chy prybyraty `ssh-ed25519` / `nistp256` u `~/.ssh/config` | Myttyevo zablokuye SSH-vkhid na `Ubuntu 16.04` (`OpenSSH 7.2p2`) ta inshi vuzly zi starymy khost-klyuchamy. |
| Vruchnu kompilyuvaty `OpenSSH 10.6` poverkh `Ubuntu 26.04` | Ryzyk konfliktiv iz `apt` i `ssh-agent`; onovlennya varto otrymuvaty shtatno cherez `sudo apt update && sudo apt upgrade`. |

---

## 2. Chastyna A. Bezshovne perevedennya GitHub z `Ed25519` na `ECDSA P-384` (5 krokiv)

Zamist toho shchob perezapysuvaty nayavni fayly `~/.ssh/`, stvoryuyemo okremyy klyuch `id_ecdsa_p384` i trymayemo obydva klyuchi aktyvnymy do povnoyi perevirky.

### Krok 1. Rezervna kopiya `~/.ssh/config` ta inventaryzatsiya publichnykh klyuchiv
```bash
cp -a ~/.ssh/config ~/.ssh/config.bak.$(date +%Y%m%d)
ls -la ~/.ssh/*.pub
```
*Vidkat u bud-yaku myt odniyeyu komandoyu:*
```bash
cp -f ~/.ssh/config.bak.$(date +%Y%m%d) ~/.ssh/config
```

### Krok 2. Heneratsiya okremoho klyucha `ECDSA P-384`
```bash
ssh-keygen -t ecdsa -b 384 -f ~/.ssh/id_ecdsa_p384 -C "wsl-p384-2026"
```
* Zadayte nadiynu parolnu frazu (*passphrase*).
* Komanda stvoryt lyshe dva novi fayly (`~/.ssh/id_ecdsa_p384` z pravamy `600` ta `~/.ssh/id_ecdsa_p384.pub`) i **nichoho ne perezapyshe**.

### Krok 3. Dodavannya novoho publichnoho klyucha v GitHub (staryy poky NE vydalyaty)
Vyvedit publichnyy klyuch:
```bash
cat ~/.ssh/id_ecdsa_p384.pub
```
Skopiyuyte ves ryadok (pochynayetsya z `ecdsa-sha2-nistp384 ...`), vidkryyte **GitHub → Settings → SSH and GPG keys → New SSH key**, vkazhit:
* **Title:** `WSL Ubuntu 26.04 P-384 (2026-12)`
* **Key type:** `Authentication Key`

*(Abo cherez `gh` CLI: `gh ssh-key add ~/.ssh/id_ecdsa_p384.pub --title "WSL Ubuntu 26.04 P-384 (2026-12)" --type authentication`).*

### Krok 4. Izolovana perevirka SAME novoho klyucha (obkhid keshu `ssh-agent`)
```bash
ssh -o IdentitiesOnly=yes -i ~/.ssh/id_ecdsa_p384 -T git@github.com
```
> **Chomu `-o IdentitiesOnly=yes` krytychno vazhlyvyy:** bez tsoho praportsya `ssh` mozhe nepomitno pidstavyty staryy klyuch `Ed25519` iz keshu `ssh-agent`. Lyshe z `-o IdentitiesOnly=yes` uspishna vidpovid `Hi <lohin>! You've successfully authenticated...` harantuye, shcho GitHub pryynyav same `id_ecdsa_p384`.

### Krok 5. Pryv'yazka novoho klyucha u `~/.ssh/config` i vydalennya staroho z GitHub
1. Dodayte (abo onovit) u `~/.ssh/config` okremyy blok dlya GitHub, **ne chipayuchy blokiv inshykh serveriv**:
   ```sshconfig
   Host github.com
       HostName github.com
       User git
       IdentityFile ~/.ssh/id_ecdsa_p384
       IdentitiesOnly yes
   ```
2. Perevirte zvychaynyy vyklyk bez praportsiv:
   ```bash
   ssh -T git@github.com
   ```
3. Perekonavshys, shcho avtentyfikatsiya ta `git fetch` pratsyuyut, vydalit staryy klyuch `Ed25519` u **GitHub → Settings → SSH and GPG keys**.
4. Lokalnyy fayl `~/.ssh/id_ed25519` na WSL **ne vydalyayte**, doky vin mozhe buty potribnyy dlya inshykh serveriv.

---

## 3. Chastyna B. Pravylo dvokh vkladok dlya suchasnykh serveriv (`Ubuntu 22.04/24.04/26.04`)

Dlya suchasnykh serveriv (krim boyovoho `Ubuntu 16.04`, yakyy za tsiyeyu skhemoyu zalyshayetsya povnistyu nedotorkanym):

1. **Vkladka 1 (strakhuvalna):** vidkryyte SSH-sesiyu na server i **ne zakryvayte yiyi** do zavershennya rotatsiyi.
2. **Vkladka 2 (lokalna WSL):** dodayte novyy publichnyy klyuch na server:
   ```bash
   ssh-copy-id -i ~/.ssh/id_ecdsa_p384.pub user@modern-server
   ```
3. **Vkladka 2:** perevirte vkhid suto za novym klyuchem:
   ```bash
   ssh -o IdentitiesOnly=yes -i ~/.ssh/id_ecdsa_p384 user@modern-server
   ```
4. Propyshit `IdentityFile ~/.ssh/id_ecdsa_p384` ta `IdentitiesOnly yes` u blotsi tsoho khosta v `~/.ssh/config`, perevirte `ssh user@modern-server`, i lyshe pislya tsoho u **Vkladtsi 1** vydalit ryadok staroho `ssh-ed25519` iz servernoho `~/.ssh/authorized_keys`.

---

## 4. Nastupnyy etap (`OpenSSH 10.6+`)

Koly `openssh-client` versiyi `10.6+` z'yavytsya u shtatnomu repozytoriyi Ubuntu `resolute-security` ta na tsilovykh serverakh, za tiyeyu samoyu protseduroyu dvokh klyuchiv mozhna bude pereyty z promizhnoho `ECDSA P-384` na postkvantovi klyuchi `ssh-mldsa44-ed25519`.
