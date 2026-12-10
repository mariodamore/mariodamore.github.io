#!/bin/bash
set -e

# Ensure gems match the mounted Gemfile (the bundle cache volume can lag behind)
bundle check || bundle install

exec "$@"
