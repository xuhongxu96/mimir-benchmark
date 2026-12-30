# The default benchmark image plus C-Reduce. The compilers every macrobenchmarks/c oracle names
# come from the base image, so C-Reduce is measured against exactly what the other reducers see.
FROM cnsun/perses:perses_part_54_name_clang_trunk

USER root
# Debian 10 left the regular mirrors at its end of life; its packages now live in the archive.
RUN echo 'deb http://archive.debian.org/debian buster main' > /etc/apt/sources.list \
  && apt-get -o Acquire::Check-Valid-Until=false update \
  && apt-get install -y --no-install-recommends creduce \
  && rm -rf /var/lib/apt/lists/*
USER coq
