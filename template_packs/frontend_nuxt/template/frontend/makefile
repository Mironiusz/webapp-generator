.PHONY: install prepare lint format typecheck deps deadcode security audit test test-integration happy-path check full-check run

COMPOSE ?= docker compose -f ../docker-compose.yml
COLOR_ARGS = $(if $(MAKE_TERMOUT),,-e NO_COLOR=1)
TEST_RUN = $(COMPOSE) run --rm --build $(COLOR_ARGS) frontend-test

-include ../.env

install:
	npm ci

prepare:
	npx nuxt prepare

lint: prepare
	npx eslint . --max-warnings 0
	npx prettier --check .

format: prepare
	npx eslint . --fix
	npx prettier --write .

typecheck:
	npx nuxt typecheck

deps: prepare
	npx knip --dependencies

deadcode: prepare
	npx knip --production --include files,exports,types

security: prepare
	npx eslint . --config eslint.security.config.mjs --max-warnings 0

audit:
	npm audit

test:
	$(TEST_RUN)

test-integration:
	$(TEST_RUN) npx vitest run --project integration

happy-path:
	$(TEST_RUN) npx vitest run --project happy-path

check: lint typecheck deps

full-check: lint typecheck deps deadcode security audit test

run: .env.local ../.env
	npx nuxt dev --dotenv .env.local --port $(FRONTEND_PORT)
