#!/usr/bin/env bash
set -euo pipefail
src=$(cd "$(dirname "$0")" && pwd)
mode=${1:-local}
root=${2:-"$src/../.evidencias/tarea-04"}
mkdir -p "$root"
root=$(cd "$root" && pwd)
project="$root/proyecto-$mode"
mkdir -p "$project"
cp -r "$src"/{scripts,config} "$project/"
if [[ $mode == local ]]; then
    cd "$project"
    exec bash scripts/demostracion.sh local
fi
if [[ $mode != slurm ]]; then
    printf 'Usa local o slurm.\n' >&2
    exit 2
fi
upstream="$root/slurm-docker-cluster"
commit=9001503b42e7277c7ff45c08aeecdb6427474d68
[[ $(git -C "$upstream" rev-parse HEAD) == "$commit" ]]

export BIOINFO04_PROYECTO="$project" COMPOSE_PROJECT_NAME=bioinfo04
export BIOINFO04_BASE=${BIOINFO04_BASE:-/home/user/micromamba/envs/bioinfo}
export BIOINFO04_TOOLS=${BIOINFO04_TOOLS:-"$src/../.evidencias/entornos-cache/herramientas"}
BIOINFO04_TOOLS=$(cd "$BIOINFO04_TOOLS" && pwd)
export BIOINFO04_SLURM_IMAGE='giovtorres/slurm-docker-cluster@sha256:ee71a838fb4195d4f6380ea75c3c782ed8268240e811f83a16c4a0498e12f110'
export BIOINFO04_DB_IMAGE='mariadb:12@sha256:4aaf88b3106382c8c18e49f0cec60267be618fc22f858c4503afb2a2555afed3'
umask 077
if [[ ! -s $root/docker.env ]]; then
    printf 'MYSQL_PASSWORD=%s\n' "$(openssl rand -hex 20)" > "$root/docker.env"
fi
compose=(docker compose --env-file "$root/docker.env" --project-directory "$upstream" -p bioinfo04
    -f "$upstream/docker-compose.yml" -f "$src/compose.practica.yaml")
set -x
"${compose[@]}" config --services
"${compose[@]}" up -d --wait --wait-timeout 240 --no-build mysql slurmdbd slurmctld cpu-worker
"${compose[@]}" ps
"${compose[@]}" exec -T -w /data/practica_fastq slurmctld bash scripts/demostracion.sh slurm
"${compose[@]}" ps
