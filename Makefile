PYTHON ?= python3
MEMORY8 := research/level_brief_v1/memory8
MEMORY2_2 := research/level_brief_v1/memory2_2

.PHONY: check-memory8 build-v3-memory-4 build-v3-memory-8b build-v3-memory-8c build-v3-memory-8d
.PHONY: check-v3-memory-4 check-v3-memory-8b check-v3-memory-8c check-v3-memory-8d
.PHONY: build-v3-memory-2-2 check-v3-memory-2-2

check-memory8:
	$(PYTHON) -B $(MEMORY8)/check.py

build-v3-memory-4:
	$(PYTHON) -B $(MEMORY8)/prepare.py A

build-v3-memory-8b:
	$(PYTHON) -B $(MEMORY8)/prepare.py B

build-v3-memory-8c:
	$(PYTHON) -B $(MEMORY8)/prepare.py C

build-v3-memory-8d:
	$(PYTHON) -B $(MEMORY8)/prepare.py D

check-v3-memory-4:
	$(PYTHON) -B $(MEMORY8)/check.py A

check-v3-memory-8b:
	$(PYTHON) -B $(MEMORY8)/check.py B

check-v3-memory-8c:
	$(PYTHON) -B $(MEMORY8)/check.py C

check-v3-memory-8d:
	$(PYTHON) -B $(MEMORY8)/check.py D

build-v3-memory-2-2:
	$(PYTHON) -B $(MEMORY2_2)/prepare.py

check-v3-memory-2-2:
	$(PYTHON) -B $(MEMORY2_2)/check.py
