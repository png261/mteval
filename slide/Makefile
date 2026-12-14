MAIN = main

.PHONY: pdf clean

pdf:
	latexmk -xelatex $(MAIN).tex

clean:
	latexmk -C $(MAIN).tex
