# One Braincell

[English](../README.md)

![One Braincell](one-braincell.jpg)

**Toutes vos IA se partagent un seul neurone.** Un second cerveau dans un dossier : Claude Code, Codex, Antigravity et vos autres outils d'IA utilisent les mêmes préférences, les mêmes décisions et le même état de vos projets. Ce que vous dites à l'un, les autres peuvent s'en servir dès leur prochaine conversation.

Tout est en texte brut, sur votre propre ordinateur. Vous pouvez tout ouvrir, modifier ou supprimer. Il n'y a ni programme à installer ni compte à créer. Seul le dossier `brain` est nécessaire.

Les textes du dossier sont en anglais, car c'est l'IA qui les lit. Vous parlez français à vos outils et ils vous répondent en français.

## Où cela fonctionne

Dans tout outil d'IA qui peut ouvrir les fichiers de votre ordinateur et qui a une place pour vos propres instructions : Claude Code (l'onglet **Code** de l'application de bureau Claude, ou le terminal), Codex, Antigravity, Copilot, Cursor (devenu Grok Build), OpenCode et [une vingtaine d'autres](../brain/SETUP.md#tools). Le chat ordinaire de l'application Claude, ChatGPT ou Gemini ne lit pas le dossier.

## Ce que vous pouvez dire

Corrigez l'outil comme d'habitude : il enregistre de lui-même les corrections qui resserviront. Vous pouvez aussi dire :

- « Que sais-tu de moi ? Où l'as-tu trouvé ? » Il dresse la liste de ce qui est enregistré et nomme les fichiers.
- « Remets l'ancienne version de cette règle. » Chaque règle modifiée est gardée dans un historique, vous pouvez donc annuler un changement.
- « Efface ça pour de bon. » Il retire la ligne et ses copies dans l'historique.
- « Donne-moi le résumé. » Il montre ce qui a été enregistré depuis le dernier, et vous annulez ce qui est faux. Il le propose chaque semaine. Dites « une fois par mois » ou « jamais » si vous préférez.
- « Qu'est-ce qui m'attend ? » Il dresse la liste des prochaines étapes de tous vos projets.
- « Vérifie mon cerveau. » Il cherche les règles qui se contredisent, sont dépassées, floues ou dangereuses, et ne change rien tant que vous n'avez pas dit oui.
- « Que peux-tu faire sans me le demander ? » Vous fixez les limites en un seul message. Supprimer, envoyer, dépenser et publier restent sur « demande d'abord ».
- « J'aime cette affiche. » Il enregistre ce qui vous plaît. Avec le temps, cela devient votre style par défaut, sauf si vous en indiquez un autre pour un projet.
- « Vérifie ton travail. » Il compare le résultat avec tout ce que vous avez demandé. Il ne le fait que sur demande, ou pour les types de travaux que vous indiquez.
- « Vérifie-le à fond. » Un assistant qui n'a pas fait le travail essaie de prouver qu'il est faux.
- « Relie mes notes de C:/Users/you/Notes à mon cerveau partagé. » Pour des notes que vous avez déjà, comme un coffre Obsidian. Elles restent où elles sont, et vos outils ouvrent la bonne quand une tâche en a besoin.
- « Mets à jour mon cerveau partagé. » Il montre les nouveautés et demande d'abord. Vos propres fichiers ne changent pas.
- « Déconnecte mon cerveau partagé. » Il retire les lignes qu'il avait ajoutées. Dites-le dans chaque outil.

Si vous donnez la même réponse à la même question dans trois conversations, elle devient une règle et l'outil ne pose plus la question. Les petits modèles oublient souvent de compter.

Vous pouvez lire d'abord le texte que suivent les outils (en anglais) : [Enregistrer](../brain/SAVE.md), [Entretien](../brain/CARE.md), [Installation](../brain/SETUP.md).

## Commencer

Ouvrez une nouvelle conversation dans l'un de ces outils, dans le dossier de n'importe quel projet. Copiez-collez [le texte d'installation de la page anglaise](../README.md#start) et ajoutez en dessous :

```text
Speak French with me.
```

1. L'outil copie le dossier et vous montre les lignes qu'il veut ajouter à ses propres réglages pour lire le dossier à chaque conversation et pouvoir y enregistrer. Rien n'y change tant que vous n'avez pas dit oui.
2. Il peut proposer jusqu'à cinq choses qu'il sait déjà sur vous, en indiquant où il les a trouvées. Vous choisissez ce qui sera enregistré.
3. Il vous donne une phrase pour l'outil suivant. Donnez-la à cet outil, et les deux utiliseront le même dossier.

Ouvrez ensuite une nouvelle conversation. Celles qui étaient déjà ouvertes ne connaissent pas encore le dossier.

## Avant de faire confiance à ce dossier

- Les fichiers sont courts. Lisez-les d'abord, car vos outils vont les suivre.
- Ce qu'un outil lit est envoyé à l'entreprise qui le propose, comme vos conversations. N'y mettez pas de mots de passe, ni rien que vous ne diriez pas à tous vos outils.
- Chaque outil connecté peut lire et modifier tout le dossier.
- Un outil peut prendre quelque chose qu'il a lu en ligne pour un souhait de votre part et l'enregistrer. Il lui est demandé de signaler chaque changement : lisez cette ligne. S'il se comporte bizarrement, demandez-lui quelle règle il a suivie.
- Les outils suivent bien un texte, mais rien ne les y oblige.

Essayé sous Windows avec Claude Code et Codex, et en partie avec Antigravity (20 étapes justes sur 21) ; les fonctions les plus récentes, surtout avec Claude Code et une fois avec Codex. Les lignes d'installation des autres outils viennent de leur propre documentation. Nous n'avons encore essayé ni ces outils, ni macOS, ni Linux. Tous les résultats : [Evidence](evidence.md) (en anglais). Différences avec d'autres projets : [Comparison](comparison.md) (en anglais).
