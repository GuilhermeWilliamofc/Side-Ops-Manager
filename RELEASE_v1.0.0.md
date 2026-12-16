🌐 **Available in:** 🇺🇸 [English](RELEASE_v1.0.0.md) | 🇧🇷 [Português (Brasil)](RELEASE_v1.0.0.pt-BR.md)

# Side Ops Manager v1.0.0

**Initial Release - December 15, 2026**

Addon side ops manager for Metal Gear Solid V: The Phantom Pain with Infinite Heaven.

## 🎯 What It Is

Side Ops Manager solves MGSV's save mission limit issue when you have many addon side ops installed. It lets you choose which missions Infinite Heaven should register, keeping everything within `TppDefine.QUEST_MAX`.

## ✨ Features

### Side Ops Management
- ✅ Full overview of all installed addon side ops
- ✅ Individual enabling/disabling of missions
- ✅ Displays mission names and descriptions extracted from `.mgsv` files
- ✅ Advanced search (ID, name, description, location, category, pack)
- ✅ Automatic limit calibration via `ih_log.txt`
- ✅ Interdependent group detection (prevents `"SortByFlags ... Activable==nil"` bugs)

### Conflict Detector & Fixer
- ✅ Pre-installation ID conflict checking
- ✅ Compares across multiple `.mgsv` files and already installed side ops
- ✅ Detects duplicate missions using different IDs
- ✅ Automatic renumbering to free IDs (default range: `30360–30399`)
- ✅ Generates fixed `.mgsv` files with:
  - Renumbered IDs
  - Recalculated text hashes (all languages)
  - Updated `metadata.xml`
- ✅ Preserves original files untouched

### Interface
- ✅ English (default) and Brazilian Portuguese UI support, automatically saving your last chosen language
- ✅ Light and dark themes
- ✅ Adjustable font size
- ✅ MGSV-themed background and icon
- ✅ Resizable panels
- ✅ Full-text tooltips
- ✅ Preferences saved automatically

## 📦 Release Files

### Download

Choose one of the options below:

#### Option 1: Standalone Executable (Recommended)
**📥 `SideOpsManager.exe`** — Does not require Python
- Full graphical interface
- Ready to use
- Size: ~XX MB

#### Option 2: Source Code
**📥 Source code (zip/tar.gz)** — For developers
- Requires Python 3.8+ and dependencies
- Includes all project files

---

## 📋 Requirements

### For the Executable (`SideOpsManager.exe`)
- ✅ Windows 7 or later
- ✅ Metal Gear Solid V: The Phantom Pain
- ✅ Infinite Heaven mod installed
- ❌ **Does NOT require Python**

### For Source Code
- Python 3.8 or higher
- PyQt5 >= 5.15.11
- Pillow >= 10.0.0
- Metal Gear Solid V: The Phantom Pain
- Infinite Heaven mod installed

## 🚀 Installation

### Using the Executable (Easiest)

1. **Download the executable:**
   - Download `SideOpsManager.exe` from this release page

2. **Patch Infinite Heaven:**
   - Back up `MGS_TPP\mod\modules\InfQuest.lua`
   - Replace it with the `InfQuest.lua` included in the release

3. **Run:**
   - Double-click `SideOpsManager.exe`
   - Done!

### Using Source Code

1. **Download the source code:**
   - Download `Source code (zip)` or clone the repository

2. **Install dependencies:**
   ```bash
   pip install -r requirements.txt
   ```

3. **Patch Infinite Heaven:**
   - Back up `MGS_TPP\mod\modules\InfQuest.lua`
   - Replace it with the included `InfQuest.lua`

4. **Run:**
   ```bash
   python side_ops_manager.py
   ```
   Or use `iniciar.bat` on Windows

## 📖 Basic Usage

1. Set your `MGS_TPP\mod` folder and `.mgsv` files location
2. Click `"Calibrate from ih_log.txt..."` to automatically adjust the limit
3. Uncheck the side ops you don't want active until `"Over limit"` reaches `0`
4. Click `"Save disabled list"`
5. Restart the game

## 🔍 Conflict Checking

Before installing new side op packs:

1. Open `"Conflicts / Change ID..."`
2. Select the `.mgsv` files you want to install
3. Check the result:
   - **GREEN** = Safe to install normally
   - **RED** = Conflicts detected, generate fixed version
   - **ORANGE** = Duplicate warning or partial check
4. If conflicts exist, click `"Generate fixed .mgsv"`
5. Install the fixed files via Snakebite

## 🐛 Known Issues

- Saved progress for renumbered missions is lost (a renumbered mission counts as a new mission)
- Some files inside `.mgsv` packs may still reference the old ID (the program will warn you)
- The `InfQuest.lua` patch must be reapplied whenever you update Infinite Heaven

## ⚠️ Warnings

- **ALWAYS back up** your files before using
- Test renumbered side ops in-game after installation
- Check `ih_log.txt` after saving to confirm there are no errors

## 🛠️ Technical Notes

- Uses the exact same text hashing algorithms as MGSV
- Supports 8 mission text languages (`eng`, `fre`, `ger`, `ita`, `jpn`, `por`, `rus`, `spa`)
- Disabled list saved to `MGS_TPP\mod\quests\ih_disabled_quests.lua`
- Automatic backup saved to `ih_disabled_quests_backup.txt`

## 🙏 Credits & Acknowledgments

- **Infinite Heaven mod** — The included `InfQuest.lua` is a modified version of the original mod
- GUI built with PyQt5

---

**First stable release — Tested with multiple addon side op packs**

To report bugs or suggest improvements, open an issue in the repository.
