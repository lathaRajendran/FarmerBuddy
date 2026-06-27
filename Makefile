.PHONY: install playground

install:
	uv sync

playground:
	uv run agents-cli playground --port 18088
