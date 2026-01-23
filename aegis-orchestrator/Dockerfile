# Use a Rust base image
FROM rust:latest as builder

# Set the working directory
WORKDIR /app

# Copy Cargo.toml and Cargo.lock (if you have one)
COPY Cargo.toml .
COPY Cargo.lock .

# Copy your source code
COPY src ./src

# Build the release binary
RUN cargo build --release

# Use a smaller base image for the final stage
FROM debian:bookworm-slim

# Install ca-certificates for HTTPS
RUN apt-get update && apt-get install -y ca-certificates && rm -rf /var/lib/apt/lists/*

# Set the working directory
WORKDIR /app

# Copy the built binary from the builder stage
COPY --from=builder /app/target/release/aegis-orchestrator .

# Copy the .env file template (if needed for runtime configuration)
# COPY .env.template ./.env

# Expose any necessary ports (if your orchestrator had an HTTP interface, for example)
# EXPOSE 8080

# Run the application
CMD ["./aegis-orchestrator"]