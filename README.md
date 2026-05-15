# Wallhaven Collection Downloader

Download all wallpapers from your Wallhaven collections with async downloads, rate limiting, and automatic folder organization.

---

## Features

- Downloads every wallpaper from all your collections
- Async downloads for better speed
- Handles Wallhaven API rate limits
- Skip existing files
- Organizes wallpapers into collection folders

---

## Requirements

- Python 3.11+
- [uv](https://docs.astral.sh/uv/)

Install uv if you don't already have it:

```bash
curl -LsSf https://astral.sh/uv/install.sh | sh
```

---

## Setup

Clone the repo:

```bash
git clone https://github.com/Martk0s/wallhaven-downloader
cd wallhaven-downloader
```

Create a `.env` file:

```env
WALLHAVEN_USERNAME=your_username
WALLHAVEN_API_KEY=your_api_key
```

Install dependencies:

```bash
make install
```

---

## Run

```bash
make run
```

Wallpapers will be downloaded to:

```text
~/Pictures/Wallpapers
```

Each collection gets its own folder.

---

## Available Commands

```bash
make install   # create venv + install deps
make run       # run downloader
make clean     # remove caches + venv
```
