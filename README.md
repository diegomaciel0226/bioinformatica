# Programación Bioinformática

Repositorio privado para organizar las 10 prácticas de Programación Bioinformática.

## Entorno
- Windows 11 + Ubuntu en WSL2
- VS Code + Codex
- Docker Desktop integrado con WSL2
- Micromamba para herramientas científicas

## Reutilizar el proyecto en otra computadora
1. Instalar WSL2, Ubuntu, VS Code y Docker Desktop.
2. Activar Docker Desktop > Settings > Resources > WSL integration > Ubuntu.
3. Dentro de Ubuntu, instalar Git, GitHub CLI y Micromamba.
4. Iniciar sesión: `gh auth login` y `gh auth setup-git`.
5. Clonar este repositorio: `gh repo clone diegomaciel0226/bioinformatica`.
6. Entrar a su carpeta: `cd bioinformatica`.
7. Instalar dependencias: `micromamba create -f environment.yml -y`.
8. Activar entorno: `micromamba activate bioinfo`.
9. Abrir VS Code conectado a Ubuntu: `code .`.

> Importante: en otra computadora NO volver a ejecutar `git init` ni `gh repo create`.

La guía completa está en `docs/GUIA_REINSTALACION_SEGUNDA_PC.md`.

## Organización
Cada práctica tiene su carpeta. Los datos genómicos voluminosos y entornos de ejecución no se versionan.

El [estado de las prácticas 03 a 10](docs/ESTADO_TAREAS_03_10.md) reúne los resultados y las instrucciones para el aula. El [índice de entregables](entregables/README.md) identifica los PDF y ZIP disponibles en Git y las rutas locales de los originales.
