# One Braincell

[English](../README.md)

![Un hombre gris, calvo y muy musculoso. En la oreja derecha se lee Claude (Opus 5.6), en la izquierda Codex (Astra 6.3) y en la frente one braincell (una sola neurona). Al fondo se ven, tenues, los nombres de otras herramientas de IA.](one-braincell.jpg)

**Todas tus IA comparten una sola neurona.** Un segundo cerebro en una carpeta: Claude Code, Codex, Antigravity y tus demás herramientas de IA trabajan con las mismas preferencias y decisiones, y saben cómo va cada uno de tus proyectos. Lo que una guarda ahí, las demás pueden usarlo en su siguiente chat.

Todo es texto sin formato guardado en tu propio equipo (tu computadora u ordenador). Lo que una herramienta lee se envía a su empresa, como en cualquier chat. Puedes abrir los archivos y cambiar o borrar lo que quieras. Aparte de las herramientas de IA que ya usas, no hay que instalar ningún programa ni crear una cuenta. De este proyecto solo necesitas la carpeta `brain`. Más abajo la llamamos «cerebro compartido»: la comparten tus herramientas, no otras personas.

Los textos de la carpeta están en inglés porque quien los lee es la IA. Tú hablas en español con tus herramientas y ellas te contestan en español.

## Dónde funciona

Está pensado para herramientas de IA que puedan abrir archivos de tu equipo y tengan un lugar para tus propias instrucciones: Claude Code (la pestaña **Code** de la aplicación de escritorio de Claude, o la terminal), Codex, Antigravity, Copilot CLI, Cursor (ahora Grok Build), OpenCode y [unas veinte más](../brain/SETUP.md#tools). Hasta ahora se ha probado con Claude Code, Codex y OpenCode y, en parte, con Antigravity. El chat normal de la aplicación de Claude, ChatGPT o Gemini no lee la carpeta.

## Qué puedes pedir

Corrige a la herramienta como siempre: ella guarda, sin que se lo pidas, las correcciones que valen para otras veces, y te dice dónde. También puedes decirle lo siguiente. Después de cada frase se explica qué hace la herramienta:

- «¿Qué sabes de mí? ¿De dónde lo sacaste?». Enumera lo que hay guardado y nombra los archivos.
- «Recupera la versión anterior de esa regla». La versión anterior de cada regla que cambia queda en la carpeta `history`, así que puedes deshacer el cambio.
- «Borra esa regla de mi cerebro compartido para siempre». La herramienta borra la regla y sus copias en la carpeta `history`, y eso no se puede deshacer. Los chats antiguos, las copias de seguridad y las copias sincronizadas pueden conservarla. Si era una contraseña, cámbiala.
- «Dame el resumen». Muestra lo que se ha guardado desde el último, y tú deshaces lo que esté mal. Una vez a la semana, al final de una respuesta, te pregunta si lo quieres; di «haz el resumen una vez al mes» o «no me ofrezcas más resúmenes» si lo prefieres.
- «¿Qué tengo pendiente?». Enumera los próximos pasos de todos tus proyectos.
- «Revisa mi cerebro compartido». Busca reglas contradictorias, desactualizadas, poco claras o peligrosas, y no cambia nada hasta que digas que sí.
- «¿Qué puedes hacer sin preguntarme?». Pones los límites en un solo mensaje. Borrar, enviar, publicar y gastar dinero se quedan siempre en «pregunta antes». Es una instrucción para la herramienta, no un bloqueo, así que deja activados también los avisos de permiso de la propia herramienta.
- «Me gusta este póster». Guarda lo que te gusta de él. Con el tiempo, eso se convierte en tu estilo por defecto, que se usa mientras no indiques otro para un proyecto.
- «Revisa tu trabajo». Compara el trabajo terminado con todo lo que pediste y corrige lo que está mal. Solo lo hace cuando lo pides o en los tipos de trabajo que indiques.
- «Revísalo a fondo». Un ayudante de la herramienta que no participó en ese trabajo busca errores en él. Si la herramienta no tiene ayudantes, lo hace ella misma.
- «Conecta mis notas de C:/Users/you/Notes a mi cerebro compartido». Para notas que ya tienes, como una bóveda de Obsidian. Se quedan donde están. Tus herramientas abren la nota adecuada cuando una tarea la necesita y pueden añadir en ella datos nuevos sobre ti. Antes de conectarlas, la herramienta te pregunta cuáles son privadas. También puede abrir esas si las necesita para responderte.
- «Actualiza mi cerebro compartido». Te muestra las novedades y te pide permiso antes de cambiar nada. Solo se reemplazan los archivos con nombre en mayúsculas, como `START.md`; los demás se quedan.
- «Desconecta mi cerebro compartido». La herramienta quita de su configuración las líneas que añadió al conectarse. La carpeta se queda. Dilo en cada herramienta.

Si das la misma respuesta a la misma pregunta en tres chats, se convierte en una regla y la herramienta deja de preguntar. Con los permisos esto no ocurre nunca. Los modelos de IA pequeños a menudo se olvidan de llevar la cuenta.

Antes de configurar nada, puedes leer el texto que siguen las herramientas (en inglés): [Guardar](../brain/SAVE.md), [Mantenimiento](../brain/CARE.md), [Configuración](../brain/SETUP.md).

## Empezar

Abre un chat nuevo en una de estas herramientas, en la carpeta de cualquier proyecto. Copia y pega [el texto de instalación de la página en inglés](../README.md#start). Le pide a la herramienta que copie la carpeta `brain` de GitHub a tu carpeta de usuario, que se detenga y te pregunte qué hacer si ya hay una con ese nombre, y que después siga `SETUP.md`. Antes de enviarlo, añade debajo esta frase, que le pide que hable contigo en español:

```text
Speak Spanish with me.
```

1. La herramienta copia la carpeta y te muestra las líneas que quiere añadir a su configuración para leer la carpeta en cada chat y guardar cosas en ella, casi siempre sin preguntarte cada vez. Su configuración no cambia hasta que digas que sí.
2. Puede proponerte hasta cinco reglas que ya tiene en su propia memoria o en las instrucciones que le diste, e indicar dónde está cada una. Tú eliges cuáles se guardan, si es que quieres guardar alguna.
3. Te da una frase para la siguiente herramienta. Pégala allí, y las dos usarán la misma carpeta.

Después abre un chat nuevo. Los que ya estaban abiertos todavía no conocen la carpeta.

## Antes de confiar en tu cerebro compartido

- Los archivos son cortos. Léelos primero, porque tus herramientas los van a seguir.
- Lo que lee una herramienta se envía a la empresa que está detrás, igual que tus chats. No guardes contraseñas ni nada que no les contarías a todas tus herramientas.
- Cada herramienta conectada puede leer y cambiar la carpeta entera.
- Una herramienta puede confundir algo que lee en internet con una petición tuya y guardarlo. Tiene instrucciones de avisarte de cada regla que guarda o cambia, así que lee esos avisos. Las respuestas y suposiciones que todavía no son reglas las anota en `noticed.md` sin avisar. Si se comporta de forma extraña, pídele que cite la regla que siguió.
- Las herramientas suelen cumplir bien las instrucciones escritas, pero nada las obliga a hacerlo.

Se ha probado en Windows con Claude Code, Codex y OpenCode, y solo en parte con Antigravity; las funciones más nuevas, sobre todo con Claude Code y una sola vez con Codex y con OpenCode. Las líneas de configuración de las demás herramientas salen de su propia documentación. Todavía no hemos probado esas herramientas, ni nada en macOS o Linux. En OpenCode solo hemos probado el uso diario, no la configuración inicial, y en Codex la configuración inicial solo en parte. Todos los resultados: [Evidence](evidence.md) (en inglés). Diferencias con otros proyectos: [Comparison](comparison.md) (en inglés).

One Braincell es un proyecto independiente: las empresas de las herramientas que nombra no lo han hecho ni lo respaldan. El hombre de la imagen viene de un meme conocido y no es nuestro.
