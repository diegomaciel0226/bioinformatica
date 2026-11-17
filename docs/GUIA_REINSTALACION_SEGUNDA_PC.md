# Guía de reinstalación — Programación Bioinformática

**Objetivo:** preparar una segunda PC con Windows desde cero, clonar el repositorio existente y seguir las 10 prácticas en VS Code + Codex + Ubuntu (WSL2). Esta guía se basa en la configuración que ya funcionó en la primera PC. No crea un repositorio nuevo.

**Repositorio existente (privado):** https://github.com/diegomaciel0226/bioinformatica

## 0. Qué se instala y dónde

| Programa | Se instala en | Propósito |
|---|---|---|
| WSL2 + Ubuntu | Windows / distribución Linux | Terminal Linux para las prácticas |
| VS Code | Windows | Editor; se conecta a Ubuntu con la extensión WSL |
| Extensión WSL de Microsoft | VS Code | Abre la carpeta de Ubuntu sin instalar otro VS Code |
| Extensión Codex de OpenAI | VS Code | Asistencia y trabajo sobre los archivos del repositorio |
| Docker Desktop | Windows | Motor de contenedores, compartido con Ubuntu por WSL Integration |
| Git, GitHub CLI (`gh`) | Ubuntu | Clonar, crear commits, pull/push |
| Micromamba | Ubuntu | Instalar herramientas bioinformáticas desde `environment.yml` |
| FastQC, SAMtools, BCFtools, BLAST+, etc. | Entorno `bioinfo` en Ubuntu | Análisis genómico |

**No instalar Docker Engine mediante `sudo apt install docker.io` dentro de WSL cuando se use Docker Desktop.** No hace falta Ubuntu en dual boot ni instalar una segunda copia de VS Code dentro de Ubuntu.

## 1. Comprobar requisitos iniciales

- Windows 10/11 compatible, permisos de administrador y virtualización habilitada en BIOS/UEFI (Administrador de tareas > Rendimiento > CPU > Virtualización).
- Conexión a internet, espacio libre para Docker y paquetes bioinformáticos (recomendado reservar al menos 40–60 GB si se usarán datos genómicos).
- Acceso a la cuenta de GitHub autorizada para el repositorio privado.
- La segunda PC **no** necesitará copiar la carpeta de Micromamba desde la primera: recrearemos el entorno a partir de Git.

## 2. Instalar WSL2 y Ubuntu (PowerShell como administrador)

```powershell
wsl --install -d Ubuntu
```

Reiniciar Windows cuando sea necesario; abrir **Ubuntu** y crear nombre de usuario y contraseña de Linux. Al escribir la contraseña no se muestran caracteres.

Comprobación desde PowerShell:

```powershell
wsl --update
wsl --list --verbose
```

Ubuntu debe aparecer con `VERSION 2`. Si es versión 1:

```powershell
wsl --set-version Ubuntu 2
```

Si la descarga de Ubuntu falla, probar `wsl --install --web-download -d Ubuntu`.

Documentación: https://learn.microsoft.com/es-es/windows/wsl/install

## 3. Preparar Ubuntu (terminal Ubuntu, NO PowerShell)

```bash
sudo apt update
sudo apt upgrade -y
sudo apt install -y git curl wget ca-certificates gnupg unzip zip build-essential jq tree htop dos2unix graphviz
git --version
```

Configurar Git con **tus propios** valores:

```bash
git config --global user.name "TU_USUARIO"
git config --global user.email "TU_EMAIL_GITHUB"
git config --global init.defaultBranch main
git config --global core.autocrlf input
```

En Linux se utiliza el Git instalado dentro de Ubuntu, aunque Windows tenga otro Git instalado.

## 4. Instalar VS Code y conectarlo a WSL

- Descargar e instalar VS Code en Windows: https://code.visualstudio.com/download
- Extensión **WSL** (Microsoft): https://marketplace.visualstudio.com/items?itemName=ms-vscode-remote.remote-wsl
- Extensión **Python** (Microsoft): https://marketplace.visualstudio.com/items?itemName=ms-python.python
- Extensión **Codex** (OpenAI): https://marketplace.visualstudio.com/items?itemName=OpenAI.chatgpt
- Opcional: extensión Docker de Microsoft.

Después de clonar el repositorio (paso 7), abrir VS Code desde Ubuntu con `code .`. La esquina inferior izquierda debe indicar `WSL: Ubuntu`. En la terminal integrada, `pwd` debe comenzar con `/home/...`, no con `/mnt/c/...`.

**Nota de experiencia:** el panel **Chat / Copilot** de VS Code no es necesariamente **Codex**. Verificar que la extensión sea de OpenAI e iniciar sesión con la cuenta correspondiente. Algunas extensiones requieren **Install in WSL: Ubuntu**.

Documentación: https://code.visualstudio.com/docs/remote/wsl

## 5. Instalar Docker Desktop en Windows

Descargar: https://www.docker.com/products/docker-desktop/

1. Abrir Docker Desktop y comprobar que usa **WSL 2 backend**.
2. En la interfaz actual, entrar a **Settings > WSL integration** (o Settings > Resources > WSL Integration en interfaz clásica).
3. Activar la distribución **Ubuntu** en *Enable integration with additional distros*.
4. Elegir **Apply & Restart** y dejar Docker Desktop abierto.

Comprobar **desde Ubuntu**:

```bash
docker --version
docker compose version
docker run --rm hello-world
```

Se espera `Hello from Docker!`.

### Error que ya ocurrió en la primera PC
**Síntoma:** Docker Desktop mostraba el backend WSL2, pero Ubuntu respondía `Command 'docker' not found`.

**Causa:** faltaba activar la integración específica con Ubuntu.

**Solución:** activar Settings > WSL integration > Ubuntu > Apply & Restart. Si persiste, cerrar VS Code y terminales WSL, ejecutar en **PowerShell**:

```powershell
wsl --shutdown
```

Volver a abrir Ubuntu y ejecutar las tres pruebas. **No instalar `docker.io` para “arreglarlo”.**

Documentación: https://docs.docker.com/desktop/features/wsl/

## 6. Instalar GitHub CLI e iniciar sesión (Ubuntu)

Primero intentar:

```bash
sudo apt update
sudo apt install -y gh
gh --version
```

Si el paquete no está disponible o se requiere el repositorio oficial:

```bash
sudo mkdir -p -m 755 /etc/apt/keyrings
wget -qO- https://cli.github.com/packages/githubcli-archive-keyring.gpg | sudo tee /etc/apt/keyrings/githubcli-archive-keyring.gpg >/dev/null
sudo chmod go+r /etc/apt/keyrings/githubcli-archive-keyring.gpg
echo "deb [arch=$(dpkg --print-architecture) signed-by=/etc/apt/keyrings/githubcli-archive-keyring.gpg] https://cli.github.com/packages stable main" | sudo tee /etc/apt/sources.list.d/github-cli.list >/dev/null
sudo apt update
sudo apt install -y gh
```

Autenticación:

```bash
gh auth login
gh auth setup-git
gh auth status
```

Elegir GitHub.com, HTTPS e inicio de sesión mediante navegador. No pegar tokens o contraseñas dentro del repositorio.

Documentación: https://github.com/cli/cli/blob/trunk/docs/install_linux.md

## 7. Clonar el repositorio EXISTENTE (Ubuntu)

```bash
mkdir -p ~/proyectos
cd ~/proyectos
gh repo clone diegomaciel0226/bioinformatica
cd bioinformatica
code .
```

Alternativa con Git autenticado:

```bash
git clone https://github.com/diegomaciel0226/bioinformatica.git
```

**No ejecutar `git init`, `gh repo create`, ni `git remote add origin` en la segunda PC:** esas instrucciones solo sirvieron para crear el repositorio original en la primera.

Comprobar:

```bash
git remote -v
git status
ls -la
```

El archivo se llama exactamente **`environment.yml`**, no `enviroment.yml`.

## 8. Instalar Micromamba en Ubuntu

Instalador oficial:

```bash
"${SHELL}" <(curl -L https://micro.mamba.pm/install.sh)
```

Aceptar inicializar Bash, con rutas por defecto si no se necesita personalizar. Recargar la terminal:

```bash
source ~/.bashrc
micromamba --version
micromamba config set channel_priority strict
```

**Error real que ya ocurrió:** inmediatamente después de instalar se obtuvo `micromamba: command not found`. Se solucionó con `source ~/.bashrc` (o cerrando y abriendo la terminal). En la primera PC se verificó **Micromamba 2.10.0**.

Documentación: https://mamba.readthedocs.io/en/stable/installation/micromamba-installation.html

## 9. Restaurar dependencias científicas

Desde la carpeta del repositorio en **Ubuntu**:

```bash
cd ~/proyectos/bioinformatica
ls -l environment.yml
micromamba create -f environment.yml -y
micromamba activate bioinfo
```

Si el entorno `bioinfo` ya existe, no volver a crearlo: revisar `micromamba env update -n bioinfo -f environment.yml` o verificar las herramientas existentes.

Pruebas:

```bash
python --version
fastqc --version
samtools --version | head -n 2
bcftools --version | head -n 2
blastn -version
bedtools --version
```

**Resultados verificados en la primera PC (17-nov-2026):**
- Python 3.11.18
- FastQC 0.13.0
- SAMtools 1.25
- BCFtools 1.25
- BLAST+ 2.17.0+

Las versiones de la segunda PC pueden variar si la resolución de dependencias no está bloqueada. `environment.yml` define los paquetes y Python 3.11, pero **no garantiza versiones idénticas de todas las dependencias**. Si la reproducibilidad exacta se vuelve necesaria, añadir lockfile o versiones fijadas.

**Error real:** `YAML spec file 'environment.yml' not found`. La causa fue un archivo llamado `enviroment.yml` (sin “n”). Corregir el nombre y comprobar `pwd` y `ls` antes de reintentar.

## 10. Cómo usar Git, VS Code y Codex a diario

```bash
cd ~/proyectos/bioinformatica
git pull --ff-only
micromamba activate bioinfo
code .
```

- VS Code sigue instalado en Windows; los archivos, terminales y herramientas están en Ubuntu.
- Crear archivos en `~/proyectos/bioinformatica`, no en `C:\Users\...` o `/mnt/c/`, para minimizar errores de rendimiento y permisos.
- Revisar `git status` antes del commit.
- Guardar cambios: `git add <rutas>`, `git commit -m "mensaje"` y `git push`.
- En otra PC, antes de trabajar, ejecutar `git pull --ff-only`; hacer `git push` al terminar.
- No subir archivos FASTQ/BAM grandes, claves, `.env`, tokens o cachés. Revisar `.gitignore`.
- El archivo `AGENTS.md` guarda las instrucciones generales para Codex.
- La extensión Codex debe tener permisos para ejecutar comandos solo cuando los revises y autorices.

## 11. Herramientas específicas que se incorporarán por práctica

| Tarea | Tema | Adicionales / observaciones |
|---|---|---|
| 1 | Git | Git + GitHub; merges y rebase en repositorios de práctica independientes |
| 2 | Docker | Ejercicios de Docker, FastAPI/modelo ML según el PDF; construir imágenes según cada proyecto |
| 3 | Shell | Guía del profesor indica Google Colab; scripts pueden conservarse en Git |
| 4 | SLURM y FASTQ | Clúster SLURM con Docker, ART, FastQC, Trimmomatic; no instalar SLURM directamente en Windows |
| 5 | SAM/BAM | Simulación/alineamiento y SAMtools; herramientas puntuales según el PDF |
| 6 | Variant Calling | BWA/SAMtools, BCFtools, BEDTools y posibles datos sintéticos |
| 7 | Filtrado/anotación | VEP, SnpEff/SnpSift y referencias: descargar al llegar a la tarea, pueden ocupar mucho espacio |
| 8 | NCBI E-utilities | Python/Biopython, conexión a servicios NCBI |
| 9 | Genómica comparativa | BLAST+, E-utilities, Bash/Python y datos de coronavirus |
| 10 | Snakemake | Instalar Snakemake en entorno separado; usar Graphviz para DAG |

No es recomendable descargar ahora todos los genomas o cachés: primero revisar tamaños, versiones y requisitos de cada práctica. Los archivos de entrada grandes se recuperan por scripts con URLs documentadas; el código se mantiene en GitHub.

## 12. Diagnóstico rápido

Desde la terminal de Ubuntu abierta en VS Code:

```bash
echo "== WSL == "; uname -a
echo "== Git == "; git --version
echo "== GitHub == "; gh auth status
echo "== Docker == "; docker --version; docker compose version
echo "== Micromamba == "; micromamba --version
echo "== Entorno == "; micromamba run -n bioinfo python --version
echo "== FastQC == "; micromamba run -n bioinfo fastqc --version
echo "== Git remoto == "; git remote -v
echo "== Git estado == "; git status
```

**Preguntas que ya resolvimos:**
- **¿Instalar VS Code en Ubuntu?** No: solo Windows + extensión WSL, y abrir con `code .`.
- **¿Todas las tareas requieren WSL?** No, pero es el entorno principal recomendado por coherencia; la Tarea 3 usa Colab según el PDF.
- **¿El repositorio guarda los programas?** No. Guarda el código, configuraciones y scripts para reinstalarlos.
- **¿Puedo usar otra computadora?** Sí: instalar programas base, autenticar GitHub, clonar, recrear entorno y abrir VS Code.
- **¿`requirements.txt` es suficiente?** No para comandos como `bwa` o `samtools`; usamos `environment.yml` y Dockerfiles/Compose cuando corresponda.
- **¿Qué hacer si aparece error de permisos en GitHub?** Comprobar `gh auth status`, que la cuenta tenga acceso al repositorio privado y configurar `gh auth setup-git`.
- **¿Qué hacer si Docker no funciona en Ubuntu?** Primero WSL Integration; no instalar `docker.io` por duplicado.
- **¿Cambios desde otra sesión/GitHub?** Ejecutar `git pull --ff-only` antes de editar, especialmente si algún archivo fue actualizado remotamente.

## 13. Próximo paso en la primera PC: Tarea 1

Antes de iniciar la práctica, ejecutar `git status` y revisar la estructura del proyecto. El PDF del profesor **Tarea 1 - Git.pdf** incluye: (1) simulación individual de dos personas con ramas, (2) colaboración real de dos personas por GitHub con dos merges no fast-forward, y (3) rebase con integración fast-forward. Recomiendo crear repositorios separados para los ejercicios de historial y conservar evidencias en `tarea-01` dentro del repositorio principal. No hacer merges experimentales/rebase sobre el `main` de este repositorio principal.

Los pasos y criterios definitivos para la entrega deben seguir el PDF original.

## Enlaces oficiales
- WSL: https://learn.microsoft.com/es-es/windows/wsl/install
- VS Code: https://code.visualstudio.com/download
- VS Code WSL: https://code.visualstudio.com/docs/remote/wsl
- Docker Desktop: https://www.docker.com/products/docker-desktop/
- Docker en WSL2: https://docs.docker.com/desktop/features/wsl/
- Git: https://git-scm.com/
- GitHub CLI: https://cli.github.com/
- Micromamba: https://mamba.readthedocs.io/en/stable/installation/micromamba-installation.html
- Codex IDE: https://developers.openai.com/codex/ide/
