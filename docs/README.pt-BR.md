# One Braincell

[English](../README.md)

![Um homem cinza, careca e muito musculoso. Na orelha direita está escrito Claude (Opus 5.6), na esquerda Codex (Astra 6.3) e na testa one braincell (um único neurônio). Ao fundo aparecem, esmaecidos, os nomes de outras ferramentas de IA.](one-braincell.jpg)

**Todas as suas IAs dividem um único neurônio.** Um segundo cérebro em uma pasta: Claude Code, Codex, Antigravity e suas outras ferramentas de IA trabalham com as mesmas preferências e decisões e sabem em que pé está cada um dos seus projetos. O que uma salva ali, as outras podem usar no próximo chat.

Tudo é texto simples no seu próprio computador. O que uma ferramenta lê é enviado à empresa dela, como em qualquer chat. Você pode abrir os arquivos e alterar ou apagar o que quiser. Além das ferramentas de IA que você já usa, não há programa para instalar nem conta para criar. Deste projeto, você só precisa da pasta `brain`. Abaixo, ela é chamada de "cérebro compartilhado": quem a compartilha são as suas ferramentas, não outras pessoas.

Os textos da pasta estão em inglês porque quem os lê é a IA. Você fala português com suas ferramentas e elas respondem em português.

## Onde funciona

Foi feito para ferramentas de IA que conseguem abrir arquivos do seu computador e têm um lugar para as suas próprias instruções: Claude Code (a aba **Code** do aplicativo Claude para desktop, ou o terminal), Codex, Antigravity, Copilot CLI, Cursor (agora Grok Build), OpenCode e [cerca de vinte outras](../brain/SETUP.md#tools). Até agora, foi testado com Claude Code, Codex e OpenCode e, em parte, com Antigravity. O chat comum do aplicativo do Claude, do ChatGPT ou do Gemini não lê a pasta.

## O que você pode pedir

Corrija a ferramenta como sempre: ela salva, sem você pedir, as correções que valem também para as próximas vezes e diz onde salvou. Você também pode dizer as frases abaixo. Depois de cada uma está o que a ferramenta faz:

- "O que você sabe sobre mim? Onde achou isso?" Lista o que está salvo e diz em quais arquivos.
- "Traga de volta a versão antiga dessa regra." A versão antiga de toda regra alterada fica na pasta `history`, então dá para desfazer a mudança.
- "Apague essa regra do meu cérebro compartilhado para sempre." A ferramenta remove a regra e as cópias dela na pasta `history`, e isso não pode ser desfeito. Chats antigos, backups e cópias sincronizadas ainda podem contê-la. Se era uma senha, troque-a.
- "Me dê o resumo." Mostra o que foi salvo desde o último, e você desfaz o que estiver errado. Uma vez por semana, no fim de uma resposta, ela pergunta se você quer o resumo; diga "faça o resumo uma vez por mês" ou "não me ofereça mais resumos", se preferir.
- "O que está pendente para mim?" Lista o que vem a seguir em todos os seus projetos.
- "Verifique meu cérebro compartilhado." Procura regras que se contradizem, estão desatualizadas, não são claras ou são perigosas, e não muda nada até você dizer que sim.
- "O que você pode fazer sem me perguntar?" Você define os limites em uma só mensagem. Apagar, enviar, publicar e gastar dinheiro ficam sempre em "pergunte antes". É uma instrução para a ferramenta, não um bloqueio, então deixe ativados também os pedidos de permissão da própria ferramenta.
- "Gostei deste cartaz." Salva aquilo de que você gostou nele. Com o tempo, isso se torna seu estilo padrão, que vale enquanto você não indicar outro para um projeto.
- "Confira seu trabalho." Compara o trabalho pronto com tudo o que você pediu e corrige o que está errado. Só faz isso quando você pede ou nos tipos de trabalho que você indicar.
- "Confira isso a fundo." Um ajudante da ferramenta que não participou desse trabalho procura erros nele. Se a ferramenta não tiver ajudantes, ela mesma faz isso.
- "Conecte minhas notas em C:/Users/you/Notes ao meu cérebro compartilhado." Para notas que você já tem, como um cofre do Obsidian. Elas ficam onde estão. Suas ferramentas abrem a nota certa quando uma tarefa precisa dela e podem acrescentar nela informações novas sobre você. Antes de conectá-las, a ferramenta pergunta quais são privadas. Ela também pode abrir essas se precisar delas para responder a você.
- "Atualize meu cérebro compartilhado." Mostra as novidades e pede sua autorização antes de mudar qualquer coisa. Só são substituídos os arquivos com nome em maiúsculas, como `START.md`; os outros ficam.
- "Desconecte meu cérebro compartilhado." A ferramenta retira das próprias configurações as linhas que acrescentou ao se conectar. A pasta continua lá. Diga isso em cada ferramenta.

Se você der a mesma resposta à mesma pergunta em três chats, essa resposta vira uma regra e a ferramenta para de perguntar. Com permissões, isso nunca acontece. Modelos de IA pequenos muitas vezes se esquecem de fazer essa contagem.

Antes de configurar qualquer coisa, você pode ler o texto que as ferramentas seguem (em inglês): [Salvar](../brain/SAVE.md), [Manutenção](../brain/CARE.md), [Configuração](../brain/SETUP.md).

## Comece

Abra um chat novo em uma dessas ferramentas, na pasta de qualquer projeto. Copie e cole [o texto de instalação da página em inglês](../README.md#start). Ele pede que a ferramenta copie a pasta `brain` do GitHub para a sua pasta de usuário, pare e pergunte se já houver uma com esse nome e depois siga o `SETUP.md`. Antes de enviar, acrescente embaixo esta frase, que pede que ela fale português com você:

```text
Speak Brazilian Portuguese with me.
```

1. A ferramenta copia a pasta e mostra as linhas que quer acrescentar às próprias configurações para ler a pasta em cada chat e salvar informações nela, quase sempre sem perguntar toda vez. As configurações não mudam até você dizer que sim.
2. Ela pode sugerir até cinco regras que já estão na memória dela ou nas instruções que você deu a ela, dizendo onde está cada uma. Você escolhe quais serão salvas, se quiser salvar alguma.
3. Ela dá uma frase para a próxima ferramenta. Cole essa frase lá, e as duas usarão a mesma pasta.

Depois abra um chat novo. Os que já estavam abertos ainda não conhecem a pasta.

## Antes de confiar

- Os arquivos são curtos. Leia-os primeiro, porque suas ferramentas vão segui-los.
- O que uma ferramenta lê é enviado à empresa responsável por ela, assim como seus chats. Não guarde senhas nem nada que você não contaria a todas as suas ferramentas.
- Cada ferramenta conectada pode ler e alterar a pasta inteira.
- Uma ferramenta pode confundir algo que leu na internet com um pedido seu e salvá-lo. Ela tem instruções para avisar sobre cada regra que salva ou altera, então leia esses avisos. As respostas e suposições que ainda não são regras ela anota em `noticed.md` sem avisar. Se ela se comportar de um jeito estranho, peça que ela cite a regra que seguiu.
- As ferramentas costumam seguir bem as instruções escritas, mas nada as obriga a isso.

Fizemos os testes no Windows com Claude Code, Codex e OpenCode, e só em parte com Antigravity. Os recursos mais novos foram testados sobretudo com Claude Code e uma única vez com Codex e com OpenCode. As linhas de configuração das outras ferramentas vêm da documentação delas. Ainda não testamos essas ferramentas, nem nada no macOS ou no Linux. No OpenCode, testamos só o uso diário, não a configuração inicial, e no Codex, a configuração inicial só em parte. Todos os resultados: [Evidence](evidence.md) (em inglês). Diferenças em relação a outros projetos: [Comparison](comparison.md) (em inglês).

O One Braincell é um projeto independente: as empresas das ferramentas citadas não o fizeram nem o apoiam. O homem da imagem vem de um meme conhecido e não é nosso.
