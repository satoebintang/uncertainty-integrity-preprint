TEXBIN := /Library/TeX/texbin
PDFLATEX := $(if $(wildcard $(TEXBIN)/pdflatex),$(TEXBIN)/pdflatex,pdflatex)
BIBTEX := $(if $(wildcard $(TEXBIN)/bibtex),$(TEXBIN)/bibtex,bibtex)

.PHONY: pdf clean

pdf:
	$(PDFLATEX) -interaction=nonstopmode main.tex
	$(BIBTEX) main
	$(PDFLATEX) -interaction=nonstopmode main.tex
	$(PDFLATEX) -interaction=nonstopmode main.tex
	$(PDFLATEX) -interaction=nonstopmode main.tex

clean:
	rm -f *.aux *.bbl *.blg *.log *.out *.toc *.fdb_latexmk *.fls main.pdf audit.pdf

.PHONY: arxiv
arxiv: pdf
	PATH="$(TEXBIN):$$PATH" python3 ../tools/build_arxiv.py

.PHONY: audit
audit:
	$(PDFLATEX) -halt-on-error -interaction=batchmode audit.tex
	$(BIBTEX) audit
	$(PDFLATEX) -halt-on-error -interaction=batchmode audit.tex
	$(PDFLATEX) -halt-on-error -interaction=batchmode audit.tex
	$(PDFLATEX) -halt-on-error -interaction=batchmode audit.tex
	! grep -Ei 'undefined|multiply defined|Overfull|Rerun to get' audit.log
	mkdir -p ../release
	cp audit.pdf ../release/literature-audit.pdf
