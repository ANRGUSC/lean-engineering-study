.PHONY: all figures clean

ROOT_DIR := ../..
FIG_DIR := ../shared/figures
FIG_SENTINELS := $(FIG_DIR)/fig_trajectory.pdf $(FIG_DIR)/fig_eligibility_composition.pdf $(FIG_DIR)/fig_conditional_adoption.pdf
FIG_DEPS := $(ROOT_DIR)/artifacts/unified_15cat_panel.json $(ROOT_DIR)/artifacts/lean_eligibility_t2.json $(ROOT_DIR)/src/generate_figures.py

all: main.pdf

$(FIG_SENTINELS): $(FIG_DEPS)
	cd $(ROOT_DIR) && uv run python -m src.generate_figures

figures:
	cd $(ROOT_DIR) && uv run python -m src.generate_figures

main.pdf: main.tex ../shared/references.bib $(FIG_SENTINELS)
	latexmk -pdf -interaction=nonstopmode main.tex

clean:
	latexmk -C
