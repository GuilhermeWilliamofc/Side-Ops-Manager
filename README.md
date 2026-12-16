<div align="center">

<img src="images/side_ops_manager_logo.png" alt="Side Ops Manager Logo" width="200"/>

# Side Ops Manager

[![Latest Version](https://img.shields.io/github/v/release/GuilhermeWilliamofc/Side-Ops-Manager?include_prereleases&color=brightgreen)](https://github.com/GuilhermeWilliamofc/Side-Ops-Manager/releases)
[![Total Downloads](https://img.shields.io/github/downloads/GuilhermeWilliamofc/Side-Ops-Manager/v1.0.0/total?color=brightgreen&label=downloads)](https://github.com/GuilhermeWilliamofc/Side-Ops-Manager/releases)
[![License: MIT](https://img.shields.io/badge/license-MIT-brightgreen)](https://github.com/GuilhermeWilliamofc/side_ops_manager/blob/main/LICENSE)

🌐 **Available in:** 🇺🇸 [English](README.md) | 🇧🇷 [Português (Brasil)](README.pt-BR.md)

Addon side ops manager for Metal Gear Solid V: The Phantom Pain with Infinite Heaven.

</div>

![Menu - Light Mode](screenshots/menu_light_mode_english.png)

## Context & Problem

Metal Gear Solid V: The Phantom Pain has a hard save-file limit on the total number of registered Side Ops (`TppDefine.QUEST_MAX`, typically 250 slots, with vanilla Side Ops already occupying up to slot 168 — leaving around **81 addon slots**).

When you install more addon Side Ops via Snakebite than fit inside that limit:
- Infinite Heaven registers only the first missions up to `QUEST_MAX` (ordered by quest ID), while the remaining ones are ignored or fail with `ERROR QUEST_MAX` (`questIndex>TppDefine.QUEST_MAX`).
- Without a manager, the only way to play the remaining missions is a tedious manual loop: finish the first batch, uninstall `.mgsv` packs in Snakebite, rebuild/reapply your game mods, install the next batch, and repeat every time you want to rotate missions.

**How Side Ops Manager solves this:**
- It uses a lightweight patch in `InfQuest.lua` that reads a list of quests to skip from `MGS_TPP\mod\quests\ih_disabled_quests.lua`.
- You keep **all** of your `.mgsv` addon packs installed in Snakebite. Whenever you want to choose which missions appear in-game, just check/uncheck them in the app (staying within `QUEST_MAX`) and click **"Save disabled list"**.
- Disabled missions are skipped when the game loads — **no Snakebite uninstall or mod rebuild required** — and the patch even preserves your saved completion state for disabled quests so re-enabling them later restores your progress.

## What It Does

Side Ops Manager lets you choose which addon side ops Infinite Heaven should register, staying within MGSV's save mission limit (`TppDefine.QUEST_MAX`).

**Key features:**

- View and manage all installed addon side ops
- Display mission names and descriptions extracted directly from `.mgsv` files (in any of the 8 game-supported languages)
- Search by ID, name, description, location, category, and pack
- Detect and resolve ID conflicts across packs
- Automatically renumber conflicting side ops
- Multilingual interface (English by default or Brazilian Portuguese, with your last choice saved automatically)
- Dark/light theme interface with adjustable font size
- Detect interdependent mission groups (prevents bugs like `"SortByFlags ... Activable==nil"`)

![Menu - Dark Mode](screenshots/menu_dark_mode_english.png)

## Conflict Detector

The tool includes an advanced ID conflict checker:

### No conflicts
![Checker - No Conflicts](screenshots/side_op_no_conflicts_english.png)

### Conflicts detected
![Checker - Conflicts Found](screenshots/side_op_conflicts_english.png)

The system:
- Compares IDs across `.mgsv` files before installation
- Detects duplicate missions that use different IDs
- Automatically renumbers to the next available ID (default range: `30360–30399`)
- Recalculates all text hashes across all languages
- Generates fixed `.mgsv` files without modifying the originals
- Automatically updates `metadata.xml`

## Download and Installation

### Option 1: Standalone Executable (Recommended)

**Fastest and easiest — does not require Python**

1. **Download the executable:**
   - Go to the [Releases](https://github.com/GuilhermeWilliamofc/Side-Ops-Manager/releases) page
   - Download `SideOpsManager.exe` from the latest release

2. **Patch Infinite Heaven:**
   - Back up `MGS_TPP\mod\modules\InfQuest.lua`
   - Replace it with the `InfQuest.lua` included in the release
   - This modified file reads the disabled side ops list from `MGS_TPP\mod\quests\ih_disabled_quests.lua`

3. **Run:**
   - Double-click `SideOpsManager.exe`
   - Ready to use!

### Option 2: Run from Source

**For developers or users who prefer running via Python**

**Requirements:**
- Python 3.8 or higher
- PyQt5 >= 5.15.11
- Pillow >= 10.0.0

**Installation:**

1. **Clone the repository:**
```bash
git clone https://github.com/GuilhermeWilliamofc/Side-Ops-Manager.git
cd Side-Ops-Manager
```

2. **Install dependencies:**
```bash
pip install -r requirements.txt
```

3. **Patch Infinite Heaven:**
   - Back up `MGS_TPP\mod\modules\InfQuest.lua`
   - Replace it with the `InfQuest.lua` included in this repository

**Run:**
```bash
python side_ops_manager.py
```
Or use `iniciar.bat` on Windows.

## Usage

1. **Launch the program** (executable or Python script)

2. **Configure paths:**
   - **MGS_TPP\mod folder:** Select your game's `mod` folder (which contains the `quests` subfolder).
   - **.mgsv folders / files:** Keep the original `.mgsv` mod files you downloaded on your PC (for example, in a dedicated mods folder) and point this field to that folder or files.
     > [!NOTE]
     > **Why keep the `.mgsv` files?** This option is used exclusively to read extra metadata about each Side Op — **mission title, description, and source `.mgsv` pack name** — from the `.lng2` language blocks inside the `.fpk` archives of each `.mgsv` (since Snakebite packs them into `.dat` files upon installation). If you leave this field empty or delete the `.mgsv` files, the manager still works, but it can only read what exists in `MGS_TPP\mod\quests\*.lua`: you will only see the ID, an internal `(unnamed) <fpk_name>` fallback, location, and category, with **blank Description and Pack columns**.

3. **Calibrate the limit:**
   - Click `"Calibrate from ih_log.txt..."` and select your `ih_log.txt` file
   - The program will automatically adjust the first addon slot and `QUEST_MAX`

4. **Manage side ops:**
   - Uncheck the missions you don't want active
   - The `"Over limit"` counter shows how many missions need to be disabled
   - Use `"Disable over-limit quests"` for automatic adjustment
   - Click `"Save disabled list"`

5. **Restart the game:**
   - Check `ih_log.txt` to confirm: you should see `"disabled by ih_disabled_quests"` and no `"ERROR QUEST_MAX"`

### Checking for Conflicts

1. Click `"Conflicts / Change ID..."`
2. Select the `.mgsv` files you plan to install
3. The program will display:
   - **GREEN:** No conflicts, safe to install normally
   - **RED:** Conflicts detected, generate the fixed version
   - **ORANGE:** Partial check or duplicate missions found
4. For conflicts, adjust the suggested IDs if needed
5. Click `"Generate fixed .mgsv"` and choose an output folder
6. Install the new files via Snakebite

## Advanced Features

### Interdependent Groups (Do Not Partially Disable Pack Series)

> [!WARNING]
> **Avoid disabling only part of a multi-mission pack or series.** Some Side Ops are queried together as a group by Infinite Heaven or mod scripts (via `TppQuest.IsCleard`). A classic example is the **`rlc_revenge_`** series (`rlc_revenge_q30325`–`q30329`): if you remove only some missions from the active list while leaving others enabled, the game receives `nil` for the missing quests and prints `"SortByFlags ... Activable==nil"` errors on screen.

- Side Ops Manager automatically enforces **all-or-nothing** toggling, loading, and saving on known interdependent groups (such as `rlc_revenge_`).
- If another addon pack triggers `"SortByFlags ... Activable==nil"` after you disable part of it, run **"Calibrate from ih_log.txt..."**: the tool detects `IsCleard ...: nil` entries in `ih_log.txt` and automatically re-enables those queried quests so you can disable other standalone Side Ops instead.

### Customizable Interface

- Switch the UI language between **English** (default) and **Português (Brasil)** (separate from the `.mgsv` mission text language selector)
- Toggle between dark and light mode
- Adjust the font size
- Drag the splitter handle to resize panels
- Hover over names/descriptions to view the full text
- Preferences are saved automatically to `side_ops_manager.json`

## File Structure

```
side_ops_manager/
├── side_ops_manager.py       # Main program
├── qt_interface.py           # PyQt5 GUI
├── i18n.py                   # UI translations (EN / PT-BR)
├── InfQuest.lua              # Patched InfQuest.lua for Infinite Heaven
├── requirements.txt          # Python dependencies
├── iniciar.bat               # Windows launcher shortcut
├── images/                   # Visual assets
│   ├── side_ops_manager_logo.png
│   ├── icon.ico
│   ├── background_light_mode.png
│   └── background_dark_mode.png
└── screenshots/              # Documentation screenshots
```

## Technical Notes

- Mission names and descriptions are extracted from `.mgsv` files using the exact same text hashes as the game
- The disabled side ops list is written to `MGS_TPP\mod\quests\ih_disabled_quests.lua`
- A backup is saved as `ih_disabled_quests_backup.txt`
- Save progress for renumbered missions is reset (a renumbered mission counts as a new mission)

## Supported Locations

The program recognizes and displays readable names for the following MGSV locations:

- Central Africa (MAFR)
- Afghanistan (AFGH)
- Mother Base (MTBS)
- Savannah / MG Survive (SSAV)
- Guantánamo (GNTN)
- Cyprus (CYPR)
- Old Mother Base (OMBS)
- Mother Base Quarantine (MBQF)
- And more...

## Important Warnings

- Always back up your files before using the program
- The `InfQuest.lua` patch must be reapplied if you update Infinite Heaven
- Test renumbered side ops in-game after installation
- Some files inside `.mgsv` packs may still reference the old ID (the program will warn you)

## License

This project is licensed under the MIT License — see the [LICENSE](LICENSE) file for details.

## Credits

- **Infinite Heaven mod** — The included `InfQuest.lua` is a modified version of the original mod
- GUI built with PyQt5
