# One Braincell

[English](../README.md)

![One Braincell](one-braincell.jpg)

**Alle deine KIs teilen sich eine einzige Gehirnzelle.** Ein zweites Gehirn in einem Ordner: Claude Code, Codex, Antigravity und deine anderen KI-Tools nutzen dieselben Vorlieben, Entscheidungen und denselben Stand deiner Projekte. Was du einem Tool sagst, können die anderen in ihrem nächsten Chat nutzen.

Alles ist reiner Text auf deinem eigenen Computer. Du kannst alles darin öffnen, ändern oder löschen. Du musst kein Programm installieren und kein Konto anlegen. Du brauchst nur den Ordner `brain`.

Die Texte im Ordner sind auf Englisch, weil die KI sie liest. Du sprichst mit deinen Tools Deutsch, und sie antworten dir auf Deutsch.

## Wo es funktioniert

In jedem KI-Tool, das Dateien auf deinem Computer öffnen kann und einen Platz für deine eigenen Anweisungen hat: Claude Code (im Tab **Code** der Claude-Desktop-App oder im Terminal), Codex, Antigravity, Copilot, Cursor (heißt jetzt Grok Build), OpenCode und [etwa zwanzig weitere](../brain/SETUP.md#tools). Der normale Chat in der Claude-, ChatGPT- oder Gemini-App liest den Ordner nicht.

## Was du sagen kannst

Korrigiere ein Tool wie gewohnt. Korrekturen, die wieder gelten sollen, speichert es von selbst. Du kannst auch sagen:

- „Was weißt du über mich? Wo steht das?“ Listet auf, was gespeichert ist, und nennt die Dateien.
- „Hol die alte Fassung dieser Regel zurück.“ Jede geänderte Regel bleibt in einem Verlauf erhalten, du kannst also alles rückgängig machen.
- „Lösch das endgültig.“ Entfernt die Zeile und ihre Kopien im Verlauf.
- „Gib mir die Zusammenfassung.“ Sie zeigt, was seit der letzten gespeichert wurde, und du machst rückgängig, was nicht stimmt. Das Tool bietet sie jede Woche an. Sag „nur einmal im Monat“ oder „nie“, wenn dir das lieber ist.
- „Was wartet auf mich?“ Listet auf, was in allen deinen Projekten als Nächstes kommt.
- „Prüf mein Gehirn.“ Sucht nach Regeln, die sich widersprechen, veraltet, unklar oder gefährlich sind, und ändert nichts, bis du zustimmst.
- „Was darfst du tun, ohne zu fragen?“ Du legst die Grenzen in einer Nachricht fest. Löschen, Senden, Geld ausgeben und Veröffentlichen bleiben bei „erst fragen“.
- „Dieses Plakat gefällt mir.“ Speichert, was dir daran gefällt. Mit der Zeit wird daraus dein Standardstil, außer du nennst für ein Projekt einen anderen.
- „Prüf deine Arbeit.“ Vergleicht das Ergebnis mit allem, was du verlangt hast. Das passiert nur, wenn du darum bittest, oder bei Arbeiten, die du dafür nennst.
- „Prüf es streng.“ Ein Helfer, der die Arbeit nicht gemacht hat, versucht, Fehler darin nachzuweisen.
- „Verbinde meine Notizen in C:/Users/you/Notes mit meinem gemeinsamen Gehirn.“ Für Notizen, die du schon hast, zum Beispiel einen Obsidian-Vault. Sie bleiben, wo sie sind, und deine Tools öffnen die passende, wenn eine Aufgabe sie braucht.
- „Aktualisiere mein gemeinsames Gehirn.“ Zeigt dir, was neu ist, und fragt vorher. Deine eigenen Dateien bleiben unverändert.
- „Trenn die Verbindung zu meinem gemeinsamen Gehirn.“ Entfernt die Zeilen, die das Tool hinzugefügt hat. Sag es in jedem Tool.

Gibst du in drei Chats dieselbe Antwort auf dieselbe Frage, wird daraus eine Regel, und das Tool fragt nicht mehr. Kleine Modelle vergessen das Mitzählen oft.

Welchem Text die Tools dabei folgen, kannst du vorher lesen (Englisch): [Speichern](../brain/SAVE.md), [Pflege](../brain/CARE.md), [Einrichten](../brain/SETUP.md).

## Loslegen

Öffne in einem dieser Tools einen neuen Chat, in einem beliebigen Projektordner. Kopiere [den Einrichtungstext von der englischen Seite](../README.md#start), füge ihn ein und schreibe darunter:

```text
Speak German with me.
```

1. Das Tool kopiert den Ordner und zeigt dir die Zeilen, die es in seine eigenen Einstellungen schreiben will, damit es den Ordner in jedem Chat liest und darin speichern kann. Solange du nicht zustimmst, ändert sich dort nichts.
2. Es schlägt vielleicht bis zu fünf Dinge vor, die es schon über dich weiß, und sagt, wo es sie gefunden hat. Du wählst aus, was gespeichert wird.
3. Es gibt dir einen Satz für dein nächstes Tool. Sag ihn dort, und beide nutzen denselben Ordner.

Öffne danach einen neuen Chat. Chats, die schon offen waren, kennen den Ordner noch nicht.

## Bevor du dem Ordner vertraust

- Die Dateien sind kurz. Lies sie zuerst, denn deine Tools richten sich danach.
- Was ein Tool liest, geht an die Firma dahinter, genau wie deine Chats. Schreib keine Passwörter hinein und nichts, was du nicht allen deinen Tools sagen würdest.
- Jedes verbundene Tool kann den ganzen Ordner lesen und ändern.
- Ein Tool kann etwas, das es im Netz liest, für einen Wunsch von dir halten und speichern. Es soll dir jede Änderung nennen, also lies diese Zeile. Verhält es sich seltsam, frag, welcher Regel es gefolgt ist.
- Tools halten sich gut an Texte, aber nichts zwingt sie dazu.

Ausprobiert wurde es unter Windows mit Claude Code und Codex und teilweise mit Antigravity (20 von 21 Schritten richtig), die neuesten Funktionen vor allem mit Claude Code und einmal mit Codex. Die Einrichtungszeilen für die anderen Tools stammen aus deren eigener Dokumentation. Diese Tools, macOS und Linux haben wir noch nicht ausprobiert. Alle Ergebnisse: [Evidence](evidence.md) (Englisch). Unterschiede zu anderen Projekten: [Comparison](comparison.md) (Englisch).
