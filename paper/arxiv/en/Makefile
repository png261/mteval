MAIN = main

CONTENT = ../../content/en

.PHONY: pdf clean arxiv

pdf:
	latexmk -pdf $(MAIN).tex

clean:
	latexmk -C $(MAIN).tex
	rm -rf arxiv-src mteval-arxiv.tar.gz

# Source bundle for the arXiv upload: one folder with the .bbl, without the ../../content paths and the LaTeX comments.
arxiv: pdf
	rm -rf arxiv-src && mkdir arxiv-src
	cp -R $(CONTENT)/sections $(CONTENT)/tables $(CONTENT)/figures $(CONTENT)/macros.tex $(CONTENT)/body.tex $(MAIN).bbl arxiv-src/
	sed -e 's|\\def\\input@path{{../../content/en/}}||' -e 's|{../../content/en/}{../../content/vi/}|{./}|' -e 's|../../content/references|references|' $(MAIN).tex > arxiv-src/$(MAIN).tex
	find arxiv-src -name '*.tex' -exec perl -i -ne 'next if /^\s*%/; s/(?<!\x5c)%.*$$/%/; print' {} +
	tar czf mteval-arxiv.tar.gz -C arxiv-src .
