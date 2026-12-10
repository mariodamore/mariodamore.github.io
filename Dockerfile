# Jekyll in a container, matching GitHub Pages (Jekyll 3.9.x via github-pages gem).
# Adapted from https://jogendra.dev/dockerize-your-jekyll-site-for-local-development
FROM docker.io/ruby:3.2-slim

ENV LANG=C.UTF-8 \
    LC_ALL=C.UTF-8 \
    DEBIAN_FRONTEND=noninteractive

RUN apt-get update && apt-get install -y \
    build-essential \
    git \
    && rm -rf /var/lib/apt/lists/*

WORKDIR /usr/src/app

# Match the bundler available for the github-pages gem set
ENV BUNDLER_VERSION=2.3.26
RUN gem install bundler:$BUNDLER_VERSION

# Copy only dependency files for better layer caching
COPY Gemfile Gemfile.lock* ./

# Warm up the dependency layers at build time (bundle_cache volume covers the rest)
RUN bundle install || true

COPY docker-entrypoint.sh /usr/local/bin/docker-entrypoint.sh
RUN chmod +x /usr/local/bin/docker-entrypoint.sh

EXPOSE 4000

ENTRYPOINT ["docker-entrypoint.sh"]
CMD ["bundle", "exec", "jekyll", "serve", "--host", "0.0.0.0", "--livereload", "--force_polling"]
