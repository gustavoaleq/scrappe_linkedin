PY?=python

install:
	$(PY) -m pip install -r requirements.txt
	$(PY) -m playwright install chromium

run:
	$(PY) -m app.cli --usernames $(usernames) --companies $(companies) --cookies-json $(cookies)

run-usernames:
	$(PY) -m app.cli --usernames $(usernames) --cookies-json $(cookies)

run-companies:
	$(PY) -m app.cli --companies $(companies) --cookies-json $(cookies)

gui:
	$(PY) -m app.gui

help:
	@echo "Targets: install, run, run-usernames, run-companies, gui"
	@echo "Usage examples:"
	@echo "  make run usernames=johndoe,janedoe companies=google cookies=./cookies.json"
	@echo "  make run-usernames usernames=johndoe cookies=./cookies.json"
	@echo "  make run-companies companies=google,microsoft cookies=./cookies.json"
