MAIN = main

.PHONY: pdf clean arxiv

pdf:
	latexmk -pdf $(MAIN).tex

clean:
	latexmk -C $(MAIN).tex

# Source bundle for arXiv upload (arXiv needs the .bbl, not only the .bib)
arxiv: pdf
	tar czf mteval-arxiv.tar.gz $(MAIN).tex $(MAIN).bbl references.bib sections tables figures
