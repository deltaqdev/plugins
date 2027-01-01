# Commands for working on the project.
set shell := ["bash", "-cu"]

version := "1.4.0"
target := env_var_or_default("TARGET", "debug")

default:
    @just --list

# Build the program.
build profile=target:
    cargo build --profile {{profile}}

test: build
    cargo test --all

[private]
clean:
    rm -rf dist

release tag=version: clean test
    echo "tagging {{tag}}"
