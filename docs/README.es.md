# Shared Second Brain (un segundo cerebro compartido)

[English](../README.md)

Una carpeta en la que Claude Code y Codex comparten tus preferencias, tus decisiones y el estado de tus proyectos. Lo que le dices a uno, el otro puede usarlo en su siguiente chat.

Todo es texto sin formato en tu propio equipo. Puedes abrir los archivos y cambiar o borrar lo que quieras. No hay que instalar ningún programa ni crear una cuenta. Solo necesitas la carpeta `brain`.

Los textos de la carpeta están en inglés porque quien los lee es la IA. Tú hablas en español con tus herramientas y ellas te contestan en español.

## Dónde funciona

Donde la herramienta pueda abrir archivos de tu equipo: en Claude Code (la pestaña **Code** de la aplicación de escritorio de Claude, o la terminal) y en Codex. El chat normal de la aplicación de Claude o de ChatGPT no lee la carpeta.

## Empezar

Abre allí un chat nuevo, en la carpeta de cualquier proyecto. Copia y pega [el texto de instalación de la página en inglés](../README.md#start) y añade debajo:

```text
Speak Spanish with me.
```

1. La herramienta copia la carpeta y te enseña las líneas que quiere añadir a su configuración para leer la carpeta en cada chat y poder guardar en ella. Su configuración no cambia hasta que digas que sí.
2. Puede proponerte hasta cinco cosas que ya sabe de ti e indicar de dónde las sacó. Tú eliges qué se guarda.
3. Te da una frase para la siguiente herramienta. Dísela, y las dos usarán la misma carpeta.

Después abre un chat nuevo. Los que ya estaban abiertos todavía no conocen la carpeta.

## Qué puedes decir

Corrige a la herramienta como siempre: guarda por su cuenta las correcciones que volverán a hacer falta. También puedes decir:

- «Dame el resumen». Muestra lo que se ha guardado desde el último, y tú deshaces lo que esté mal. Lo ofrece cada semana; di «haz el resumen una vez al mes» o «nunca» si lo prefieres.
- «¿Qué tengo pendiente?». Enumera lo que sigue en todos tus proyectos.
- «Revisa mi cerebro». Busca reglas contradictorias, anticuadas, poco claras o peligrosas, y no cambia nada hasta que digas que sí.
- «¿Qué puedes hacer sin preguntarme?». Pones los límites en un solo mensaje. Borrar, enviar, gastar y publicar se quedan en «pregunta antes».
- «Me gusta este póster». Guarda lo que te gusta de él. Con el tiempo, eso se convierte en tu estilo por defecto, salvo que indiques otro para un proyecto.
- «Revisa tu trabajo». Compara el trabajo terminado con todo lo que pediste. Solo lo hace cuando lo pides o en los tipos de trabajo que indiques.
- «Conecta mis notas de C:/Users/you/Notes a mi cerebro compartido». Para notas que ya tienes, como una bóveda de Obsidian. Se quedan donde están, y tus herramientas abren la adecuada cuando una tarea la necesita.
- «Actualiza mi cerebro compartido». Te enseña las novedades y pregunta antes. Tus archivos no cambian.
- «Desconecta mi cerebro compartido». Quita las líneas que añadió. Dilo en cada herramienta.

Si das la misma respuesta a la misma pregunta en tres chats, se convierte en una regla y la herramienta deja de preguntar. Los modelos pequeños a menudo olvidan contar.

## Antes de confiar en ello

- Los archivos son cortos. Léelos primero, porque tus herramientas los van a seguir.
- Lo que lee una herramienta se envía a la empresa que está detrás, igual que tus chats. No guardes contraseñas ni nada que no le contarías a todas tus herramientas.
- Cada herramienta conectada puede leer y cambiar la carpeta entera.
- Una herramienta puede tomar algo que lee en internet por un deseo tuyo y guardarlo. Se le pide que te avise de cada cambio, así que lee esa línea. Si se comporta de forma extraña, pregúntale qué regla ha seguido.
- Las herramientas siguen bien un texto, pero nada las obliga.

Se ha probado en Windows con Claude Code y Codex; las funciones más nuevas, por ahora solo con Claude Code. Nadie lo ha probado todavía en macOS, en Linux ni con otras herramientas. Todos los resultados: [Evidence](evidence.md) (en inglés). Diferencias con otros proyectos: [Comparison](comparison.md) (en inglés).
