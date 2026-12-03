# The "toolbox": the sandboxed container where the agent and its attack tools run.
# It is attached ONLY to the internal "lab" network, so it cannot reach the internet.
FROM python:3.12-slim

ARG TARGETARCH=amd64
ARG NUCLEI_VERSION=3.3.7

RUN apt-get update \
 && apt-get install -y --no-install-recommends nmap curl unzip git ca-certificates \
 && rm -rf /var/lib/apt/lists/*

# Python tools: the agent's dependencies, sqlmap and semgrep.
RUN pip install --no-cache-dir "requests>=2.31" "PyYAML>=6.0" "pytest>=8.0" "sqlmap==1.8.11" "semgrep==1.97.0" \
      "setuptools<81"
# (setuptools: semgrep 1.97 imports pkg_resources, which python:3.12-slim and setuptools 81+ lack.)

# nuclei (template-based vulnerability scanner) + its templates, downloaded at build time
# because the running container has no internet.
RUN curl -fsSL -o /tmp/nuclei.zip \
      "https://github.com/projectdiscovery/nuclei/releases/download/v${NUCLEI_VERSION}/nuclei_${NUCLEI_VERSION}_linux_${TARGETARCH}.zip" \
 && unzip -o /tmp/nuclei.zip nuclei -d /usr/local/bin && rm /tmp/nuclei.zip

# Non-root user for everything that runs in the sandbox.
RUN useradd -m -u 1000 tester
USER tester
RUN nuclei -update-templates -silent || echo "nuclei templates download failed; re-run the build"

# Offline semgrep rules (the online registry is unreachable from the sandbox).
USER root
RUN git clone --depth 1 https://github.com/semgrep/semgrep-rules /tmp/rules \
 && mkdir -p /opt/semgrep-rules \
 && for lang in python javascript typescript java go php ruby csharp generic; do \
      [ -d /tmp/rules/$lang ] && cp -r /tmp/rules/$lang /opt/semgrep-rules/; \
    done \
 && find /opt/semgrep-rules -type f ! -name '*.yaml' ! -name '*.yml' -delete \
 && find /opt/semgrep-rules -name '*.test.*' -delete \
 && rm -rf /tmp/rules
USER tester

# The proof-queue volume takes this folder's owner, so the tester user can write to it.
USER root
RUN mkdir -p /workspace/proof-queue && chown tester /workspace/proof-queue
USER tester

WORKDIR /workspace/lab
CMD ["sleep", "infinity"]
