# One Braincell

[English](../README.md)

![Un homme gris, chauve et très musclé. À l'oreille droite est écrit Claude (Opus 5.6), à la gauche Codex (Astra 6.3) et sur le front one braincell (un seul neurone). À l'arrière-plan, les noms d'autres outils d'IA apparaissent en gris pâle.](one-braincell.jpg)

**Toutes vos IA se partagent un seul neurone.** Un second cerveau dans un dossier : Claude Code, Codex, Antigravity et vos autres outils d'IA utilisent les mêmes préférences, les mêmes décisions et les mêmes notes sur vos projets. Ce que l'un d'eux y enregistre, les autres peuvent l'utiliser dès leur prochaine conversation.

Tout est en texte brut, sur votre propre ordinateur. Ce qu'un outil lit est envoyé à l'entreprise qui le propose, comme dans toute conversation. Vous pouvez tout ouvrir, modifier ou supprimer. En dehors des outils d'IA que vous utilisez déjà, il n'y a ni programme à installer ni compte à créer. De ce projet, seul le dossier `brain` est nécessaire. Plus bas, nous l'appelons « cerveau partagé » : il est partagé entre vos outils, pas avec d'autres personnes.

Les textes du dossier sont en anglais, car c'est l'IA qui les lit. Vous parlez français à vos outils et ils vous répondent en français.

## Où cela fonctionne

Il est prévu pour les outils d'IA qui peuvent ouvrir les fichiers de votre ordinateur et qui permettent d'enregistrer vos propres instructions : Claude Code (l'onglet **Code** de l'application de bureau Claude, ou le terminal), Codex, Antigravity, Copilot CLI, Cursor (devenu Grok Build), OpenCode et [une vingtaine d'autres](../brain/SETUP.md#tools). Seuls Claude Code, Codex, OpenCode et, en partie, Antigravity ont été essayés jusqu'ici. Dans l'application Claude, ChatGPT ou Gemini, une conversation ordinaire n'a pas accès au dossier.

## Ce que vous pouvez demander

Corrigez l'outil comme d'habitude : il note de lui-même les corrections qui resserviront et vous dit où. Vous pouvez aussi dire :

- « Que sais-tu de moi ? Où l'as-tu trouvé ? » Il dresse la liste de ce qui est enregistré et indique dans quels fichiers cela se trouve.
- « Remets l'ancienne version de cette règle. » L'ancienne version de chaque règle modifiée est conservée dans le dossier `history` : vous pouvez donc annuler un changement.
- « Efface définitivement cette règle de mon cerveau partagé. » Il retire la règle et ses copies dans le dossier `history`, sans retour possible. Les anciennes conversations, les sauvegardes et les copies synchronisées peuvent encore la contenir. Si c'était un mot de passe, changez-le.
- « Donne-moi le résumé. » Il montre ce qui a été enregistré depuis le dernier, et vous annulez ce qui est faux. Une fois par semaine, il le propose à la fin d'une réponse. Vous pouvez aussi dire « Un résumé par mois » ou « Ne me propose plus de résumé ».
- « Qu'est-ce que j'ai en attente dans mes projets ? » Il dresse la liste des prochaines étapes de tous vos projets.
- « Vérifie mon cerveau partagé. » Il cherche les règles qui se contredisent, sont dépassées, floues ou dangereuses, et ne change rien tant que vous n'avez pas dit oui.
- « Qu'as-tu le droit de faire sans me demander ? » Vous fixez les limites en un seul message. Pour supprimer, envoyer, dépenser ou publier, la règle reste « demander d'abord ». C'est une consigne donnée à l'outil, pas un verrou : laissez donc aussi activées les demandes d'autorisation de l'outil lui-même.
- « J'aime cette affiche. » Il enregistre ce qui vous plaît dans cette affiche. Avec le temps, cela devient votre style par défaut, utilisé tant que vous n'en indiquez pas un autre pour un projet.
- « Vérifie ton travail. » Il compare le résultat avec tout ce que vous avez demandé et corrige ce qui ne va pas. Il ne le fait que sur demande, ou pour les types de travaux que vous indiquez.
- « Vérifie ça à fond. » Un assistant de l'outil, qui n'a pas participé au travail, y cherche des erreurs. Un outil sans assistant le fait lui-même.
- « Relie mes notes de C:/Users/you/Notes à mon cerveau partagé. » Pour des notes que vous avez déjà, comme un coffre Obsidian. Elles restent où elles sont. Vos outils ouvrent la note utile quand une tâche en a besoin et peuvent y ajouter de nouvelles informations sur vous. Avant de les relier, l'outil vous demande lesquelles sont privées. Il peut aussi ouvrir celles-ci s'il en a besoin pour vous répondre.
- « Mets à jour mon cerveau partagé. » Il vous montre les nouveautés et demande votre accord avant de changer quoi que ce soit. Seuls les fichiers dont le nom est en majuscules, comme `START.md`, sont remplacés ; les autres restent.
- « Déconnecte mon cerveau partagé. » Il retire de ses réglages les lignes qu'il y avait ajoutées. Le dossier reste en place. Dites-le à chaque outil.

Si vous donnez la même réponse à la même question dans trois conversations, cette réponse devient une règle et l'outil ne pose plus la question. Cela ne vaut jamais pour les autorisations. Les petits modèles d'IA oublient souvent de compter.

Avant l'installation, vous pouvez lire les textes que suivent les outils (en anglais) : [Enregistrer](../brain/SAVE.md), [Entretien](../brain/CARE.md), [Installation](../brain/SETUP.md).

## Commencer

Ouvrez une nouvelle conversation dans l'un de ces outils, dans le dossier de n'importe quel projet. Copiez-collez [le texte d'installation de la page anglaise](../README.md#start). Il demande à l'outil de copier le dossier `brain` de GitHub dans votre dossier utilisateur, de s'arrêter et de vous demander quoi faire si un dossier de ce nom existe déjà, puis de suivre `SETUP.md`. Avant l'envoi, ajoutez en dessous cette phrase, qui lui demande de vous parler français :

```text
Speak French with me.
```

1. L'outil copie le dossier et vous montre les lignes qu'il veut ajouter à ses propres réglages pour lire le dossier à chaque conversation et y enregistrer des informations, le plus souvent sans vous demander à chaque fois. Ses réglages ne changent pas tant que vous n'avez pas dit oui.
2. Il peut proposer jusqu'à cinq règles déjà présentes dans sa mémoire ou dans les instructions que vous lui avez données, en indiquant où se trouve chacune. Vous choisissez ce qui sera enregistré, ou rien du tout.
3. Il vous donne une phrase pour l'outil suivant. Collez-la dans cet outil, et les deux utiliseront le même dossier.

Ouvrez ensuite une nouvelle conversation. Celles qui étaient déjà ouvertes ne connaissent pas encore le dossier.

## Avant de faire confiance à ce dossier

- Les fichiers sont courts. Lisez-les d'abord, car vos outils vont les suivre.
- Ce qu'un outil lit est envoyé à l'entreprise qui le propose, comme vos conversations. Ne mettez dans ce dossier ni mots de passe, ni rien que vous ne diriez pas à tous vos outils.
- Chaque outil connecté peut lire et modifier tout le dossier.
- Un outil peut prendre quelque chose qu'il a lu en ligne pour une demande de votre part et l'enregistrer. Il a pour consigne de signaler chaque règle qu'il enregistre ou modifie : lisez bien ces messages. Les réponses et les suppositions qui ne sont pas encore des règles, il les note dans `noticed.md` sans le signaler. S'il se comporte bizarrement, demandez-lui de citer la règle qu'il a suivie.
- Les outils suivent bien les instructions écrites, mais rien ne les y oblige.

Essayé sous Windows avec Claude Code, Codex et OpenCode, et en partie seulement avec Antigravity ; les fonctions les plus récentes, surtout avec Claude Code et une seule fois avec Codex et avec OpenCode. Les lignes d'installation des autres outils viennent de leur propre documentation. Nous n'avons encore essayé ni ces outils, ni macOS, ni Linux. Dans OpenCode, nous n'avons essayé que l'usage quotidien, pas l'installation, et dans Codex, l'installation en partie seulement. Tous les résultats : [Evidence](evidence.md) (en anglais). Différences avec d'autres projets : [Comparison](comparison.md) (en anglais).

One Braincell est un projet indépendant : les entreprises dont les outils sont cités ne l'ont pas créé et ne le soutiennent pas. L'homme de l'image vient d'un mème connu et n'est pas de nous.
