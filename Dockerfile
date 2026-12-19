# Wisecow application image
# Wisecow is a small shell-based web app (wisecow.sh) that serves a
# fortune-cookie message rendered by cowsay over a TCP socket (port 4499).
FROM ubuntu:22.04

# Install runtime dependencies: cowsay renders the message, fortune-mod
# provides the quotes, netcat-openbsd provides the listening socket.
RUN apt-get update \
    && apt-get install -y --no-install-recommends cowsay fortune-mod netcat-openbsd \
    && rm -rf /var/lib/apt/lists/*

WORKDIR /app

# Copy the application source (wisecow.sh from https://github.com/nyrahul/wisecow)
COPY wisecow.sh /app/wisecow.sh
RUN chmod +x /app/wisecow.sh

# Wisecow listens on port 4499
EXPOSE 4499

CMD ["bash", "/app/wisecow.sh"]
