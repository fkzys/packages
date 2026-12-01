PREFIX    = /usr
DESTDIR   =
PYTHON   ?= python3

.PHONY: install uninstall test

install:
	install -Dm755 fetch $(DESTDIR)$(PREFIX)/bin/fetch

uninstall:
	rm -f $(DESTDIR)$(PREFIX)/bin/fetch

test:
	$(PYTHON) -m pytest tests/ -v
