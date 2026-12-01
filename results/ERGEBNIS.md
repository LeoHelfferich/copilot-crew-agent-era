# Ergebnis: Wenn der Agent ins Team kommt (Pilot, Stand 23.11.2026, Update Zusatzlauf 2 am Abend)

Erweiterung von „When Copilot Joins the Crew“ (Asgari, Nayak, Jacobs, [SSRN 7679979](https://papers.ssrn.com/sol3/papers.cfm?abstract_id=7679979)) auf 2025/26.
Code, Präregistrierung, Funnel, Ergebnisse und Grafiken liegen in diesem Repository.

## Befund in einem Satz
In 2.094 etablierten Open-Source-Teams ändert sich die Zahl gemergter PRs in den ersten sechs Monaten nach dem ersten Agenten-Commit nicht messbar (+1,0 %, 95 %-KI −5,0 % bis +8,1 %). Der Einbruch von 7 bis 11 %, den die Copilot-Studie für 2021/22 fand, liegt außerhalb dieses Intervalls.

## Zahlen (Vergleich mit Teams, die später anfangen; 999 Bootstrap-Ziehungen, Cluster = Repo)
- Ganzes Team, Monate 0 bis 5: +1,0 % [−5,0; +8,1]. Ohne den Einführungsmonat (1 bis 5): −0,1 % [−6,7; +8,1].
- Vortest (Placebo, Monate −12 bis −7): +1,1 % [−2,9; +5,2]. Die Kurven laufen vor dem Start parallel.
- Kollegen ohne den ersten Nutzer: −0,8 % [−7,5; +8,2]. Die Kollegen werden nicht langsamer.
- Aktive Entwickler pro Monat: +1,6 % [−2,3; +5,6]. Reverts: +7,3 % [−10,2; +34,8], zu unsicher für eine Aussage.
- Viel Review vor dem Start (über Median 2,08 Reviews pro gemergtem PR): +3,3 % [−2,7; +10,8]. Wenig Review: −1,5 % [−8,2; +6,1]. Unterschied nicht signifikant (log 0,05 [−0,04; +0,15]).
- Erster Nutzer ist Kern-Entwickler (n = 895): +1,8 %; Randmitglied (n = 1.198): +0,4 %. Kein Unterschied.
- Kanal: Coding-Agent-Trailer (Claude 396, Cursor 36, Aider 7; n = 439) +4,9 % [−3,4; +15,0]. Copilot-Co-Author-Trailer (n = 1.655) −0,6 % [−6,3; +6,9].
- Ausbreitung: In 54 % der Teams nutzt ein zweiter Entwickler (mit eigener PR-Historie) innerhalb von 6 Monaten ebenfalls einen Agenten, nach 12 Monaten in 71 %, im Median nach 3 Monaten. Nur beschreibend.
- Längerer Zeitraum (Monate 0 bis 11): +10,5 % [−0,1; +25,9], aber die Vergleichsgruppe schrumpft hier auf etwa 28 Teams im Monat 11. Die größere Zufallsstichprobe (Update unten, etwa 800 Vergleichsteams im Monat 11) ergibt +9,1 % [−4,4; +15,5] und schließt den Einbruch von −22 % nach einem Jahr aus. Ein Produktivitätsgewinn folgt daraus nicht.

## Zweiter Befund: die Selektions-Illusion
Dieselben Teams, verglichen mit Teams, die nie einen Agenten-Marker hatten: +69,5 % [+52,2; +86,7]. Der Vortest scheitert aber deutlich (−28,8 %): Die späteren Nutzer wachsen schon ein Jahr vorher schneller. Mit allen Vergleichsteams gemischt: +35,7 % [+28,0; +44,0], Vortest −5,8 %.
Auch in einer Zufallsstichprobe ohne unser Such-Verfahren zeigt sich das. Neu (423 Nutzer aus 29.556 zufällig gezogenen aktiven Repos): naiver Vergleich +53,8 % [+30,6; +67,3] bei einem Vortest von −26,4 %, fairer Vergleich +7,8 % [−0,4; +12,7]. Vorher (134 Nutzer aus 10.000 Repos): naiv +43,0 % [+20,8; +62,4], Vortest −29,2 %, fair +4,1 % [−5,9; +12,5].
Wer KI-Teams mit Nicht-KI-Teams vergleicht, misst also vor allem, welche Teams ohnehin wachsen.

## Update Zusatzlauf 2: größere Zufallsstichprobe
Ziel war, die sauberste Variante (Nutzer und Vergleichsteams beide zufällig aus aktiven Repos gezogen, ohne unser Such-Verfahren) von 134 auf etwa 500 Teams zu bringen. Geklont wurden 19.743 weitere Zufalls-Repos, bis der Job hängen blieb (geplant 27.000; abgebrochen ist er an einer Stelle der zufällig gemischten Liste, die Auswahl ist also nicht verzerrt). Insgesamt 29.556 Repos, davon 423 Nutzer mit Start Feb. bis Sep. 2025, 2.762 später startende Vergleichsteams (im Monat 11 noch etwa 800) und 2.204 Teams ohne Marker.

| Zufallsstichprobe | neu (n = 423) | vorher (n = 134) |
|---|---|---|
| Team, Monate 0 bis 5 | +7,8 % [−0,4; +12,7] | +4,1 % [−5,9; +12,5] |
| Team, Monate 1 bis 5 | +4,5 % [−4,1; +10,2] | nicht berechnet |
| Team, Monate 0 bis 11 | +9,1 % [−4,4; +15,5] | +6,6 % [−6,6; +16,8] |
| Kollegen ohne ersten Nutzer, Monate 1 bis 5 | +3,6 % [−6,1; +9,4] | nicht berechnet |
| Kollegen, Monate 1 bis 11 | +7,6 % [−7,7; +14,7] | nicht berechnet |
| Vortest (Monate −12 bis −7) | −5,1 % [−11,6; +2,1] | −8,9 % [−21; +2] |
| Naiv gegen Teams ohne Marker | +53,8 % [+30,6; +67,3], Vortest −26,4 % | +43,0 %, Vortest −29,2 % |

Verlauf: Im Startmonat selbst +26 % (der Monat, in dem der Marker-Commit liegt, ist meist ein aktiver Monat), danach schnell zurück, Monate 4 bis 7 zwischen −2 und +2 %. Später steigt die Kurve, die Intervalle schließen aber 0 ein. Die Teams wachsen schon im Jahr davor etwas schneller (Monat −12: −12 %), das verzerrt längere Zeiträume nach oben.

Was sich geändert hat: Die Intervalle sind enger, und dieser Arm hat im Monat 11 noch etwa 800 Vergleichsteams statt 28. Damit ist auch der Einbruch nach einem Jahr (−22 % im Paper) ausgeschlossen. An der Schlussfolgerung ändert sich nichts. Kein Einbruch, auch nicht bei den Kollegen; einen Gewinn behaupten wir nicht, weil alle fairen Intervalle 0 einschließen. Die Headline bleibt der präregistrierte Vergleich (+1,0 % [−5,0; +8,1]), dessen Zahlen sich durch diesen Lauf nicht ändern.

Neon (Runde 4): „Die Schlussfolgerung bleibt.“ Erlaubte Formulierung: Die fairen Schätzungen schließen 0 ein und schließen den durchschnittlichen Rückgang von −7 bis −11 % sowie den Rückgang von −22 % im Monat 12 aus. Den Sprung im Startmonat als Timing-Effekt lesen, den leichten Vortest als Wachstums-Vorsprung der früheren Nutzer. Keine weiteren Läufe.

## Was neu ist gegenüber dem Paper
- Zeitraum 2025/26 mit Coding-Agenten statt Autocomplete 2021/22, Startzeitpunkt direkt aus Commit-Trailern statt per Klassifikator geschätzt.
- 2.094 Teams statt 556, mit flachem Vortest.
- Aufteilung in ersten Nutzer und Kollegen: Die Kollegen verlieren nichts. Den Mechanismus des Papers (Kollegen können den Nutzer schlechter einschätzen) finden wir in den ersten sechs Monaten nicht.
- Review-Dichte puffert nichts, weil es nichts zu puffern gibt.
- Methodischer Beitrag: Der naive Vergleich mit Nicht-Nutzern erzeugt +43 bis +70 % Scheingewinn.

## Grenzen
- Wichtigste Grenze (Neons Wahl): Wir sehen nur markierte Nutzung. Teams ohne Marker nutzen KI vermutlich trotzdem (Autocomplete, Chat). Gemessen ist der Zusatzeffekt sichtbarer Agenten-Nutzung, das zieht Effekte Richtung null.
- Nur öffentliche Open-Source-Repos mit PR-Workflow, Firmen-Teams können anders reagieren.
- 1.655 der 2.094 Teams starten mit einem Copilot-Co-Author-Trailer. Das sind oft übernommene Copilot-Vorschläge im Review oder Commits des Copilot-Agenten, also eher „KI im PR“ als „Kollege arbeitet mit Agent“. Beide Gruppen zeigen keinen Einbruch.
- Im präregistrierten Vergleich sind nur die ersten sechs Monate aussagekräftig. Für Monat 0 bis 11 stützen wir uns auf die Zufallsstichprobe, deren Nutzer schon vorher etwas schneller wachsen.
- Beobachtungsstudie: Der Startzeitpunkt ist selbst gewählt. Der flache Vortest spricht gegen Vorab-Unterschiede, beweist Kausalität aber nicht.
- Messung aus Git-Historie: PR-Nummern aus Merge- und Squash-Commits, Identitäten über E-Mail (pseudonymisiert), Aliase möglich. Fork-Prüfung nur für 530 Einheiten (10 Forks entfernt), der Rahmen schließt Forks aber weitgehend aus.
- Discovery nur bis Anfang Oktober 2025, weil GH Archive danach keine Commit-Texte mehr enthält.

## Neons Urteil (Gemini 4 Neon, 3 Runden)
1. Design: Primär nur menschliche Trailer-Kanäle, Bot-PRs getrennt; Ratio-Schätzer (Poisson-artig) statt log(1+y); Basis Mittel der Monate −6 bis −1; Kontrollen aus 2024; strengere Teamregeln; Mechanismus-Test ab Monat 1.
2. Auswertung: Headline ist der Vergleich mit später startenden Teams, Monate 0 bis 5. Die Selektions-Illusion prominent berichten. Gepoolt führen, Kanäle daneben. Ausbreitung nur beschreibend. Zusatzlauf für längeren Horizont.
3. Urteil: „Ja, stolz berichten“, als sauber gemessenes Null-Ergebnis für die ersten sechs Monate plus den methodischen Befund. Den erweiterten Kontrollpool (+9,3 %) verwirft Neon, weil er zwei unterschiedlich gezogene Stichproben mischt und nach dem Start stetig auseinanderläuft. Keinen Langfrist-Gewinn behaupten.

## Planänderungen (Details in `docs/CHANGELOG.md`)
- Gemeinsamer Stichprobenrahmen für Nutzer und Kontrollen (aktive Repos 2024), weil Kontrollen nur so ziehbar waren.
- Review-Dichte aus GH Archive 2024 statt aus der GitHub-Suche, weil die Suche ohne Token nur etwa 1 Repo pro Minute schaffte (Kontrolle auf 43 Repos: Spearman 0,48).
- Nach dem ersten Blick: Teams ohne Marker scheitern am Vortest, deshalb alle Kernvergleiche zusätzlich mit später startenden Teams (präregistriert als wichtigster Robustheitstest).
- Zusatzlauf auf Neons Wunsch: 10.000 zufällige aktive Repos geklont, für längeren Horizont und eine Replikation ohne Such-Selektion.

## Weiterer Lauf?
Erledigt: Die vorgeschlagene größere Zufallsstichprobe ist gelaufen (siehe Update, 423 statt 134 Teams). Wir empfehlen keinen weiteren Lauf (ebenso das Neon-Review, Runde 4). Die restlichen etwa 7.000 Klone würden weder den Startmonats-Sprung noch den Vortest klären, und im Monat 11 gibt es schon genug Vergleichsteams.

## Grafiken
`figures/fig1_event_study_nyt.png`, `figures/fig2_selection_illusion.png`, `figures/fig3_subgroups.png`.
