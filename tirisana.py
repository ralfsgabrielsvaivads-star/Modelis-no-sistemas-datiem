"""tirisana.py - ielasa neapstrādāto failu dati/system_working_performance_dataset.csv,
sakārto to un saglabā rezultātu failā tirs.csv. Oriģinālais fails netiek mainīts."""

import pandas as pd

AVOTS = "dati/system_working_performance_dataset.csv"
REZULTATS = "tirs.csv"

dati = pd.read_csv(AVOTS)
sakuma_rindas = len(dati)
print("Rindu skaits pirms tīrīšanas:", sakuma_rindas)
trukst = dati.isna().sum()
print("Kolonnas ar trūkstošām vērtībām:")
print(trukst[trukst > 0])

# 1. solis: labojam kolonnu nosaukumu drukas kļūdas (availabale, right, recive, set), jo ar kļūdainiem
#    nosaukumiem būtu viegli sajaukt, kas ir kas, un "disk_right" patiesībā ir diska ierakstīšana (write).
dati = dati.rename(columns={
    "memory_availabale_gb": "memory_available",
    "disk_right_md": "disk_write_mb",
    "network_set_mb": "network_sent_mb",
    "network_recive_mb": "network_recv_mb",
    "failure": "atteice",
})

# 2. solis: timestamp ir teksts, tāpēc to pārvēršam par datumu un laiku, lai mērījumus varētu sakārtot
#    hronoloģiski (tie ir ik pēc dažām sekundēm) un lai varētu izvilkt diennakts stundu.
dati["laiks"] = pd.to_datetime(dati["timestamp"], errors="coerce")
dati = dati.drop(columns=["timestamp"])
dati = dati.dropna(subset=["laiks"]).sort_values("laiks")
dati["stunda"] = dati["laiks"].dt.hour

# 3. solis: pārbaudām pilnīgi vienādas rindas, jo atkārtoti mērījumi varētu nonākt gan treniņa, gan testa
#    daļā; šajos datos dublikātu nebija, bet pārbaude maksā tikai vienu rindu.
dublikati = dati.duplicated().sum()
print("Atrasti dublikāti:", dublikati)
dati = dati.drop_duplicates()

# 4. solis: izmetam rindas, kurām trūkst ping_ms (104 no 11 800), jo ping ir tieši tas rādītājs, pēc
#    kura atteice šajos datos tiek noteikta, un izdomāta vērtība varētu izkropļot rezultātu.
dati = dati.dropna(subset=["ping_ms"])

# 5. solis: laiku saglabājam kā tekstu, jo CSV failā datums tāpat ir teksts, un modelis.py to atkal
#    ielasīs un izmantos tikai rindu sakārtošanai laikā.
dati["laiks"] = dati["laiks"].dt.strftime("%Y-%m-%d %H:%M:%S")

dati.to_csv(REZULTATS, index=False)
print("Rindu skaits pēc tīrīšanas:", len(dati))
print("Izmesto rindu skaits:", sakuma_rindas - len(dati))
print("Atteices gadījumu skaits:", int(dati["atteice"].sum()))
print("Saglabāts failā:", REZULTATS)
