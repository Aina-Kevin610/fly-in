GREEN  := \033[0;32m
NC     := \033[0m
RED    := \033[0;31m
MAPS	?= maps/maps/easy/01_linear_path.txt

run: install
	venv/bin/python3 fly_in.py $(MAPS) --capacity-info

debug: install
	venv/bin/python3 -m pdb fly_in.py $(MAPS)

install: venv/bin/python3
	@echo "$(GREEN)installing all dependencies...$(NC)"
	@venv/bin/pip install -r requirements.txt > /dev/null 2>&1

venv/bin/python3:
	@echo "$(GREEN)creating a virtual environement...$(NC)"
	@python3 -m venv venv > /dev/null 2>&1

lint:
	@echo "$(GREEN)checking lint...$(NC)"
	venv/bin/flake8 .
	venv/bin/mypy . --warn-return-any \
		--warn-unused-ignores --ignore-missing-imports \
		--disallow-untyped-defs --check-untyped-defs


clean:
	@echo "$(RED)Cleanning...$(NC)"
	@rm -rf __pycache__ .vscode .mypy_cache __pycache__ venv > /dev/null 2>&1

.PHONY: install run debug clean lint
