# Versteckte Stromverbraucher im Haus finden

[English version](README.md)

Manche Geräte brauchen Tag und Nacht Strom, auch wenn Sie schlafen. In 74 gemessenen deutschen Häusern war das rund ein Drittel des gesamten Stroms. Mit Ihrem Zähler finden Sie diese Geräte, kostenlos und bevor Sie Geld für Solarmodule oder einen Generator ausgeben.

**[Seite öffnen, zwei Zählerstände eintragen, Watt und Euro sehen](https://artemsemdev.github.io/magnet-engine/Cheap-Energy/1-Hidden-Power-Use/?lang=de)**. Sie läuft auf dem Handy, auf Deutsch und Englisch, und sendet nichts. Lieber auf Papier? [Blatt ausdrucken](sheet/sheet-de.pdf), zwei Seiten.

![Die Hälfte von 74 gemessenen deutschen Häusern braucht in einer ruhigen Nacht 121 bis 203 W, das mittlere 161 W](images/homes-de.svg)

| Weniger, Tag und Nacht | Im Jahr | Bei 0,33 Euro pro kWh |
|---:|---:|---:|
| 10 W | 88 kWh | 29 Euro |
| 40 W, vom mittleren Haus zum besten Viertel | 351 kWh | 116 Euro |
| 60 W | 526 kWh | 174 Euro |

## Schritt 1: drei ruhige Nächte messen

| Zahlen und Drehscheibe | Digital, vor der PIN | Digital, nach der PIN |
|---|---|---|
| ![Alter Zähler mit Drehscheibe](images/meter-disc-de.svg) | ![Digitaler Zähler nur mit ganzen kWh](images/meter-digital-locked-de.svg) | ![Digitaler Zähler mit Watt](images/meter-digital-open-de.svg) |

Ihr Zähler zeigt nur ganze kWh? Lesen Sie zuerst den Hinweis unter der Liste.

1. Lassen Sie am Abend nichts Großes mehr laufen: Waschmaschine, Spülmaschine, Ladestation fürs Auto, Warmwasserboiler.
2. Schreiben Sie als Letztes vor dem Schlafengehen Zählerstand und Uhrzeit auf.
3. Schreiben Sie am Morgen beides wieder auf, bevor jemand etwas einschaltet. Bei elektrisch erwärmtem Wasser, zum Beispiel mit Durchlauferhitzer: auch bevor jemand warmes Wasser nimmt.
4. Zählerstand am Morgen minus Zählerstand am Abend sind die kWh der Nacht. **Watt = kWh x 1.000 / Stunden.** Beispiel: 1,2 kWh in 8 Stunden sind 150 W. 7 Stunden 45 Minuten sind 7,75 Stunden.

Messen Sie drei Nächte und nehmen Sie die **niedrigste**. Eine einzelne Nacht ist oft zu hoch.

- **Ihr Zähler zeigt nur ganze kWh?** Dafür ist eine Nacht zu kurz. Fragen Sie Ihren Messstellenbetreiber (die Firma, die Ihren Zähler betreibt, meist der örtliche Netzbetreiber; der Name steht auf der Stromrechnung) nach der PIN, sie ist meist kostenlos. Oder lesen Sie den Zähler direkt vor und direkt nach einer Abwesenheit von mindestens zwei Tagen ab.
- **Ihr Zähler zeigt Watt, mit einem P davor?** Lesen Sie die Watt nachts ab, mehrmals innerhalb einer Stunde, und nehmen Sie den Wert in der Mitte: Bei 160, 165 und 230 W sind das 165 W. Der Zähler kennt auch die Vergangenheit: Der niedrigste Tag Ihres letzten Urlaubs zeigt die Grundlast. [So finden Sie ihn](technical.de.md#ihr-zähler).
- **Sie haben Solarmodule ohne Speicher?** Lesen Sie morgens ab, bevor es hell wird. Nehmen Sie den Wert 1.8.0 (Bezug), nicht 2.8.0 (Einspeisung).
- **Sie haben einen Batteriespeicher?** Dann steht der Zähler nachts still. Lesen Sie den Verbrauch des Hauses in der App des Speichers ab.

## Schritt 2: die Geräte finden

- **Mit einem Strommessgerät** zwischen Steckdose und Gerät. Die Verbraucherzentralen verleihen solche Messgeräte, oft kostenlos. Messen Sie Kühl- und Gefrierschrank mehrere Tage lang.
- **Mit der Watt-Anzeige am Zähler:** ablesen, einen Stecker ziehen, ein paar Sekunden warten, wieder ablesen.
- **Es fehlt noch etwas?** Lesen Sie zuerst, [was eingeschaltet bleiben muss](#was-eingeschaltet-bleiben-muss). Schalten Sie dann einen Sicherungsautomaten nach dem anderen aus und beobachten Sie die Watt am Zähler. Häufig versteckt: Heizungspumpe, Lüftung, Klingel, Garagentor, Antennenverstärker.

Tragen Sie alles auf der [Seite](https://artemsemdev.github.io/magnet-engine/Cheap-Energy/1-Hidden-Power-Use/?lang=de) oder auf dem [Blatt](sheet/sheet-de.pdf) ein. Dort sehen Sie, wie viele Watt noch versteckt sind.

## Schritt 3: ändern, was sich lohnt

| Was Sie finden | Was tun? | Was es bringt |
|---|---|---|
| Fernseher, Receiver, Konsole mit mehreren Watt im Standby | Steckdosenleiste mit Schalter | 10 W, 20 Stunden am Tag: 24 Euro im Jahr |
| Alte Heizungspumpe, über 200 kWh im Jahr | neue Pumpe, 300 bis 400 Euro mit Einbau. In einer Mietwohnung den Vermieter fragen | ab 300 kWh im Jahr: macht sich nach etwa 4 Jahren bezahlt |
| Zirkulationspumpe für Warmwasser, die Tag und Nacht läuft | Zeitschaltuhr. Fragen Sie Ihren Installateur nach den Zeiten, wegen der Hygiene des Wassers | hängt von der Pumpe ab: 30 W kosten im ganzen Jahr 87 Euro |
| Kühl- oder Gefrierschrank, der noch läuft | behalten. 7 °C und minus 18 °C reichen aus | ein neuer lohnt sich erst über 460 kWh im Jahr (Kühlschrank), 560 (Kühl-Gefrier-Kombination), 570 (Gefrierschrank) |
| Router und WLAN | WLAN nachts im Menü abschalten, wenn es niemand braucht | selbst messen |

Messen Sie danach noch einmal drei Nächte. Das ist der Beweis.

## Was eingeschaltet bleiben muss

- Medizinische Geräte, Alarmanlagen, Pumpen gegen Überflutung, Frostschutz.
- Lüftung: erst fragen, sie schützt das Haus vielleicht vor Schimmel. Am Router hängen vielleicht Telefon, Notruf 112 und Hausnotruf.
- Bevor Sie einen Sicherungsautomaten ausschalten: Computer herunterfahren. Den Gefrierschrank nach ein paar Minuten wieder einschalten. Alte Schraubsicherungen nicht herausdrehen.
- Öffnen Sie niemals den Zähler oder etwas mit einer Plombe. Arbeiten an der Hausinstallation macht eine Elektrofachkraft.

## Wie sicher sind die Zahlen?

| | |
|---|---|
| Nachtverbrauch von 74 Häusern | **Gemessen** in einem Feldtest im Jahr 2010, für dieses Projekt ausgewertet. Alle liegen in einer Region, Wohnungen sind nicht dabei |
| Euro und Jahre, bis sich etwas bezahlt macht | Berechnet. Es zählen Ihr eigener Preis und Ihre eigenen Watt |
| Seite und Skript | Gegeneinander und mit Rechnungen von Hand geprüft |
| Ein Haus, vorher und nachher mit dieser Anleitung gemessen | **Noch keines.** [Schicken Sie uns Ihres](https://github.com/artemsemdev/magnet-engine/issues/new?template=measured-house.yml) |

**Sie wollen mehr wissen?** [Technische Details](technical.de.md): PIN eingeben, Zähler automatisch auslesen, Genauigkeit, das Skript, was ein Watt mit Solarmodulen wert ist, alle Quellen.
