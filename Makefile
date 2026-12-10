.PHONY: help build rebuild build-site up serve down logs clean
.DEFAULT_GOAL := help

build: ## Build the Docker image
	podman-compose build

rebuild: ## Rebuild Docker image from scratch
	podman-compose build --no-cache

build-site: ## Build the Jekyll site into _site/ (as GitHub Pages would)
	podman run --rm --name jekyll-mariodamore-build -v "$$(pwd):/usr/src/app" -w /usr/src/app jekyll-mariodamore:latest bundle exec jekyll build

up: ## Start Jekyll server in Docker, on http://localhost:4000
	podman-compose up

serve: up ## Alias for 'up' - Start Jekyll server in Docker

down: ## Stop and remove Docker containers
	podman-compose down

logs: ## View Jekyll container logs (follow mode)
	podman-compose logs -f jekyll

clean: ## Stop containers and remove the bundle cache volume
	podman-compose down -v

#################################################################################
# Self Documenting Commands                                                     #

help: ## Show help. Only lines with ": ##" will show up!
	@awk -F':[[:space:]]*.*## ' '/^[a-zA-Z0-9_.-]+ *:.*## / {printf "\033[36m%-20s\033[0m %s\n", $$1, $$2}' $(MAKEFILE_LIST)
