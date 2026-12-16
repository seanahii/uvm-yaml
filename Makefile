PYTHON ?= python3
RUN = PYTHONPATH=src $(PYTHON)
BUILD = build

.PHONY: install test spec clean

install:
	$(PYTHON) -m pip install -r requirements.txt

test:
	$(RUN) -m unittest discover -s tests -v

spec: | $(BUILD)
	$(RUN) src/asm.py examples/spec_tests.yaml $(BUILD)/spec.bin --test

$(BUILD):
	mkdir -p $(BUILD)

clean:
	rm -rf $(BUILD)
