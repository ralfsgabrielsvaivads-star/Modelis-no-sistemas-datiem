# Modelis no sistēmas datiem: datora veiktspējas mērījumi

Patstāvīgais darbs: ceļš no neapstrādātiem datiem līdz modelim un secinājumiem.

## Par ko ir šis projekts
Projekts izmanto 11 800 datora veiktspējas mērījumu (CPU, atmiņa, disks, tīkls, ping, procesu skaits), kas
reģistrēti aptuveni 20 stundu laikā. Skripts `tirisana.py` sakārto datus un saglabā `tirs.csv`. Skripts
`modelis.py` apmāca lēmumu koku, kas mēģina prognozēt, vai mērījumā ir **atteice**, un salīdzina rezultātu
ar bāzes līniju (vienmēr nosaukt biežāko atbildi). Secinājumi ir failā `rezultati.md`.

## Kā palaist
1. Instalē bibliotēkas: `pip install pandas scikit-learn`
2. Palaid tīrīšanu: `python tirisana.py` (izveido `tirs.csv`)
3. Palaid modeli: `python modelis.py`

Abi skripti jāpalaiž repozitorija galvenajā mapē, lai tie atrastu `dati/` mapi.

## Vajadzīgās Python bibliotēkas
- pandas
- scikit-learn

## Struktūra
```
dati/system_working_performance_dataset.csv   neapstrādātie dati (nemainīti)
dati/AVOTS.txt                                avots, datums, licence
tirisana.py                                   datu tīrīšana -> tirs.csv
modelis.py                                    modelis un bāzes līnija
tirs.csv                                      sakārtotie dati
rezultati.md                                  interpretācija un lēmums
README.md                                     vispārēja informācija
```
