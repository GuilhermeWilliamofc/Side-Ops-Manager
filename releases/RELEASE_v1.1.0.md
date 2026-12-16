🌐 **Available in:** 🇺🇸 [English](RELEASE_v1.1.0.md) | 🇧🇷 [Português (Brasil)](RELEASE_v1.1.0.pt-BR.md)

# Side Ops Manager v1.1.0

**Release Date - December 16, 2026**

Feature & usability update bringing full English interface support, automatic UI language persistence, table alignment polish, and bilingual documentation.

## ✨ What's New in v1.1.0

### 🌐 Full English & Brazilian Portuguese GUI Support
- ✅ **English is now the default interface language** when launching the program for the first time (or when no saved preference exists).
- ✅ **Dedicated `Interface:` selector** (`English` / `Português (Brasil)`) in the options bar — kept strictly separate from the **Mission text language** selector (which still controls the language used to read mission names and descriptions from `.mgsv` files).
- ✅ **Automatic language persistence:** your last chosen UI language is saved automatically as `"ui_lang"` in `side_ops_manager.json`, so you do not have to re-select it every time you open the app.
- ✅ **Instant live translation:** switching the UI language immediately updates all labels, buttons, filters, columns, tooltips, location names/descriptions, status messages, dialogs, and the **ID Conflicts / Change ID** window without restarting.
- ✅ Modular translation table added in `i18n.py`.

### 🎨 UI & Visual Polish
- ✅ Removed the unused left-side tree branch indentation gap at the start of the first column in both the main side ops table and the conflict checker table (`setRootIsDecorated(False)` and `setIndentation(0)`), aligning rows cleanly with column headers.

### 📚 Documentation
- ✅ **English is now the primary `README.md`**, with a quick language switcher (`🌐 Available in: 🇺🇸 English | 🇧🇷 Português (Brasil)`) linking to `README.pt-BR.md`.
- ✅ Added a **Context & Problem** section explaining the `TppDefine.QUEST_MAX` save-slot limit, why disabling quests via the `InfQuest.lua` patch avoids uninstalling/rebuilding packs in Snakebite, and how saved progress is preserved for temporarily disabled quests.
- ✅ Added an explicit warning against partially disabling interdependent mission packs (such as `rlc_revenge_`, which triggers `"SortByFlags ... Activable==nil"` errors).
- ✅ Added a clear note explaining why keeping your downloaded `.mgsv` files in a folder on your PC is required to display mission titles, descriptions, and source pack names.
- ✅ Organized release notes into the `releases/` folder with both English and Brazilian Portuguese versions (`RELEASE_v1.0.0` and `RELEASE_v1.1.0`).

## 📦 Upgrading from v1.0.0

- **Executable (`SideOpsManager.exe`):** Replace your old `SideOpsManager.exe` with the v1.1.0 executable. Your existing `side_ops_manager.json` settings are preserved; the UI will start in English by default and remember your choice if you switch to `Português (Brasil)`.
- **Source code:** Pull the latest changes (including the new `i18n.py` file) and run `python side_ops_manager.py` (or `iniciar.bat`).
- **`InfQuest.lua` patch:** Unchanged from v1.0.0 — no need to re-patch unless you updated Infinite Heaven.

## 🙏 Credits & Acknowledgments

- **Infinite Heaven mod** — The included `InfQuest.lua` is a modified version of the original mod
- GUI built with PyQt5

---

To report bugs or suggest improvements, open an issue in the repository.
