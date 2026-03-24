.PHONY: help build serve test clean pre-build

# ── Help ─────────────────────────────────────────────────────────────────────
help:
	@echo "PSFCraft documentation build targets"
	@echo ""
	@echo "  make serve        Live-reload dev server (http://127.0.0.1:8000)"
	@echo "  make build        Build static site → public/"
	@echo "  make test         Strict build — aborts on any warning"
	@echo "  make clean        Remove generated files"
	@echo "  make pre-build    Copy assets into docs/ (run automatically)"

# ── Assets sync ──────────────────────────────────────────────────────────────
pre-build:
	@# Extract README up to (not including) the Installation section
	awk '/^## Installation/{exit} {print}' README.md > docs/index.md
	@# Fix GitHub-relative links that don't work under MkDocs
	sed -i 's|docs/webui\.md|webui.md|g' docs/index.md
	sed -i 's|docs/images/|images/|g' docs/index.md
	cp LICENSE.md docs/
	@# Copy tutorial notebooks into docs/tutorials/
	@mkdir -p docs/tutorials
	@if [ -d notebooks ]; then \
		cp notebooks/01_introduction.ipynb docs/tutorials/ 2>/dev/null || true; \
		cp notebooks/02_getting_started.ipynb docs/tutorials/ 2>/dev/null || true; \
		cp notebooks/03_aperture_and_pupil.ipynb docs/tutorials/ 2>/dev/null || true; \
		cp notebooks/04_wavefront_aberrations.ipynb docs/tutorials/ 2>/dev/null || true; \
		cp notebooks/05_encircled_energy.ipynb docs/tutorials/ 2>/dev/null || true; \
		cp notebooks/06_polychromatic_psf.ipynb docs/tutorials/ 2>/dev/null || true; \
		cp notebooks/07_psf_generation_pipeline.ipynb docs/tutorials/ 2>/dev/null || true; \
		echo "Tutorial notebooks copied to docs/tutorials/"; \
	fi
	@# Copy legacy notebook for backward-compat links
	@if [ -d notebooks ]; then \
		cp notebooks/Introduction_PSFCraft.ipynb docs/ 2>/dev/null || true; \
	fi

# ── Build targets ─────────────────────────────────────────────────────────────
serve: pre-build
	mkdocs serve

build: clean pre-build
	mkdocs build

test: clean pre-build
	mkdocs build --strict --verbose

# ── Clean ─────────────────────────────────────────────────────────────────────
clean:
	rm -rf public/*

