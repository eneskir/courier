# One Braincell

[English](../README.md)

![Ein kahlköpfiger, sehr muskulöser grauer Mann. Am rechten Ohr steht Claude (Opus 5.6), am linken Codex (Astra 6.3), auf der Stirn one braincell (eine Gehirnzelle). Im Hintergrund stehen blass die Namen anderer KI-Tools.](one-braincell.jpg)

**Alle deine KIs teilen sich eine einzige Gehirnzelle.** Ein zweites Gehirn in einem Ordner: Claude Code, Codex, Antigravity und deine anderen KI-Tools nutzen dieselben Notizen: wie du arbeiten willst, was du entschieden hast und wie weit deine Projekte sind. Was ein Tool in diesem Ordner speichert, können die anderen in ihrem nächsten Chat nutzen.

Der Ordner enthält nur Text und liegt auf deinem eigenen Computer. Was ein Tool daraus liest, geht wie deine Chats an die Firma dahinter. Du kannst jede Datei öffnen, ändern oder löschen. Außer den KI-Tools, die du schon nutzt, brauchst du kein weiteres Programm und kein weiteres Konto. Von diesem Projekt brauchst du nur den Ordner `brain`. Er ist unten mit dem „gemeinsamen Gehirn“ gemeint: Deine Tools nutzen ihn gemeinsam, mit anderen Menschen wird er nicht geteilt.

Die Texte im Ordner sind auf Englisch, weil die KI sie liest. Du sprichst mit deinen Tools Deutsch, und sie antworten dir auf Deutsch.

## Wo es funktioniert

Gedacht ist es für KI-Tools, die Dateien auf deinem Computer öffnen können und in denen du eigene Anweisungen hinterlegen kannst: Claude Code (im Tab **Code** der Claude-Desktop-App oder im Terminal), Codex, Antigravity, Copilot CLI, Cursor (heißt jetzt Grok Build), OpenCode und [etwa zwanzig weitere](../brain/SETUP.md#tools). Ausprobiert wurden bisher Claude Code, Codex und OpenCode, Antigravity nur teilweise. Der normale Chat in der Claude-, ChatGPT- oder Gemini-App liest den Ordner nicht.

## Was du sagen kannst

Korrigiere ein Tool wie gewohnt. Korrekturen, die du sonst wiederholen müsstest, speichert es von selbst im Ordner und sagt dir, wo. Du kannst auch sagen:

- „Was weißt du über mich? Wo steht das?“ Listet auf, was gespeichert ist, und nennt die Dateien.
- „Hol die alte Fassung dieser Regel zurück.“ Die alte Fassung jeder geänderten Regel bleibt im Ordner `history` erhalten, du kannst eine Änderung also rückgängig machen.
- „Lösch diese Regel endgültig aus dem gemeinsamen Gehirn.“ Entfernt die Regel und ihre Kopien im Ordner `history`. Das lässt sich nicht rückgängig machen. In alten Chats, Backups und synchronisierten Kopien kann sie noch stehen. War es ein Passwort, ändere es.
- „Gib mir die Zusammenfassung.“ Sie zeigt, was seit der letzten gespeichert wurde, und du machst rückgängig, was nicht stimmt. Das Tool bietet sie einmal pro Woche am Ende einer Antwort an. Sag „Zusammenfassung nur einmal im Monat“ oder „keine Zusammenfassung mehr“, wenn dir das lieber ist.
- „Was wartet auf mich?“ Listet auf, was in allen deinen Projekten als Nächstes kommt.
- „Prüf das gemeinsame Gehirn.“ Sucht nach Regeln, die sich widersprechen oder veraltet, unklar oder gefährlich sind, und ändert nichts, bis du zustimmst.
- „Was darfst du tun, ohne zu fragen?“ Du legst die Grenzen in einer Nachricht fest. Beim Löschen, Senden, Geldausgeben und Veröffentlichen bleibt es bei „erst fragen“. Das ist eine Anweisung an das Tool, keine Sperre, also lass auch die Rückfragen deines Tools eingeschaltet.
- „Dieses Plakat gefällt mir.“ Speichert, was dir daran gefällt. Mit der Zeit entsteht daraus dein Standardstil. Er gilt, solange du für ein Projekt keinen anderen nennst.
- „Prüf deine Arbeit.“ Vergleicht das Ergebnis mit allem, was du verlangt hast, und korrigiert, was nicht stimmt. Das passiert nur, wenn du darum bittest, oder bei Arten von Aufgaben, die du dafür festgelegt hast.
- „Prüf es streng.“ Ein Helfer des Tools, der an der Arbeit nicht beteiligt war, sucht darin nach Fehlern. Ein Tool ohne Helfer macht das selbst.
- „Verbinde meine Notizen in C:/Users/you/Notes mit dem gemeinsamen Gehirn.“ Für Notizen, die du schon hast, zum Beispiel einen Obsidian-Vault. Sie bleiben, wo sie sind, und deine Tools öffnen die passende, wenn sie für eine Aufgabe gebraucht wird. Neues über dich können sie dort ergänzen. Vor dem Verbinden fragt das Tool, welche Notizen privat sind. Auch diese kann es öffnen, wenn es sie für eine Antwort an dich braucht.
- „Aktualisiere das gemeinsame Gehirn.“ Zeigt dir, was neu ist, und fragt, bevor etwas ersetzt wird. Ersetzt werden nur die Dateien, deren Name in Großbuchstaben geschrieben ist, etwa `START.md`, alle anderen bleiben.
- „Trenn die Verbindung zum gemeinsamen Gehirn.“ Entfernt die Zeilen, die das Tool in seine Einstellungen geschrieben hat. Der Ordner bleibt. Sag es in jedem Tool einzeln.

Gibst du in drei Chats dieselbe Antwort auf dieselbe Frage, wird daraus eine Regel, und das Tool fragt nicht mehr. Für Erlaubnisse gilt das nie. Kleine KI-Modelle vergessen das Mitzählen oft.

Die Texte, nach denen sich die Tools dabei richten, kannst du vor dem Einrichten lesen (auf Englisch): [Speichern](../brain/SAVE.md), [Pflege](../brain/CARE.md), [Einrichten](../brain/SETUP.md).

## Loslegen

Öffne in einem dieser Tools einen neuen Chat, in einem beliebigen Projektordner. Kopiere [den Einrichtungstext von der englischen Seite](../README.md#start) und füge ihn ein. Er bittet das Tool, den Ordner `brain` von GitHub in deinen Benutzerordner zu kopieren, anzuhalten und zu fragen, falls es dort schon einen Ordner mit diesem Namen gibt, und dann `SETUP.md` zu folgen. Schreibe vor dem Absenden noch diesen Satz darunter, damit es Deutsch mit dir spricht:

```text
Speak German with me.
```

1. Das Tool kopiert den Ordner und zeigt dir die Zeilen, die es in seine eigenen Einstellungen schreiben will, damit es den Ordner in jedem Chat liest und darin speichern kann, meist ohne jedes Mal zu fragen. Solange du nicht zustimmst, ändert sich dort nichts.
2. Es schlägt vielleicht bis zu fünf Regeln vor, die es in seinem eigenen Gedächtnis und in deinen Anweisungen findet, und sagt, wo sie stehen. Du entscheidest, ob und was davon gespeichert wird.
3. Es gibt dir einen Satz für dein nächstes Tool. Füge ihn dort ein, dann nutzen beide denselben Ordner.

Öffne danach einen neuen Chat. Chats, die schon offen waren, kennen den Ordner noch nicht.

## Bevor du dem Ordner vertraust

- Die Dateien sind kurz. Lies sie zuerst, denn deine Tools richten sich danach.
- Was ein Tool liest, geht an die Firma dahinter, genau wie deine Chats. Schreib keine Passwörter in den Ordner und nichts, was du nicht allen deinen Tools sagen würdest.
- Jedes verbundene Tool kann den ganzen Ordner lesen und ändern.
- Ein Tool kann etwas, das es im Netz liest, für eine Anweisung von dir halten und speichern. Es soll dir jede Regel nennen, die es speichert oder ändert, also lies diese Meldung. Antworten und Vermutungen, die noch keine Regeln sind, schreibt es ohne Meldung in `noticed.md`. Verhält es sich seltsam, lass dir die Regel zitieren, der es gefolgt ist.
- Die Tools halten sich gut an das, was im Ordner steht, aber nichts zwingt sie dazu.

Ausprobiert wurde es unter Windows mit Claude Code, Codex und OpenCode und teilweise mit Antigravity, die neuesten Funktionen vor allem mit Claude Code und je einmal mit Codex und OpenCode. Die Einrichtungszeilen für die anderen Tools stammen aus deren eigener Dokumentation. Diese Tools, macOS und Linux haben wir noch nicht ausprobiert. In OpenCode haben wir nur die tägliche Nutzung ausprobiert, nicht die Einrichtung, und in Codex die Einrichtung nur zum Teil. Alle Ergebnisse: [Evidence](evidence.md) (Englisch). Unterschiede zu anderen Projekten: [Comparison](comparison.md) (Englisch).

One Braincell ist ein unabhängiges Projekt. Die Firmen der genannten Tools haben es nicht gemacht und unterstützen es nicht. Der Mann im Bild stammt aus einem bekannten Meme und ist nicht von uns.
