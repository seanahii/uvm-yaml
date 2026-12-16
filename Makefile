PYTHON ?= python3
RUN = PYTHONPATH=src $(PYTHON)
BUILD = build

.PHONY: install test spec copy bswap task demo clean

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

task: | $(BUILD)
	$(RUN) src/asm.py examples/task/vector_1.yaml $(BUILD)/vector_1.bin
	$(RUN) src/vm.py $(BUILD)/vector_1.bin $(BUILD)/vector_1.xml 0:15
	$(RUN) src/asm.py examples/task/vector_2.yaml $(BUILD)/vector_2.bin
	$(RUN) src/vm.py $(BUILD)/vector_2.bin $(BUILD)/vector_2.xml 100:114
	$(RUN) src/asm.py examples/task/vector_3.yaml $(BUILD)/vector_3.bin
	$(RUN) src/vm.py $(BUILD)/vector_3.bin $(BUILD)/vector_3.xml 500:527
	cat $(BUILD)/vector_1.xml

demo: spec copy bswap task

$(BUILD):
	mkdir -p $(BUILD)

clean:
	rm -rf $(BUILD)
