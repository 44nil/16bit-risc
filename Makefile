# Makefile for the 16-bit RISC Processor Simulation

# Compiler
PYTHON = python3

# Targets
all: run-tests

run: 
	$(PYTHON) simulator2.py

run-tests:
	$(PYTHON) -m unittest test_program.py

clean:
	@echo "Cleaning up..."
	@find . -type f -name "*.pyc" -delete
	@find . -type d -name "__pycache__" -exec rm -rf {} +

.PHONY: all run run-tests clean
