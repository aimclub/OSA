# OSA: OPEN-SOURCE ADVISOR

<p align="center">

<img src="./docs/images/osa_logo_h.PNG" width="600">
</p>

<p align="center">

[![Acknowledgement ITMO](https://raw.githubusercontent.com/aimclub/open-source-ops/43bb283758b43d75ec1df0a6bb4ae3eb20066323/badges/ITMO_badge.svg)](https://itmo.ru/)
[![Open-source-ops website](https://raw.githubusercontent.com/aimclub/open-source-ops/7de1e1321389ec177f236d0a5f41f876811a912a/badges/open--source--ops-black.svg)](https://aimclub.github.io/open-source-ops/)
[![License](https://img.shields.io/badge/License-BSD%203--Clause-blue.svg)](https://opensource.org/licenses/BSD-3-Clause)
[![CI Pipeline](https://github.com/aimclub/OSA/actions/workflows/ci.yml/badge.svg)](https://github.com/aimclub/OSA/actions/workflows/ci.yml)
[![PyPi](https://badge.fury.io/py/osa_tool.svg)](https://badge.fury.io/py/osa_tool)
[![OSA-improved](https://img.shields.io/badge/improved%20by-OSA-yellow)](https://github.com/aimclub/OSA)
[![Telegram Chat](https://img.shields.io/badge/Telegram-group-blue)](https://t.me/OSA_helpdesk)
</p>

<p>Built with:</p>
<p>
 <img src="https://img.shields.io/badge/Python-3776AB.svg?style=BadgeStyleOptions.DEFAULT&logo=Python&logoColor=white" alt="Python">
 <img src="https://img.shields.io/badge/Docker-2496ED.svg?style=BadgeStyleOptions.DEFAULT&logo=Docker&logoColor=white" alt="Docker">
 <img src="https://img.shields.io/badge/GitHub%20Actions-2088FF.svg?style=BadgeStyleOptions.DEFAULT&logo=GitHub-Actions&logoColor=white" alt="GitHub%20Actions">
 <img src="https://img.shields.io/badge/AIOHTTP-2C5BB4.svg?style=BadgeStyleOptions.DEFAULT&logo=AIOHTTP&logoColor=white" alt="AIOHTTP">
 <img src="https://img.shields.io/badge/OpenAI-412991.svg?style=BadgeStyleOptions.DEFAULT&logo=OpenAI&logoColor=white" alt="OpenAI">
 <img src="https://img.shields.io/badge/Pydantic-E92063.svg?style=BadgeStyleOptions.DEFAULT&logo=Pydantic&logoColor=white" alt="Pydantic">
</p>

---

## Overview

OSA (Open-Source-Advisor) is a LLM-based tool for improving the quality of scientific open source projects and helping
create them from scratch.
It automates the generation of README, different levels of documentation, CI/CD scripts, etc.
It also generates advices and recommendations for the repository.

---

## How it works?

Here is a short video:

[![Watch the video](./docs/images/osa_preview.png)](https://www.youtube.com/watch?v=LDSb7JJgKoY)

---

## Table of contents

- [Core features](#core-features)
- [Installation](#installation)
- [Getting started](#getting-started)
- [MCP repository assessment](#mcp-repository-assessment)
- [Examples](#examples)
- [Documentation](#documentation)
- [Chat with developers: OSA_helpdesk](#chat-with-developers-osa_helpdesk)
- [Publications about OSA](#publications-about-osa)
- [Contributing](#contributing)
- [License](#license)
- [Acknowledgments](#acknowledgments)
- [Citation](#citation)

---

## Core features

1. **README file generation**: Automates the creation of a clear and structured README file for a repository, including
   projects based on research papers.

2. **Documentation generation**: Automatically generates docstrings for Python code.

3. **Automatic implementation of changes**: Clones the repository, creates a branch, commits and pushes changes, and
   creates a pull request with proposed changes.

4. **Various LLMs**: Use OSA with an LLM accessible via API (e.g., OpenAI, VseGPT, Ollama), a local server, or try
   an [osa_bot](https://osa.nsslab.onti.actcognitive.org/) hosted on ITMO servers.

5. **Workflow Generator**: Automatically generates customizable CI/CD workflows for Python repositories,
   including unit tests, code formatting, PEP 8 compliance checks, and PyPI publication.

6. **Repository-quality score**: Evaluates a repository against formal criteria such as a non-empty README and
   license file. The score is available as part of paper analysis with `--include-repository-quality`.

7. **Paper repository analysis**: The canonical `osa-tool --paper-analysis` mode extracts or resumes typed paper
   claims and verifies them against a repository. Formal repository-quality scoring is optional through
   `--include-repository-quality`. With `--delete-dir`, the command removes only a remote clone created by that
   invocation, never a user-supplied local repository.

---

## Installation

Install Open-Source-Advisor using one of the following methods:

**Using PyPi:**

```sh
pip install osa_tool
```

Install optional features when needed:

```sh
# PDF-to-claims extraction and evaluation utilities
pip install "osa_tool[paper-claims]"

# Add the optional local Marker parser
pip install "osa_tool[paper-claims,paper-claims-marker]"
```

The core package and remote PDF parsers support Python 3.11 and later. The optional Marker parser requires Python
3.11--3.14 because its dependency stack is not available for Python 3.15+.

**Build from source:**

1. Clone the Open-Source-Advisor repository:

```sh
git clone https://github.com/aimclub/OSA
```

1. Navigate to the project directory:

```sh
cd Open-Source-Advisor
```

1. Install the project dependencies:

**Using `pip`** &nbsp;
[<img align="center" src="https://img.shields.io/badge/Pip-3776AB.svg?style={badge_style}&logo=pypi&logoColor=white" />](https://pypi.org/project/pip/)

```sh
pip install -r requirements.txt
```

**Using `poetry`** &nbsp;
[<img align="center" src="https://img.shields.io/endpoint?url=https://python-poetry.org/badge/v0.json" />](https://python-poetry.org/)

```sh
poetry install 
```

For a source checkout with all optional feature sets:

```sh
poetry install --all-extras
```

**Using `docker`** &nbsp;
[<img align="center" src="https://img.shields.io/badge/Docker-2CA5E0.svg?style={badge_style}&logo=docker&logoColor=white" />](https://www.docker.com/)

```sh
docker build --build-arg GIT_USER_NAME="your-user-name" --build-arg GIT_USER_EMAIL="your-user-email" -f docker/Dockerfile -t {image-name} .
```

---

## Getting started

### Prerequisites

OSA requires Python 3.11 or higher.

OSA can be configured in two common ways:

```sh
# Subscription-backed Host LLM provider (api = "host")
export HOST_LLM_COMMAND=codex
export GIT_TOKEN=<your_git_token>

# OpenAI-compatible API provider (--api openai)
export OPENAI_API_KEY=<your_api_key>
export GIT_TOKEN=<your_git_token>
```

The Git token (GIT_TOKEN) may be omitted if you plan to work with a public repository without creating a fork (using the
--no-fork option). Instead of GIT_TOKEN, you can use GITHUB_TOKEN, GITLAB_TOKEN, or GITVERSE_TOKEN for GitHub, GitLab,
and Gitverse respectively. `AUTHORIZATION_KEY` is only needed when using Gigachat.

### Tokens

| Token name          | Description                                                                                                                                                                          | Mandatory |
|---------------------|--------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------|-----------|
| `GIT_TOKEN`         | Personal GitHub/GitLab/Gitverse token used to clone private repositories, access metadata, and interact with its API.                                                                | Yes       |
| `HOST_LLM_COMMAND`  | Logged-in Codex CLI command used by the subscription-backed `api = "host"` provider (`codex`).                                                                        | No        |
| `OPENAI_API_KEY`    | API key for accessing [OpenAI](https://platform.openai.com/docs/api-reference/introduction), [vsegpt](https://vsegpt.ru/Docs/API), and [openrouter](https://openrouter.ai/) providers through `--api openai`. | No        |
| `AUTHORIZATION_KEY` | API key for [gigachat](https://developers.sber.ru/portal/products/gigachat-api) provider                                                                                             | No        |
| `X-API-Key`         | API key for the [pepy.tech](https://pepy.tech/pepy-api) REST API, used to fetch Python package download statistics                                                                   | No        |

### Usage

Run Open-Source-Advisor using the following command:

**Using `pip`** &nbsp;
[<img align="center" src="https://img.shields.io/badge/Pip-3776AB.svg?style={badge_style}&logo=pypi&logoColor=white" />](https://pypi.org/project/pip/)

```sh
python -m osa_tool.run -r {repository} [--api {api}] [--base-url {base_url}] [--model {model_name}] [--attachment {article}] [--convert-notebooks {notebook_paths}]
```

To process an uploaded repository snapshot, pass its ZIP path to `--repository`.

```sh
osa-tool --repository ./project.zip --output ./results
```

OSA installs the working copy in `./results/project` and keeps the original ZIP by default. Add `--delete-zip` to
remove the original ZIP after installation. If cleanup fails, OSA logs a warning and continues with the installed copy.
ZIP files inside a project stay intact. If an archive contains only another ZIP at its root, OSA unwraps it. A sole
top-level folder becomes the project root when its name matches the archive stem or ends in `-main`, `-master`, or the
supplied branch suffix. Other folders retain their paths.
OSA ignores macOS archive metadata and embedded Git metadata. Extraction allows up to 100,000 entries and 2 GiB of
expanded data across 16 nested wrappers, with a 32 MiB central directory limit per archive.
The working copy starts with a fresh Git commit and supports local processing. Use a Git URL for publishing or a Git
checkout with history for `--based-on-date`.

**Using `docker`** &nbsp;
[<img align="center" src="https://img.shields.io/badge/Docker-2CA5E0.svg?style={badge_style}&logo=docker&logoColor=white" />](https://www.docker.com/)

```sh
docker run --env-file .env {image-name} -r {repository} [--api {api}] [--base-url {base_url}] [--model {model_name}] [--attachment {article}] [--convert-notebooks {notebook_paths}]
```

Docker runs default to the OpenAI-compatible API-key provider because the container cannot inherit a logged-in host command from the user's machine. Pass `--api host` only when the container has access to a host command or bridge.

The --attachment option enables you to choose a README template for a repository based on an article. You can provide
either a link to a PDF file of the article or a path to a local PDF file after the --attachment option. If you are using
Docker, ensure that you upload the PDF file to the OSA folder before building the image, then, specify the path as
/app/OSA/... or just use volume mounting to access the file.

The --generate-workflows option is intended to create customizable CI/CD pipelines for Python repositories. For detailed
documentation, see the [Workflow Generator README](./osa_tool/operations/codebase/workflow_generation/README.md).

### Configuration

| Flag                   | Description                                                                         | Default                        |
|------------------------|-------------------------------------------------------------------------------------|--------------------------------|
| `-r`, `--repository`   | Git repository URL, local Git checkout, or ZIP snapshot                            |                                |
| `-b`, `--branch`       | Branch name of the repository                                                       | Default branch                 |
| `--based-on-date`      | Analyse the repository version closest to the given date (forces no fork / no PR)   | `None`                         |
| `-o`, `--output`       | Path to the output directory                                                        | Current working directory      |
| `--api`                | LLM API service provider                                                            | `openai`                       |
| `--base-url`           | URL of the provider compatible with API OpenAI                                      | `https://openrouter.ai/api/v1` |
| `--model`              | Specific LLM model to use                                                           | `gpt-3.5-turbo`                |
| `--top-p`              | Nucleus sampling probability                                                        | `0.95`                         |
| `--temperature`        | Sampling temperature to use for the LLM output (0 = deterministic, 1 = creative).   | `0.05`                         |
| `--max-tokens`         | Maximum number of output tokens the model can generate in a single response         | `4096`                         |
| `--context-window`     | Total number of model context (Input + Output)                                      | `16385`                        |
| `--attachment`         | Path to a local PDF or .docx file, or a URL to a PDF resource                       | `None`                         |
| `-m`, `--mode`         | Operation mode for repository processing: `basic`, `auto` (default), or `advanced`. | `auto`                         |
| `--delete-dir`         | Enable deleting the downloaded repository after processing                          | `disabled`                     |
| `--delete-zip`         | Delete the source ZIP after installing its Git working copy                         | `disabled`                     |
| `--no-fork`            | Avoid create fork for target repository                                             | `False`                        |
| `--no-pull-request`    | Avoid create pull request for target repository                                     | `False`                        |
| `--artefacts-language` | Language for report generation                                                      | `English`                      |

Also OSA supports custom configuration via TOML files. Use the `--config-file` option to specify a path to custom
configuration file. If no custom configuration file is provided, OSA will use the default configuration.
A custom file only needs the keys you want to change: it is merged over the default configuration section by section,
and list values replace the defaults instead of being appended. Explicit CLI flags take precedence over the custom
file, which takes precedence over the defaults.

OSA uses the shared `[llm]` model settings unless a task-specific profile is configured. Task profiles fall back to the
shared settings when they do not override a value. The `--use-single-model` flag forces all tasks to use the shared
`[llm]` settings; omit it to allow task-specific profiles and model flags. Supported task model flags include
`--model-docstring`, `--model-readme`, `--model-general`, `--model-repository-quality`, `--model-paper-claims`, and
`--model-paper-verification`. There is no `--model-validation` option in the current CLI.

To learn how to work with the interactive CLI and view descriptions of all available keys, visit
the [CLI usage guide](./docs/scheduler/index.md).

---

## MCP repository assessment

`osa-mcp` is an optional, read-only MCP server for public GitHub repositories. It checks for a root README, license file,
and dependency manifest at a resolved commit, without running the regular OSA workflow or calling an LLM.

From a source checkout:

```sh
uv venv --python 3.11
uv pip install -e ".[mcp]"
uv run --no-project osa-mcp
```

Connect a Streamable HTTP client to `http://127.0.0.1:8000/mcp`. See the [MCP operator guide](./docs/mcp/index.md)
for bearer authentication, sample results, and local tests.

---

## Examples

Examples of generated README files are available in [examples](./examples).

URL of the GitHub/GitLab/Gitverse repository, LLM API service provider (*optional*) and Specific LLM model to use
(*optional*) are required to use the generator.

OSA supports the subscription-backed Host LLM provider directly. `HOST_LLM_COMMAND` currently expects the Codex CLI protocol; use the bridge or an API-backed provider when custom generation controls are required. Other providers are reached through
`--base-url` and `--api`: any OpenAI-compatible endpoint, GigaChat, a local Ollama server, or a
self-hosted REST endpoint. The provider is autodetected from the base URL, so `--api` is only needed
to override that.

Subscription-backed Host LLM:

```sh
export HOST_LLM_COMMAND=codex
python -m osa_tool.run -r https://github.com/aimclub/OSA --api host
```

OpenAI-compatible API key:

```sh
export OPENAI_API_KEY=<your_api_key>
python -m osa_tool.run -r https://github.com/aimclub/OSA --api openai --base-url https://api.openai.com/v1 --model gpt-4o
```

Local ITMO model:

```sh
python -m osa_tool.run -r https://github.com/aimclub/OSA --base-url [ITMO_MODEL_URL]
```  

For this API provider itmo model url must be specified in dotenv (ITMO_MODEL_URL=) or in the --base-url argument.

OpenAI:

```sh
python -m osa_tool.run -r https://github.com/aimclub/OSA --api openai
```

VseGPT:

```sh
python -m osa_tool.run -r https://github.com/aimclub/OSA --api openai --base-url https://api.vsegpt.ru/v1 --model openai/gpt-3.5-turbo
```

Openrouter:

```sh
python -m osa_tool.run -r https://github.com/aimclub/OSA --api openai --base-url https://openrouter.ai/api/v1 --model qwen/qwen3-30b-a3b-instruct-2507
```

Ollama:

```sh
python -m osa_tool.run -r https://github.com/aimclub/OSA --api ollama --base-url http://[YOUR_OLLAMA_IP]:11434 --model gemma3:27b
```

GigaChat:

```sh
export AUTHORIZATION_KEY=<your_authorisation_key>
python -m osa_tool.run -r https://github.com/aimclub/OSA --base-url https://gigachat.devices.sberbank.ru/api/v1 --model GigaChat
```

GigaChat is selected by the base URL, and its client carries its own endpoint. Sber signs its
certificates with the Russian Trusted Root CA, so install those certificates first or the token
exchange fails with an SSL error. See
[the GigaChat certificate guide](https://developers.sber.ru/docs/ru/gigachat/certificates).

---

## Documentation

Detailed description of OSA API is available [here](https://aimclub.github.io/OSA/).

---

## Chat with developers: OSA_helpdesk

In our Telegram chat [OSA_helpdesk](https://t.me/osa_helpdesk) you can ask questions about working with OSA and find the
latest news about the project.

---

## Publications about OSA

In English:

- [Automate Your Coding with OSA – ITMO-Made AI Assistant for Researchers](https://news.itmo.ru/en/news/14282/)

In Russian:

- [OSA: ИИ-помощник для разработчиков научного open source кода](https://habr.com/ru/companies/spbifmo/articles/906018/)

---

## Contributing

- **[Report Issues](https://github.com/aimclub/OSA/issues)**: Submit bugs found or log feature requests for the
  Open-Source-Advisor project.

---

## License

This project is protected under the BSD 3-Clause "New" or "Revised" License. For more details, refer to
the [LICENSE](./LICENSE) file.

---

## Acknowledgments

The project is supported as ITMO University Research Project in AI Initiative (RPAII).

OSA is tested by the members of [ITMO OpenSource](https://t.me/scientific_opensource) community. Useful content from
community
is available in [**Open-source-ops**](https://github.com/aimclub/open-source-ops)

Also, we thank [**Readme-ai**](https://github.com/eli64s/readme-ai)
for their code that we used as a foundation for our own version of README generator.

---

## Citation

If you use this software, please cite it as below.

### Simple format

    Nikitin N. et al. An LLM-Powered Tool for Enhancing Scientific Open-Source Repositories // Championing Open-source DEvelopment in ML Workshop@ ICML25.

### BibTeX format

```bibtex
    @inproceedings{nikitinllm,
    title={An LLM-Powered Tool for Enhancing Scientific Open-Source Repositories},
    author={Nikitin, Nikolay and Getmanov, Andrey and Popov, Zakhar and 
        Ulyanova Ekaterina and Aksenkin, Yaroslav and 
        Sokolov, Ilya and Boukhanovsky, Alexander},
    booktitle={Championing Open-source DEvelopment in ML Workshop@ ICML25}}
```

---
