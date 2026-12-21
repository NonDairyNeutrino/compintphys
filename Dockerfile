# syntax=docker/dockerfile:1
#
# Everything needed to read and run "Computational Introductory Physics":
#   * the rendered book, served on port 8000
#   * JupyterLab on port 8888 with one ready-to-run notebook per chapter
#   * Julia with the book's pinned packages already installed and precompiled
#
# The book and notebooks are rendered by CI (or locally, see README) and copied in
# from ./_book; this file does not render anything.
#
# The slow steps are independent stages, so BuildKit runs them at the same time:
#   julia-env   Julia packages, installed and precompiled, plus the Jupyter kernel
#   python-env  JupyterLab in a virtual environment
#   runtime     the two combined (everything except the book; CI builds this
#               stage while the book renders, so the final stage only adds the book)
#   (default)   runtime + the rendered book and the reader's notebooks
#
#   docker run --rm -p 127.0.0.1:8000:8000 -p 127.0.0.1:8888:8888 \
#       -v compintphys-work:/home/physics/work ghcr.io/nondairyneutrino/compintphys
FROM julia:1.13 AS base
ENV DEBIAN_FRONTEND=noninteractive
RUN apt-get update \
 && apt-get install -y --no-install-recommends python3 python3-venv ca-certificates \
 && rm -rf /var/lib/apt/lists/* \
 && useradd --create-home --uid 1000 --shell /bin/bash physics

# --- Julia: the book's pinned environment, precompiled, and the Jupyter kernel ---
# The exported notebooks create a temporary environment with exactly these versions;
# in the image they are pointed at this one instead (see scripts/localize_notebooks.py).
FROM base AS julia-env
USER physics
WORKDIR /home/physics
COPY --chown=physics Project.toml Manifest.toml /home/physics/compintphys/
COPY --chown=physics src/ /home/physics/compintphys/src/
RUN julia --project=/home/physics/compintphys -e 'using Pkg; Pkg.instantiate(); Pkg.precompile()' \
 && julia --project=/home/physics/compintphys -e 'using Plots, FFTW'
# The Julia kernel for JupyterLab (named julia-1.13, as the notebooks expect). It must
# share this stage's depot: merging separate depots discards IJulia's precompiled cache
# and every notebook then spends two minutes recompiling when its kernel starts.
RUN julia -e 'using Pkg; Pkg.add("IJulia"); using IJulia; installkernel("Julia")'

# --- Python: JupyterLab ---
FROM base AS python-env
USER physics
WORKDIR /home/physics
RUN python3 -m venv /home/physics/venv \
 && /home/physics/venv/bin/pip install --no-cache-dir jupyterlab

# --- Everything except the book ---
FROM base AS runtime
USER physics
WORKDIR /home/physics
ENV PATH=/home/physics/venv/bin:$PATH \
    JUPYTER=/home/physics/venv/bin/jupyter
COPY --from=python-env --chown=physics /home/physics/venv /home/physics/venv
COPY --from=julia-env --chown=physics /home/physics/.julia /home/physics/.julia
COPY --from=julia-env --chown=physics /home/physics/.local /home/physics/.local
COPY --from=julia-env --chown=physics /home/physics/compintphys /home/physics/compintphys
COPY --chown=physics docker/entrypoint.sh /home/physics/entrypoint.sh
RUN mkdir -p /home/physics/work

# --- The image: the rendered book and the reader's notebooks ---
FROM runtime
LABEL org.opencontainers.image.source="https://github.com/NonDairyNeutrino/compintphys" \
      org.opencontainers.image.description="Computational Introductory Physics: the book, Julia, and JupyterLab" \
      org.opencontainers.image.licenses="CC0-1.0"
COPY --chown=physics _book/ /home/physics/book/
# The reader's notebooks: the book's downloadable notebooks, with the setup cell
# pointed at the environment installed above instead of a fresh temporary one
# (otherwise every first run re-resolves and precompiles the packages for minutes).
COPY --chown=physics scripts/localize_notebooks.py /tmp/localize_notebooks.py
RUN python3 /tmp/localize_notebooks.py /home/physics/book/notebooks /home/physics/notebooks \
 && rm /tmp/localize_notebooks.py
VOLUME /home/physics/work
EXPOSE 8000 8888
ENTRYPOINT ["/home/physics/entrypoint.sh"]
