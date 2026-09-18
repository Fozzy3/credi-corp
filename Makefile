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

deck-html:
	npx -y @marp-team/marp-cli deck/pitch.md -o deck/pitch.html --allow-local-files

.PHONY: setup lab profile test deck deck-html
