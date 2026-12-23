# Try it without setting anything up

This folder is a one-page project. The commands below play two AI tools handing it over, so you can see what a real one would see. They keep the notes in `.try-it` at the top of this repository and touch nothing of yours.

Open a terminal in this folder. The first tool starts, notes its work and stops:

```
python ../../run.py --home ../../.try-it init .
python ../../run.py --home ../../.try-it start --by first --session a
python ../../run.py --home ../../.try-it note "Wrote the heading" --by first --session a
python ../../run.py --home ../../.try-it note --next "Add the opening hours" --by first --session a
python ../../run.py --home ../../.try-it wrap "Heading done, opening hours are next" --by first --session a
```

The second tool continues:

```
python ../../run.py --home ../../.try-it start --by second --session b
```

It prints the note, and its last lines say the project still matches it (`fresh`). Now add a line to `index.html`, save it and look again:

```
python ../../run.py --home ../../.try-it status
```

This time it says `stale` and names `index.html`, because the page changed after the last note.

When you are done, delete the `.try-it` folder. To use it with your own tools and projects, follow [docs/handoff.md](../../docs/handoff.md).
