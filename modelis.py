"""modelis.py - ielasa tirs.csv, sadala datus laika secībā treniņa un testa daļā, apmāca vienu
scikit-learn modeli un salīdzina tā precizitāti ar bāzes līniju."""

import pandas as pd
from sklearn.tree import DecisionTreeClassifier
from sklearn.metrics import accuracy_score, confusion_matrix

dati = pd.read_csv("tirs.csv").sort_values("laiks")

# Pārbaude: cik bieži atteice sakrīt ar noteikumu "ping_ms > 300"? Ja gandrīz vienmēr, tad
# "atteice" šajos datos būtībā nozīmē tīkla aizkaves lēcienu.
sakrit = ((dati["ping_ms"] > 300) == (dati["atteice"] == 1)).mean()
print(f"Atteice sakrīt ar 'ping_ms > 300' {sakrit:.1%} rindu")

# ping_ms NEIEKĻAUJAM pazīmēs, jo atteice pēc tā ir nosaukta; ar to modelis tikai atkārtotu noteikumu,
# nevis prognozētu. laiks ir tikai kārtošanai, nevis pazīme.
y = dati["atteice"]
X = dati.drop(columns=["atteice", "ping_ms", "laiks"])

# Dati ir mērījumu laika rinda, tāpēc dalām pēc laika: pirmie 75 % (agrākie) treniņam, pēdējie 25 %
# testam. Tā modelis tiek pārbaudīts uz "nākotnes" datiem, kādus tas redzētu arī reālā darbā.
robeza = int(len(dati) * 0.75)
X_tren, X_tests = X.iloc[:robeza], X.iloc[robeza:]
y_tren, y_tests = y.iloc[:robeza], y.iloc[robeza:]

modelis = DecisionTreeClassifier(max_depth=4, random_state=42)
modelis.fit(X_tren, y_tren)
prognoze = modelis.predict(X_tests)
modela_precizitate = accuracy_score(y_tests, prognoze)

# Bāzes līnija: vienmēr nosaucam biežāko atbildi no TRENIŅA daļas un izrēķinām, cik tā būtu pareiza testā.
biezakais = y_tren.mode()[0]
bazes_linija = (y_tests == biezakais).mean()

print(f"Treniņa rindas: {len(X_tren)}, testa rindas: {len(X_tests)}")
print(f"Atteices treniņā: {int(y_tren.sum())}, testā: {int(y_tests.sum())}")
print(f"Bāzes līnija (vienmēr '{biezakais}'): {bazes_linija:.3f}   |   Modeļa precizitāte: {modela_precizitate:.3f}")
if modela_precizitate > bazes_linija:
    print("Modelis pārspēj bāzes līniju par", round(modela_precizitate - bazes_linija, 4))
else:
    print("Modelis NEPĀRSPĒJ bāzes līniju - tas ir derīgs rezultāts, bet modelis nedod pievienoto vērtību.")

# 1 = atteice ir pozitīvā klase.
tn, fp, fn, tp = confusion_matrix(y_tests, prognoze).ravel()
print(f"Pareizi atpazītas atteices: {tp} no {tp + fn}")
print(f"Viltus trauksmes (prognoze 'atteice', patiesībā nebija): {fp}")
print(f"Nepamanītas atteices (prognoze 'nav', patiesībā bija): {fn}")
print(f"Pareizi atpazīti normāli mērījumi: {tn}")

print("Pazīmju svarīgums:")
for nosaukums, svars in sorted(zip(X.columns, modelis.feature_importances_), key=lambda p: -p[1]):
    if svars > 0:
        print(f"  {nosaukums}: {svars:.3f}")
