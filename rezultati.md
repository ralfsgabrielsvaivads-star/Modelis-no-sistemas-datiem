# Rezultāti un interpretācija

## 1. Kas ir šie dati un no kurienes tie nāk?
Dati ir datora veiktspējas mērījumi: CPU noslodze, atmiņas lietojums, diska lasīšana un rakstīšana, tīkla
trafiks, ping (tīkla aizkave), akumulatora uzlādes līmenis, procesu skaits un kolonna `failure` (0/1).
Kopā 11 800 rindu, mērījums ik pēc dažām sekundēm no 2026-08-02 06:03 līdz 2026-08-03 02:38 (~20 stundas).
Fails ir ņemts no GitHub repozitorija `sahebkumar-ai/Predicting-Enterprise-Server-Failure` (sīkāk
`dati/AVOTS.txt`). Kolonna ar akumulatoru liecina, ka mērījumi, visticamāk, ņemti no portatīvā datora, nevis
no īsta servera; repozitorijs to neprecizē, un licence nav norādīta.

## 2. Kas ar datiem bija nepareizi un ko es izdarīju?
- **Trūkstošas vērtības:** `ping_ms` trūka 104 vērtību (~0,9 %). Šīs rindas izmetu, jo ping ir tieši tas
  rādītājs, pēc kura atteice šajos datos tiek noteikta, un izdomāta vērtība varētu izkropļot rezultātu.
- **Nepareizs datu tips:** `timestamp` bija teksts. Pārvērtu par datumu un laiku, sakārtoju mērījumus laika
  secībā un izvilku diennakts stundu.
- **Kļūdaini kolonnu nosaukumi:** `availabale`, `right`, `recive`, `set`. Pārdēvēju tos (piem. `disk_right_md` ->
  `disk_write_mb`; pieņēmu, ka `md` ir drukas kļūda un domāts `mb`). Atmiņas kolonnas nosaukumā bija `gb`,
  bet vērtības (~450 000) uz GB neizskatās, tāpēc mērvienību neminu un kolonnu nosaucu `memory_available`.
- **Dublikāti:** pārbaudīju, atrasti 0.
- Rindas: **11 800 -> 11 696**.
- Svarīgs atklājums: `failure` sakrīt ar noteikumu `ping_ms > 300` 99,8 % rindu. Tātad "atteice" šajos datos
  būtībā ir tīkla aizkaves lēciens, nevis iekārtas sabrukums.

## 3. Ko modelis prognozē un cik labi?
Modelis (lēmumu koks, max_depth=4) mēģina prognozēt, vai mērījumā ir atteice (aizkaves lēciens), pēc
CPU, atmiņas, diska, tīkla trafika, akumulatora, procesu skaita un diennakts stundas. `ping_ms` pazīmēs
neiekļāvu, jo atteice pēc tā ir noteikta, un modelis tad tikai atkārtotu noteikumu. Dati sadalīti laika secībā:
pirmie 75 % (8772 rindas) treniņam, pēdējie 25 % (2924 rindas) testam.

| | Precizitāte |
|---|---|
| Bāzes līnija (vienmēr "nav atteices") | **0,986** |
| Modelis | **0,988** |

Modelis bāzes līniju pārspēj tikai par 0,002 (aptuveni 6 rindas no 2924), tātad precizitātes ziņā ieguvums ir
niecīgs. Skaitlis maldina, jo atteices ir reti (~1,6 %). Svarīgāk ir, ko modelis atrada: no 40 atteicēm testā
tas pareizi atpazina 7 (17,5 %) ar 1 viltus trauksmi, bet 33 palaida garām.

## 4. Ko es darītu ar prognozi reālā sistēmā?
Ja prognoze ir "atteice", uzraudzības sistēma automātiski palaistu tīkla diagnostiku (piem., papildu ping
mērījumus uz vairākiem mērķiem) un nosūtītu tehniķim paziņojumu ar brīdinājumu. Tā kā modelis
nekļūdās ar viltus trauksmēm (testā tikai 1), šāda automātiska diagnostika būtu lēta, bet tā noķertu tikai
~17 % gadījumu, tāpēc tā var būt tikai papildu signāls.

## 5. Kas notiek, ja modelis kļūdās?
- **Nepamatota trauksme:** tiek veikta lieka diagnostika vai tehniķis tiek traucēts bez iemesla.
  Maksā pāris minūtes un nedaudz tīkla slodzes; testā tā notika 1 reizi no 2924.
- **Nepamanīta problēma:** aizkaves lēciens netiek pamanīts, un lietotāji izjūt lēnu savienojumu vai pārtraukumus.
  Testā tā notika 33 reizes no 40 atteicēm (83 %).
- **Kurš sliktāks:** nepamanīta problēma, jo to nekas neizrāda un tā skar lietotājus, kamēr lieka diagnostika
  maksā tikai mazliet laika. Tāpēc modelis nedrīkst būt vienīgā aizsardzība.

## 6. Ko ar šo modeli NEDRĪKST darīt
Nedrīkst izmantot to, lai izslēgtu vai samazinātu tiešo ping uzraudzību. Atteice šajos datos ir noteikta
tieši pēc ping, tāpēc ping mērījums ir precīzāks par modeli, kas palaiž garām 83 % atteicēju. Turklāt dati ir ~20 stundu garumā no vienas ierīces, tāpēc tos nevar attiecināt uz citiem
serveriem vai tīkliem.

## Pašvērtējums
Izdevās izveidot pilnu ķēdi un atklāt, ka "atteice" šajos datos ir tikai ping lēciens, un sadalīt datus laika
secībā, lai tests līdzinātos reālai lietošanai. Neizdevās panākt modeli, kas atrastu lielāko daļu atteicēju
(tikai 7 no 40) bez ping, un neizdevās atrast datus no īsta servera. Nākamreiz vispirms izpētītu, kā ir
definēta mērķa kolonna, un izmantotu datus no ilgāka laika posma.
