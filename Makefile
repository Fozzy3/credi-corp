setup:
	uv sync

lab:
	uv run jupyter lab

profile:
	uv run python -m hack.profile $(FILE)

test:
	uv run pytest

deck:
	npx -y @marp-team/marp-cli deck/pitch.md -o deck/pitch.pdf --allow-local-files

web-data:
	uv run python -m hack.web data/dataset_start web/data.js

web: web-data
	xdg-open web/index.html

deck-html:
	npx -y @marp-team/marp-cli deck/pitch.md -o deck/pitch.html --allow-local-files

.PHONY: setup lab profile test deck deck-html web web-data decision

decision:
	uv run python -m hack.decision
