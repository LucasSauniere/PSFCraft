.PHONY: build test clean

pre-build:
	cp README.md docs/index.md
	cp -r images docs/

build: clean pre-build
	mkdocs build

test: clean pre-build
	mkdocs build --strict --verbose

clean:
	rm -rf public/*

