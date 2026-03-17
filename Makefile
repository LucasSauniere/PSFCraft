.PHONY: build test clean

pre-build:
	cp README.md docs/index.md
	cp LICENSE.md docs/
	cp -r images docs/
	cp notebooks/*.ipynb docs/
	mkdir -p public/webui
	cp webui/psfcraft-webui.html public/webui/index.html

build: clean pre-build
	mkdocs build

test: clean pre-build
	mkdocs build --strict --verbose

clean:
	rm -rf public/*

