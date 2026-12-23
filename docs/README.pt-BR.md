# One Braincell

[English](../README.md)

![One Braincell](one-braincell.jpg)

**Todas as suas IAs dividem um único neurônio.** Um segundo cérebro em uma pasta: Claude Code, Codex, Antigravity e suas outras ferramentas de IA usam as mesmas preferências, as mesmas decisões e o mesmo andamento dos seus projetos. O que você conta a uma, as outras podem usar no próximo chat.

Tudo é texto simples no seu próprio computador. Você pode abrir os arquivos e alterar ou apagar o que quiser. Não há programa para instalar nem conta para criar. Você só precisa da pasta `brain`.

Os textos da pasta estão em inglês porque quem os lê é a IA. Você fala português com suas ferramentas e elas respondem em português.

## Onde funciona

Em qualquer ferramenta de IA que consiga abrir arquivos do seu computador e tenha um lugar para as suas próprias instruções: Claude Code (a aba **Code** do aplicativo Claude para desktop, ou o terminal), Codex, Antigravity, Copilot, Cursor (agora Grok Build), OpenCode e [cerca de vinte outras](../brain/SETUP.md#tools). O chat comum do aplicativo do Claude, do ChatGPT ou do Gemini não lê a pasta.

## O que você pode dizer

Corrija a ferramenta como sempre: ela salva sozinha as correções que devem valer de novo. Você também pode dizer:

- "O que você sabe sobre mim? Onde achou isso?" Lista o que está salvo e diz em quais arquivos.
- "Traga de volta a versão antiga dessa regra." Toda regra alterada fica em um histórico, então dá para desfazer a mudança.
- "Apague isso para sempre." Remove a linha e as cópias dela no histórico.
- "Me dê o resumo." Mostra o que foi salvo desde o último, e você desfaz o que estiver errado. Ela oferece isso toda semana; diga "faça o resumo uma vez por mês" ou "nunca", se preferir.
- "O que tenho pendente?" Lista o que vem a seguir em todos os seus projetos.
- "Verifique meu cérebro." Procura regras que se contradizem, estão desatualizadas, não são claras ou são perigosas, e não muda nada até você dizer que sim.
- "O que você pode fazer sem me perguntar?" Você define os limites em uma só mensagem. Apagar, enviar, gastar e publicar continuam em "pergunte antes".
- "Gostei deste cartaz." Salva o que você gostou nele. Com o tempo, isso se torna seu estilo padrão, a não ser que você indique outro para um projeto.
- "Confira seu trabalho." Compara o trabalho pronto com tudo o que você pediu. Só faz isso quando você pede ou nos tipos de trabalho que você indicar.
- "Confira isso a fundo." Um ajudante que não fez o trabalho tenta provar que ele está errado.
- "Conecte minhas notas em C:/Users/you/Notes ao meu cérebro compartilhado." Para notas que você já tem, como um cofre do Obsidian. Elas ficam onde estão, e suas ferramentas abrem a certa quando uma tarefa precisa dela.
- "Atualize meu cérebro compartilhado." Mostra as novidades e pergunta antes. Seus arquivos não mudam.
- "Desconecte meu cérebro compartilhado." Retira as linhas que acrescentou. Diga isso em cada ferramenta.

Se você der a mesma resposta à mesma pergunta em três chats, ela vira uma regra e a ferramenta para de perguntar. Modelos pequenos costumam esquecer de contar.

Você pode ler antes o texto que as ferramentas seguem (em inglês): [Salvar](../brain/SAVE.md), [Cuidados](../brain/CARE.md), [Configuração](../brain/SETUP.md).

## Comece

Abra um chat novo em uma dessas ferramentas, na pasta de qualquer projeto. Copie e cole [o texto de instalação da página em inglês](../README.md#start) e acrescente embaixo:

```text
Speak Brazilian Portuguese with me.
```

1. A ferramenta copia a pasta e mostra as linhas que quer acrescentar às próprias configurações para ler a pasta em cada chat e poder salvar nela. Nada muda nelas até você dizer que sim.
2. Ela pode sugerir até cinco coisas que já sabe sobre você, dizendo onde as encontrou. Você escolhe o que será salvo.
3. Ela dá uma frase para a próxima ferramenta. Diga essa frase lá, e as duas usarão a mesma pasta.

Depois abra um chat novo. Os que já estavam abertos ainda não conhecem a pasta.

## Antes de confiar

- Os arquivos são curtos. Leia-os primeiro, porque suas ferramentas vão segui-los.
- O que uma ferramenta lê é enviado à empresa responsável por ela, assim como seus chats. Não guarde senhas nem nada que você não contaria a todas as suas ferramentas.
- Cada ferramenta conectada pode ler e alterar a pasta inteira.
- Uma ferramenta pode confundir algo que leu na internet com um pedido seu e salvá-lo. Ela é instruída a avisar sobre cada mudança, então leia essa linha. Se ela se comportar de um jeito estranho, pergunte qual regra seguiu.
- As ferramentas seguem bem um texto, mas nada as obriga.

Foi testado no Windows com Claude Code e Codex, e em parte com Antigravity (20 de 21 etapas certas); os recursos mais novos, sobretudo com Claude Code e uma vez com Codex. As linhas de configuração das outras ferramentas vêm da documentação delas. Essas ferramentas, o macOS e o Linux nós ainda não testamos. Todos os resultados: [Evidence](evidence.md) (em inglês). Diferenças em relação a outros projetos: [Comparison](comparison.md) (em inglês).
