.PHONY: doctor test brand previews catalog package clean

doctor:
	python3 -m eratrace doctor

test:
	pytest -v

brand:
	python3 -m eratrace brand --out assets/brand

catalog:
	python3 -m eratrace catalog --rebuild --write-doc docs/VISUAL_CATALOG.md

previews:
	python3 -m eratrace gallery --out assets/previews

package:
	python3 installers/package_release.py --out dist

clean:
	rm -rf .eratrace_cache .eratrace_tmp build dist __pycache__ .pytest_cache
