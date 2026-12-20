.PHONY: pdf

PANDOC_IMAGE = pandoc/latex:3.14
TEXLIVE_IMAGE = texlive/texlive:latest
RUN = docker run --rm --network none -v "$(CURDIR):/thesis" -w /thesis

export MSYS_NO_PATHCONV = 1

pdf:
	$(RUN) --entrypoint sh $(PANDOC_IMAGE) -c "mkdir -p build && pandoc --defaults latex/pandoc.yaml"
	$(RUN) -e TEXINPUTS=./latex: $(TEXLIVE_IMAGE) latexmk -pdf -silent -halt-on-error -outdir=build build/praca.tex
