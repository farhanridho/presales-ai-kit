Helpers used to read the AWS Architecture Icons guideline deck (Release 24) from slide XML, not OCR.
Run the ones that import pptx with python3.

- dump_deck.py <deck.pptx> <out.json>   text, notes and media of every slide (system python3 works)
- groups.py <deck.pptx> <slide>         group border colour, dash style, width (recursive)
- groups2.py <deck.pptx> <slide>        group fill, label colour, font, size
- tree.py <deck.pptx> <slide>           every shape with position, line style and arrowheads (arrows, examples)

Slide numbers: Light deck "Groups 1/5" = 25, arrows = 27, callouts = 18; the Dark deck is 2 lower from slide 12 on.
