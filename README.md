# Encode Script Template

Template project untuk encoding video menggunakan **VapourSynth** dan **vsjetpack** ecosystem, dengan manajemen dependensi menggunakan **uv** (by Astral).

## Prerequisites

1. **Python 3.12+** - Download dari [python.org](https://www.python.org/downloads/)
2. **uv** - Install dengan PowerShell:
   ```powershell
   powershell -ExecutionPolicy ByPass -c "irm https://astral.sh/uv/install.ps1 | iex"
   ```
3. **VapourSynth** - Install secara global dari [VapourSynth releases](https://github.com/vapoursynth/vapoursynth/releases)
4. **VapourSynth Plugins** - Install plugin yang diperlukan:
   - [vs-mlrt](https://github.com/AmusementClub/vs-mlrt) (untuk DPIR, dll)

## Setup

```powershell
# Clone repository
git clone <your-repo-url>
cd encode-script-template

# Install dependencies
uv sync
```

## Project Structure

```
encode-script-template/
├── pyproject.toml          # Main project configuration
├── src/
│   └── ExampleProject/     # Example encode project
│       ├── config.ini      # muxtools config
│       └── 01.py           # Episode encode script
└── README.md
```

## Usage

### Preview dengan VSPreview

```powershell
uv run vspreview src/ExampleProject/01.py
```

### Encode

```powershell
uv run python src/ExampleProject/01.py
```

## Membuat Project Baru

1. Copy folder `src/ExampleProject/` ke folder baru (misal: `src/MyAnime/`)
2. Edit `config.ini` dengan nama show dan output settings
3. Edit `01.py` dengan source path dan filter chain yang sesuai
4. Duplicate untuk episode lain (`02.py`, `03.py`, dst.)

## Dependencies

Semua package menggunakan git latest dari repository JET (Jaded Encoding Thaumaturgy):

| Package | Purpose |
|---------|---------|
| vapoursynth | Video processing framework |
| vsjetpack | Meta-package untuk VS ecosystem |
| muxtools | Muxing utilities |
| vsmuxtools | VS-specific muxing tools |
| vspreview | Video preview GUI |
| lvsfunc | Filtering utilities |
| vodesfunc | Descale dan upscale utilities |

## License

GPL-3.0
