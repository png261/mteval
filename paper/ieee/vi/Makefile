MAIN = main
CONTENT = ../../content/vi

.PHONY: pdf clean arxiv

pdf:
	latexmk -pdf $(MAIN).tex

clean:
	latexmk -C $(MAIN).tex
	rm -rf arxiv-src

# Source bundle for arXiv upload: arXiv needs one flat folder and the .bbl, so copy the shared content
# next to main.tex and drop the ../../content paths.
arxiv: pdf
	rm -rf arxiv-src && mkdir arxiv-src
	cp -R $(CONTENT)/sections $(CONTENT)/tables $(CONTENT)/figures $(CONTENT)/macros.tex $(CONTENT)/body.tex ../../content/references.bib $(MAIN).bbl arxiv-src/
	sed -e 's|\\def\\input@path{{../../content/vi/}}||' -e 's|{../../content/vi/}|{./}|' -e 's|../../content/references|references|' $(MAIN).tex > arxiv-src/$(MAIN).tex
	# Strip LaTeX comments (provenance notes, server paths, names): arXiv publishes the .tex sources.
	find arxiv-src -name '*.tex' -exec perl -i -ne 'next if /^\s*%/; s/(?<!\\)%.*$$/%/; print' {} +
	tar czf mteval-arxiv.tar.gz -C arxiv-src .
