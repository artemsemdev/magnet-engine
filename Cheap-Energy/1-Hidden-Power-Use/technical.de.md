# Technische Details

[English version](technical.md) | [Zurück zur Anleitung](README.de.md)

[Ihr Zähler](#ihr-zähler) | [Automatisch auslesen](#den-zähler-automatisch-auslesen) | [Das Skript](#das-skript) | [Genauigkeit](#wie-genau-ist-das) | [Mit Solarmodulen](#was-ein-watt-mit-solarmodulen-wert-ist) | [Neue Geräte](#wann-lohnt-sich-ein-neues-gerät) | [Quellen](#quellen)

## Ihr Zähler

| Zähler | Was er zeigt | Fehler einer Nacht mit 8 Stunden | Bester Weg |
|---|---|---:|---|
| Alt, mit Drehscheibe | kWh mit einer Nachkommastelle | bis 12,5 W | zwei Ablesungen, oder die Zeit einer Umdrehung messen |
| Digital, ohne PIN | ganze kWh | bis 125 W | PIN besorgen, oder zwei Tage Abwesenheit: bis 21 W |
| Digital, mit PIN | Watt (P), rückstellbarer Wert (E) mit einer Nachkommastelle | bis 12,5 W mit E | E am Abend auf null setzen |
| Smart Meter mit Gateway | dasselbe, dazu Werte in einem Portal oder einer App | hängt vom Portal ab | die Werte alle 15 Minuten nutzen |

Darum versagt der übliche Rat "abends und morgens ablesen" bei vielen neuen Zählern: Sie zeigen ganze kWh, und ein ruhiges Haus braucht 5 bis 10 Stunden für eine kWh. Digitale Zähler ersetzen die alten schrittweise bis 2032 in allen Haushalten.

**Die Zeit einer Umdrehung messen.** Watt = 3.600.000 / (Umdrehungen pro kWh x Sekunden für eine Umdrehung). Bei 75 Umdrehungen pro kWh sind das 48.000 / Sekunden. Eine Umdrehung in 300 s bedeutet 160 W. Die Zahl der Umdrehungen steht auf dem Zähler.

**Digitaler Zähler, Taschenlampe.** Leuchten Sie auf den Lichtsensor. Kurz heißt unter 2 s, lang heißt über 5 s. Manche Zähler haben eine Taste mit derselben Wirkung. Die Menüs unterscheiden sich etwas, nehmen Sie deshalb die Anleitung Ihres Zählers.

| Aufgabe | So geht es |
|---|---|
| PIN eingeben | zweimal kurz leuchten, "PIn" erscheint. So oft kurz leuchten, bis die erste Ziffer stimmt, 3 s warten, nächste Ziffer. Falsche Eingaben sperren den Zähler nicht |
| Watt sehen | P, die Leistung des ganzen Hauses. Ein Minus heißt, dass Sie einspeisen |
| Eine Nacht zählen | so oft kurz leuchten, bis E mit CLr erscheint, dann lang leuchten und noch einmal lang leuchten: E ist null. Am Morgen ablesen. Bei einem Zweirichtungszähler wird auch der rückstellbare Wert der Einspeisung gelöscht, nicht der Zählerstand für die Abrechnung |
| Nicht löschen | HIS: die Tageswerte der letzten zwei Jahre |
| Alte Tage sehen | 1 d, 7 d, 30 d, 365 d. Suchen Sie den niedrigsten Tag Ihres letzten Urlaubs: kWh x 1.000 / 24 ist die Grundlast, auf etwa 4 W genau. Nicht mit Solarmodulen |
| Alle Werte an einen Lesekopf senden | InF, lang leuchten, "on" |

Nach der Eingabe der PIN kann jeder diese Werte lesen, der den Zähler sieht. Schalten Sie die PIN wieder ein, wenn der Zähler in einem gemeinsamen Flur hängt.

## Den Zähler automatisch auslesen

Ein Lesekopf sitzt auf der Infrarot-Schnittstelle vorn am digitalen Zähler und hält mit seinem eigenen Magneten. Er hört nur zu. Nichts wird geöffnet, kein Kabel berührt, eine Elektrofachkraft ist nicht nötig. Er kostet etwa 40 bis 80 Euro, SCHÄTZUNG nach einer Marktübersicht.

> [!IMPORTANT]
> Diesen Teil haben wir nicht mit einem echten Lesekopf getestet. Die Einstellungen stammen aus den unten verlinkten Unterlagen. Das Programm zum Mitschreiben wurde mit einem Programm getestet, das wie der Lesekopf antwortet.

1. PIN eingeben und InF auf "on" stellen. Sonst senden viele Zähler nur ganze kWh und keine Watt.
2. Einen Kopf für die Infrarot-Schnittstelle kaufen, mit WLAN und Tasmota, in dem die Schnittstelle für Stromzähler schon eingebaut ist. Das normale Tasmota enthält sie nicht.
3. In Tasmota "Tools", "Edit Script" öffnen, dies einfügen, "Script enable" ankreuzen und speichern. Es passt zu vielen deutschen Zählern, die SML mit 9600 Baud senden:

   ```text
   >D
   >B
   =>sensor53 r
   >M 1
   +1,3,s,16,9600,SML
   1,77070100010800ff@1000,Verbrauch,kWh,Total_in,4
   1,77070100020800ff@1000,Einspeisung,kWh,Total_out,4
   1,77070100100700ff@1,Leistung,W,Power_curr,0
   #
   ```

4. Keine Werte? Den Kopf um 180 Grad drehen, PIN und InF prüfen, dann Ihren Zähler in der Liste von Tasmota suchen.
5. Die Werte mit einem beliebigen Computer im selben Netz mitschreiben. Die Adresse steht in Ihrem Router:

   ```text
   python3 meter.py log http://192.168.1.50 -o before.csv
   ```

Der Lesekopf braucht kein Internet. Eine gedruckte Halterung machen wir nicht: Der Magnet hält den Kopf, und verlässliche Maße der Schnittstelle haben wir nicht gefunden.

Setzen Sie keinen Lesekopf auf einen fremden Zähler und kleben Sie nichts an. Der Zähler gehört dem Messstellenbetreiber. Ihre Lastkurve zeigt, wann Sie zu Hause sind, behalten Sie die Datei deshalb für sich.

## Das Skript

[tools/meter.py](tools/meter.py) braucht Python 3.8 oder neuer und sonst nichts. Es läuft ohne Internet.

| Befehl | Was er macht |
|---|---|
| `python3 meter.py base readings.csv` | niedrigste und mittlere Nacht, Kosten, Vergleich mit den 74 Häusern, durchschnittlicher Tag, Teile der Nacht |
| `python3 meter.py base readings.csv --picture day.svg` | dasselbe mit einem Bild des durchschnittlichen Tages |
| `python3 meter.py compare before.csv after.csv` | die Ersparnis, und ob sie größer ist als die Streuung der Nächte |
| `python3 meter.py devices devices.csv` | Liste der Änderungen, zuerst die, die sich am schnellsten bezahlt macht. Die Seite speichert eine solche Datei |
| `python3 meter.py log http://192.168.1.50` | schreibt die Werte eines Tasmota-Lesekopfs in eine Datei |

Mit `--price 0.29` rechnen Sie mit Ihrem eigenen Preis. Die Antworten sind auf Englisch. Die Datei braucht eine Spalte `time` und eine Spalte `kwh` oder `watt`. Deutsche Dateien mit Semikolon und Dezimalkomma gehen auch. Zum Ausprobieren: [sample-readings.csv](tools/sample-readings.csv) und [sample-devices.csv](tools/sample-devices.csv).

Mit Watt-Werten mindestens alle 90 Sekunden teilt das Skript die Nacht auf: was nie ausgeht, und was in einem Rhythmus schaltet, zum Beispiel ein Kühlschrank. Es nennt ein Gerät nur, wenn die Laufzeiten regelmäßig sind und die Teile zu dem passen, was der Zähler gezählt hat.

## Wie genau ist das?

**Was ist eine ruhige Nacht?** Bei den 74 Häusern: der Mittelwert von 1 bis 5 Uhr, und von allen Nächten des Jahres das niedrigste Zehntel. Eine gewöhnliche Nacht liegt höher, weil jemand wach ist oder eine Maschine läuft.

| 74 Häuser | 10 % darunter | 25 % darunter | Mitte | 25 % darüber | 10 % darüber |
|---|---:|---:|---:|---:|---:|
| Ruhige Nacht | 93 W | 121 W | 161 W | 203 W | 236 W |
| Gewöhnliche Nacht | 128 W | 162 W | 214 W | 273 W | 341 W |
| Ruhige Nacht das ganze Jahr, Anteil am Jahresverbrauch | 20 % | 25 % | 31 % | 39 % | 44 % |

**Wie viele Nächte?** Wir haben aus jedem Haus Nächte hintereinander gezogen und die niedrigste genommen. Verglichen mit der echten ruhigen Nacht war das Ergebnis zu hoch um:

| Nächte | Mittlerer Fall | Ein Fall von zehn, mehr als |
|---:|---:|---:|
| 1 | 29 % | 142 % |
| 3 | 14 % | 82 % |
| 7 | 6 % | 57 % |

Die Menschen in diesen Häusern kannten unsere drei Regeln nicht. Wenn nichts Großes läuft, wird das Ergebnis besser.

- **Die Daten sind von 2010.** Neuere Kühlschränke und Fernseher brauchen weniger, dafür sind mehr Geräte immer online. Neuere gemessene Werte haben wir nicht gefunden. Ein [Energieunternehmen](https://www.inexogy.com/blog/grundlast-versteckter-stromfresser/) nennt 300 bis 400 W für ein Haus, ohne Quelle.
- **Stimmt die Auswertung?** Sie ergibt die Zahlen, die in der Studie selbst stehen: 4,7 MWh im Mittel und etwa 52 W pro MWh am tiefsten Punkt des durchschnittlichen Tages.
- **Strommessgeräte:** Manche können unter 2 W nicht messen. Die Stiftung Warentest prüft das.

Zum Nachrechnen: [measured_homes.py](calculations/measured_homes.py), Ergebnis in [measured_homes.json](calculations/measured_homes.json).

## Was ein Watt mit Solarmodulen wert ist

Solarmodule versorgen schon einen Teil der Geräte, die immer laufen. Ein gespartes Watt bringt deshalb etwas weniger. Haus mit 3.500 kWh im Jahr, 0,33 Euro pro kWh, Stunde für Stunde über 20 Jahre an 14 Wetterstationen simuliert:

| Haus | 10 W weniger | 30 W weniger | 60 W weniger |
|---|---:|---:|---:|
| Ohne Module | 29 Euro | 87 Euro | 174 Euro |
| 1 kWp ohne Speicher | 26 Euro | 79 Euro | 157 Euro |
| 2 kWp ohne Speicher | 24 Euro | 71 Euro | 141 Euro |
| 2 kWp, Speicher 2,7 kWh | 25 Euro | 75 Euro | 149 Euro |
| 4 kWp, Speicher 5 kWh | 20 Euro | 58 Euro | 112 Euro |

Zum Vergleich: 58 W weniger bringen dem Haus im Jahr so viel, etwa 506 kWh, wie unser [Wassergenerator](../../Magnetic-Generator/README.md), dessen Teile etwa 2.000 Euro kosten. Darum kommt diese Anleitung zuerst. Rechnung: [value_of_a_watt.py](calculations/value_of_a_watt.py).

## Wann lohnt sich ein neues Gerät?

**Heizungspumpe.** Alter Verbrauch = Watt auf dem Typenschild x Stunden. Im Mittel sind es etwa 5.000 Stunden im Jahr oder 14 am Tag. Eine neue Pumpe braucht etwa 40 kWh. Bei 0,33 Euro pro kWh und 350 Euro mit Einbau:

| Alte Pumpe | Ersparnis im Jahr | Macht sich bezahlt nach |
|---:|---:|---:|
| 200 kWh (40 W) | 53 Euro | 6,6 Jahren |
| 300 kWh (60 W) | 86 Euro | 4,1 Jahren |
| 400 kWh (80 W) | 119 Euro | 2,9 Jahren |
| 600 kWh (120 W) | 185 Euro | 1,9 Jahren |

Stellen Sie zuerst an der vorhandenen Pumpe eine niedrigere Stufe ein und schalten Sie sie im Sommer aus. Das kostet nichts. Der Staat zahlt 15 % dazu, wenn auch der hydraulische Abgleich gemacht wird. Prüfen Sie die Regeln vor der Bestellung.

**Kühl- und Gefrierschrank.** Das Umweltbundesamt hat Behalten und Ersetzen über 10 Jahre verglichen:

| Gerät, das noch läuft | Ein neues spart Geld über | Ein neues hilft dem Klima über |
|---|---:|---:|
| Kühlschrank | 460 kWh im Jahr | 240 kWh im Jahr |
| Kühl-Gefrier-Kombination | 560 kWh im Jahr | 340 kWh im Jahr |
| Gefrierschrank | 570 kWh im Jahr | 430 kWh im Jahr |

**Standby.** In der EU dürfen Geräte, die seit 2013 verkauft werden, im Standby 0,5 W brauchen, mit Anzeige 1 W, seit Mai 2025 mit Anzeige 0,8 W. Geräte, die auf das Netzwerk warten, dürfen mehr brauchen. Braucht ein Gerät mehrere Watt, dann ist es alt, oder es ist online.

**Auch der Preis zählt.** Haushalte zahlten Anfang 2026 im Mittel etwa 37 Cent pro kWh, neue Kunden etwa 23. Ein neuer Vertrag kann mehr bringen als alle Änderungen in dieser Anleitung.

## Prüfungen

- [test_meter.py](tools/test_meter.py): 31 Prüfungen, mit Rechnungen von Hand, einem erfundenen Haus mit bekannten Geräten, fehlenden Werten, deutschen Dateien und dem Mitschreiben.
- [test_page.py](tools/test_page.py): 80 Prüfungen. Seite und Skript kommen zum selben Ergebnis, beide Sprachen sind vollständig, vier Fenstergrößen, keine Anfrage ins Internet.
- Bei drei der gemessenen Häuser ergab das Skript dieselben Nächte wie eine unabhängige Rechnung. Dieser Test zeigte auch, dass eine frühere Fassung Geräte nannte, die es nicht gab. Das haben wir korrigiert.
- Offen: Kein echter Lesekopf wurde getestet und noch kein Haus vorher und nachher gemessen. [Schicken Sie uns Ihre Messung](https://github.com/artemsemdev/magnet-engine/issues/new?template=measured-house.yml).

## Quellen

Alle Seiten wurden im Dezember 2026 geöffnet.

- **74 Häuser:** Tjaden, Bergner, Weniger, Quaschning: Repräsentative elektrische Lastprofile für Wohngebäude in Deutschland, [HTW Berlin](https://solar.htw-berlin.de/elektrische-lastprofile-fuer-wohngebaeude/), CC BY-NC 4.0. Gemessen vom IZES
- **Zähler:** [Verbraucherzentrale](https://www.verbraucherzentrale.de/wissen/energie/vertraege-und-anbieterwechsel/stromzaehler-analog-und-digital-vernetzt-und-intelligent-38447), Anleitungen von [Stromnetz Berlin](https://www.stromnetz.berlin/files/globalassets/dokumente/zahler/bedienungsanleitung_moderne_messeinrichtungen_emh_iskra.pdf), [DZG](https://cdn-matterhorn.swk.de/assets/download/DZG_DVS76_DWS76_Handbuch.pdf) und [einem Netzbetreiber mit kostenloser PIN](https://assets.ctfassets.net/xytfb1vrn7of/5wq7XgMdnqWKWcEKgQ0sA0/177bed3e451fbbd36f63cc9b89d38d45/moderne-messeinrichtung-bedienungsanleitung.pdf), PIN auch bei [Utopia](https://utopia.de/ratgeber/versteckte-funktion-am-stromzaehler-so-kannst-du-sie-per-pin-freischalten)
- **Lesekopf:** [Tasmota, Schnittstelle für Stromzähler](https://tasmota.github.io/docs/Smart-Meter-Interface), [Tasmota, Befehle](https://tasmota.github.io/docs/Commands), [Beispiel von evcc](https://docs.evcc.io/en/meters/tasmota-sml-ir-reader-for-smartmeters-e-g-hichi), [raspberry.tips](https://raspberry.tips/?p=9749)
- **Strommessgeräte:** [kostenlose Ausleihe in Hamburg](https://www.vzhh.de/themen/bauen-immobilien-energie/energieberatung-hamburger-energielotsen/beratung-energiesparen-stromfresser-finden-geld-sparen), [Stiftung Warentest](https://www.test.de/Strommessgeraete-im-Test-1781202-0/)
- **Heizungspumpe:** [Umweltbundesamt](https://www.umweltbundesamt.de/umwelttipps-fuer-den-alltag/elektrogeraete/heizungsumwaelzpumpe), [co2online](https://www.co2online.de/modernisieren-und-bauen/heizungspumpe/heizungspumpe-tauschen/). Warmwasser: [co2online](https://www.co2online.de/energie-sparen/wasser-sparen/warmwasserbereitung/zirkulationspumpe-warmwasser/)
- **Kühl- und Gefrierschrank:** [Umweltbundesamt](https://www.umweltbundesamt.de/umwelttipps-fuer-den-alltag/kuehlschrank-kleinen-tipps-unnoetigen), [Verbraucherzentrale](https://www.verbraucherzentrale.de/wohnen/kuehlen-und-gefrieren-10573)
- **Regeln für Standby:** [Europäische Kommission](https://energy-efficient-products.ec.europa.eu/product-list/standby-networked-standby-and-mode_en)
- **Preis:** [co2online](https://www.co2online.de/energie-sparen/strom-sparen/strom-sparen-stromspartipps/stromverbrauch-berechnen/)
