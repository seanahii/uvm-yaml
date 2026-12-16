PYTHON ?= python3
RUN = PYTHONPATH=src $(PYTHON)
BUILD = build

.PHONY: install test spec copy bswap clean

install:
	$(PYTHON) -m pip install -r requirements.txt

test:
	$(RUN) -m unittest discover -s tests -v

spec: | $(BUILD)
	$(RUN) src/asm.py examples/spec_tests.yaml $(BUILD)/spec.bin --test

copy: | $(BUILD)
	$(RUN) src/asm.py examples/copy_array.yaml $(BUILD)/copy.bin
	$(RUN) src/vm.py $(BUILD)/copy.bin $(BUILD)/copy.xml 0:14
	cat $(BUILD)/copy.xml

bswap: | $(BUILD)
	$(RUN) src/asm.py examples/bswap_test.yaml $(BUILD)/bswap.bin
	$(RUN) src/vm.py $(BUILD)/bswap.bin $(BUILD)/bswap.xml 0:8
	cat $(BUILD)/bswap.xml

$(BUILD):
	mkdir -p $(BUILD)

clean:
	rm -rf $(BUILD)
