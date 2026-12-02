# Regenerate every results file and audit the repository.
#
# Each results file is produced through `osaudit run`, which records its
# provenance (command, inputs + sha256, git commit, time anchor) in the file.
# `osaudit run` refuses to run on a tree with uncommitted changes, so commit
# first, then `make all`, then commit the regenerated results/.
#
# The instruments use only the Python standard library; the full run is < 1 s.

OSAUDIT      ?= osaudit
PYTHON       ?= python3
OSAUDIT_NOW  ?= 2026-12-02T00:00:00Z
export OSAUDIT_NOW

RESULTS = results/prisma.json results/agreement.json results/search2.json results/quality.json

SEARCH1 = data/raw/search1/identification.json data/raw/search1/duplicates.csv
SCREEN  = data/screening/TA_screening_log_All_Records.csv data/screening/FT_screening_log_All_Records.csv

.PHONY: all demo verify check clean

## all: regenerate every results file with provenance (one target per paper artifact)
all: $(RESULTS)

results/prisma.json: scripts/prisma_counts.py $(SEARCH1) $(SCREEN)
	$(OSAUDIT) run --input data/raw/search1 --input data/screening -o $@ -- $(PYTHON) scripts/prisma_counts.py

results/agreement.json: scripts/agreement.py $(SCREEN)
	$(OSAUDIT) run --input data/screening -o $@ -- $(PYTHON) scripts/agreement.py

results/search2.json: scripts/search2_counts.py data/raw/search2/candidates.json data/raw/search2/selected_academic.json
	$(OSAUDIT) run --input data/raw/search2 -o $@ -- $(PYTHON) scripts/search2_counts.py

results/quality.json: scripts/quality.py data/extraction/included.json
	$(OSAUDIT) run --input data/extraction -o $@ -- $(PYTHON) scripts/quality.py

## demo: fast smoke run - the full run is already < 1 s, so demo == all
demo: all

## verify: run every osaudit static check (must exit 0 for arXiv endorsement Gate 5)
verify:
	$(OSAUDIT)

## check: print the numbers without provenance (no git/osaudit needed), for a quick look
check:
	@echo "== prisma =="    ; $(PYTHON) scripts/prisma_counts.py
	@echo "== agreement ==" ; $(PYTHON) scripts/agreement.py
	@echo "== search2 =="   ; $(PYTHON) scripts/search2_counts.py
	@echo "== quality =="   ; $(PYTHON) scripts/quality.py

## clean: remove generated results
clean:
	rm -f $(RESULTS)
