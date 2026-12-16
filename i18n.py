"""UI translations (English default and Portuguese Brazil) for Side Ops Manager."""

UI_LANGS = [
    ("en", "English"),
    ("pt_BR", "Português (Brasil)"),
]

DEFAULT_UI_LANG = "en"


def normalize_ui_lang(code):
    """Return a supported UI language code, falling back to DEFAULT_UI_LANG."""
    if code in ("en", "pt_BR"):
        return code
    if isinstance(code, str) and code.lower().startswith("pt"):
        return "pt_BR"
    return DEFAULT_UI_LANG


LOCATIONS = {
    "en": {
        "MAFR": ("Central Africa", "Central Africa region (Angola-Zaire border)."),
        "AFGH": ("Afghanistan", "Northern Kabul region in Afghanistan."),
        "MTBS": ("Mother Base", "Diamond Dogs base platforms in the Seychelles."),
        "SSAV": ("Savannah (MG Survive)",
                 "Forsaken Ruins map ported from Metal Gear Survive (based on the Ditadi "
                 "Abandoned Village terrain in Middle Africa, originally planned for Mission 51)."),
        "GNTN": ("Guantánamo",
                 "Camp Omega (Ground Zeroes naval base), ported via mod to The Phantom Pain."),
        "CYPR": ("Cyprus", "Dhekelia Hospital (Prologue and Mission 46)."),
        "OMBS": ("Old Mother Base",
                 "MSF platform in 1975 (Ground Zeroes prologue/flashback setting)."),
        "MBQF": ("Mother Base Quarantine", "Quarantine platform (Mission 43)."),
        "HLSP": ("Helispace", "Interior of the ACC (Aerial Command Center) helicopter."),
        "FLYK": ("Kingdom of the Flies",
                 "Cut island from Mission 51 (only residual references remain in the files)."),
        "SSD": ("Metal Gear Survive (SSD)",
                "Prefix used for maps ported from Survive (such as SSAV)."),
    },
    "pt_BR": {
        "MAFR": ("África Central", "Região da África Central (fronteira Angola-Zaire)."),
        "AFGH": ("Afeganistão", "Região norte de Cabul, no Afeganistão."),
        "MTBS": ("Mother Base", "Plataformas da base dos Diamond Dogs nas Seychelles."),
        "SSAV": ("Savannah (MG Survive)",
                 "Mapa Forsaken Ruins portado do Metal Gear Survive (baseado no terreno de Ditadi "
                 "Abandoned Village em Middle Africa, originalmente planejado para a Missão 51)."),
        "GNTN": ("Guantánamo",
                 "Camp Omega (base naval do Ground Zeroes), portado via mod para o The Phantom Pain."),
        "CYPR": ("Chipre", "Hospital de Dhekelia (Prólogo e Missão 46)."),
        "OMBS": ("Old Mother Base",
                 "Plataforma da MSF em 1975 (cenário do prólogo/flashback do Ground Zeroes)."),
        "MBQF": ("Quarentena da Mother Base", "Plataforma de quarentena (Missão 43)."),
        "HLSP": ("Helispace", "Interior do helicóptero ACC (Aerial Command Center)."),
        "FLYK": ("Reino das Moscas",
                 "Ilha cortada da Missão 51 (sobraram apenas referências residuais nos arquivos)."),
        "SSD": ("Metal Gear Survive (SSD)",
                "Prefixo usado para mapas portados do Survive (como o SSAV)."),
    },
}


STRINGS = {
    "en": {
        # Common / shared
        "unnamed": "(unnamed)",
        "installed": "installed",
        "installed_no_mgsv": "installed (no .mgsv)",
        "slot_over": "OVER (#%d)",
        "browse": "Browse...",
        "filter_all_files": "All files (*)",

        # Main window - source group
        "grp_source": "Data source",
        "lbl_mod_dir": "MGS_TPP\\mod folder:",
        "acc_mod_dir": "MGS_TPP mod folder",
        "lbl_mgsv_src": ".mgsv folders / files:",
        "acc_mgsv_src": ".mgsv folders and files",
        "btn_folder": "Folder...",
        "btn_files": "Files...",
        "lbl_quest_lang": "Mission text language:",
        "tip_quest_lang": "Language used for mission names and descriptions extracted from .mgsv files.",
        "lbl_first_slot": "First addon slot:",
        "lbl_quest_max": "QUEST_MAX:",
        "btn_calibrate": "Calibrate from ih_log.txt...",
        "chk_dark_mode": "Dark mode",
        "lbl_font": "Font:",
        "btn_reload": "Reload",
        "lbl_ui_lang": "Interface:",
        "tip_ui_lang": "Language of the Side Ops Manager graphical interface.",

        # Main window - search & filters
        "lbl_search": "Search (id, name, description, location...):",
        "acc_search": "Search by ID, name, description, or location",
        "lbl_show": "Show:",
        "filter_all": "all",
        "filter_enabled": "enabled",
        "filter_disabled": "disabled",
        "filter_over_limit": "over limit",
        "filter_unnamed": "unnamed",

        # Main window - bulk actions
        "lbl_visible_rows": "On visible rows:",
        "btn_enable": "Enable",
        "btn_disable": "Disable",
        "btn_invert": "Invert",
        "btn_conflicts": "Conflicts / Change ID...",
        "btn_disable_overflow": "Disable over-limit quests",
        "lbl_usage_hint": "Click the checkbox or press Spacebar.",

        # Main window - table & details & footer
        "col_on": "On",
        "col_id": "ID",
        "col_name": "Name",
        "col_loc": "Location",
        "col_cat": "Category",
        "col_desc": "Description",
        "col_pack": "Pack (.mgsv)",
        "col_slot": "Slot",
        "grp_details": "Details",
        "btn_save": "Save disabled list",

        # Main window - dialogs & status
        "dlg_pick_mod": "Select MGS_TPP\\mod folder",
        "dlg_pick_src_dir": "Folder with .mgsv files",
        "dlg_pick_src_files": "Select .mgsv files",
        "dlg_pick_log": "Select ih_log.txt",
        "filter_log": "Log (*.txt);;All files (*)",
        "title_calibrate": "Calibrate",
        "cal_no_register": "No 'RegisterQuests' lines found in this log.",
        "cal_first_slot": "First addon slot: %d",
        "cal_qmax": "\nQUEST_MAX: %d (first error at index %d)",
        "cal_no_qmax_err": "\n(no limit errors in this log: QUEST_MAX kept at %d)",
        "cal_nils_reenabled": (
            "\n\nThe game queried disabled side ops (IsCleard = nil), which causes SortByFlags "
            "spam. Re-enabled: %s\nDisable other side ops to make room and Save."
        ),
        "status_loading": "Loading...",
        "title_incomplete_group": "Incomplete group",
        "msg_incomplete_group": (
            "These side ops belong to a group queried together by the game and were only "
            "partially disabled. This causes 'SortByFlags ... Activable==nil' spam.\n\n"
            "Re-enabled the entire group (not saved yet):\n%s\n\n"
            "If you need more room, disable OTHER side ops and click Save."
        ),
        "status_loaded": "%d side ops, %d with name/description, %d .mgsv pack(s) loaded. %s",
        "status_no_mod_note": "(mod folder not set: listing contents from .mgsv files)",
        "patch_installed": "InfQuest.lua: patch installed",
        "patch_missing": "InfQuest.lua: NOT patched (list will have no effect)",
        "patch_unchecked": "InfQuest.lua: not checked",
        "summary_bar": (
            "Enabled: %d   |   Capacity: %d   |   Over limit: %d   |   "
            "Disabled: %d   |   Visible: %d"
        ),
        "title_overflow": "Over Limit",
        "msg_no_overflow": "No active side op exceeds the limit.",
        "msg_confirm_overflow": (
            "Disable the %d highest-ID active side ops that do not fit within the limit?"
        ),
        "detail_no_desc": "(no description found in the configured .mgsv files)",
        "detail_location": "Location: %s [%s]%s\n",
        "detail_category": "Category: %s\n",
        "detail_file": "File: %s.lua%s",
        "detail_pack_sep": "   |   Pack: ",
        "detail_multi_select": "%d side ops selected (Spacebar toggles enabled/disabled).",
        "title_save": "Save",
        "msg_save_no_mod": "Set the MGS_TPP\\mod folder (containing the quests subfolder).",
        "msg_save_error": "Could not write file:\n%s",
        "status_saved": "Saved: %s (%d disabled). Restart the game to apply.",
        "msg_saved": "List saved to:\n%s\n\n%d side ops disabled.\nRestart the game to apply.",

        # IdTool dialog
        "id_title": "ID Conflicts / Change ID",
        "id_grp_files": "1) .mgsv files to check / fix",
        "id_btn_pick": "Select .mgsv...",
        "id_btn_remove": "Remove selected",
        "id_grp_ids": "2) Choose free IDs (only if conflicts exist)",
        "id_lbl_range": "Range for new IDs:",
        "id_lbl_to": "to",
        "id_btn_recheck": "Check again",
        "id_btn_suggest": "Suggest free IDs",
        "id_btn_keep_copy": "Keep only this copy (duplicate)",
        "id_lbl_info": (
            "This check compares the side ops in the selected .mgsv files against those installed "
            "in mod\\quests (from the main window's mod folder) and with each other. Lower IDs "
            "load before the save limit cutoff; the default range 30360–30399 was unclaimed on the "
            "wiki when checked. Click Keep/Change to toggle; double-click New ID to enter a number."
        ),
        "id_col_action": "Action",
        "id_col_id": "ID",
        "id_col_name": "Name",
        "id_col_file": "File",
        "id_col_pack": ".mgsv Pack",
        "id_col_status": "Status",
        "id_col_new": "New ID",
        "id_col_slot": "Expected Slot",
        "id_grp_out": "3) Where to save the fixed .mgsv files",
        "id_btn_prog_dir": "Program folder",
        "id_btn_help": "Help",
        "id_btn_generate": "Generate fixed .mgsv",
        "id_default_out_dir": "fixed_packs",
        "id_help_title": "Help - Conflicts / Change ID",
        "id_help_body": (
            "1. Select the .mgsv files you want to check. If the mod folder is configured on "
            "the main window, the comparison also includes already installed missions.\n\n"
            "2. Red rows will be generated with a new ID; click Keep/Change to toggle the "
            "decision. For duplicate missions with different IDs, select the copy you want to "
            "keep and click “Keep only this copy”.\n\n"
            "3. Adjust the ID range and click “Suggest free IDs”, or double-click the New ID "
            "cell to enter a number manually.\n\n"
            "4. Choose the output folder and click “Generate fixed .mgsv”."
        ),
        "id_dlg_pick_files": "Select .mgsv file(s) to check",
        "id_filter_mgsv": "MGSV mod (*.mgsv);;All files (*)",
        "id_dlg_pick_out": "Output folder",
        "id_lbl_comparing": "Comparing with: ",
        "id_lbl_no_mod": "Mod folder not set on main window",
        "id_warn_no_quests": "No side ops (GameDir/mod/quests/*.lua) found in:\n",
        "id_title_dups": "Duplicates",
        "id_msg_select_dup": 'Click a row marked as "SAME MISSION" first.',
        "id_msg_not_dup": "This row does not have a duplicate copy (same mission with another ID).",
        "id_title_no_ids": "No free IDs",
        "id_msg_no_ids": (
            "The specified range does not have enough free IDs (%d without ID). Expand the range."
        ),
        "id_status_dup_drop": "DUPLICATE: do not install (keeping %s)",
        "id_status_dup_kept": "KEPT (duplicate resolved)",
        "id_status_same_mission": "SAME MISSION with another ID: ",
        "id_status_free_id": "Free ID (no conflict)",
        "id_status_already_installed": "; already installed",
        "id_status_conflicts": "CONFLICTS with ",
        "id_verdict_idle": "Select one or more .mgsv files to check for ID conflicts.",
        "id_verdict_bad_all": (
            "No side ops found in the selected files "
            "(expected: GameDir/mod/quests/*.lua inside the .mgsv)."
        ),
        "id_verdict_no_mod": (
            "\nWarning: the mod folder is not set on the main window, so I only compared the "
            "selected files against each other, not against what is already installed."
        ),
        "id_verdict_ignored": "\nNo side ops (ignored): ",
        "id_verdict_install_only": "install only %s; do not install %s",
        "id_verdict_dup_header": (
            "\n⚠ SAME MISSION with different ID (%d): the content is identical, only the ID "
            "changed. Installing both makes the mission appear twice and wastes extra slots; "
            "keep only one.\n%s"
        ),
        "id_verdict_dup_resolved": "\n✔ Duplicate resolved by you: ",
        "id_verdict_no_conflict_dups": "No ID conflict (%d side op(s) checked), but duplicates exist.%s%s",
        "id_verdict_ok": (
            "✔ No ID conflicts (%d side op(s) checked). "
            "You can install via Snakebite normally.%s%s"
        ),
        "id_verdict_diff_missions": "   ↳ these are DIFFERENT missions using the same ID",
        "id_verdict_conflict": (
            "✖ CONFLICT in %d ID(s): do not install these .mgsv files as-is. "
            "Generate the fixed version below.\n%s%s%s"
        ),
        "id_act_ignore": "Ignore",
        "id_act_change": "Change →",
        "id_act_keep": "Keep",
        "id_summary_to_change": "%d side op(s) to renumber",
        "id_summary_stuck": "  |  %d installed without .mgsv keep their ID",
        "id_dlg_new_id_title": "New ID",
        "id_dlg_new_id_prompt": "New ID number (5 digits, e.g. 30360):",
        "id_dlg_id_in_use": "ID q%05d is already in use.",
        "id_title_generate": "Generate",
        "id_gen_no_files": "Select one or more .mgsv files first.",
        "id_gen_no_todo": (
            "No side ops marked to change ID.\n"
            "(No conflicts: install the original .mgsv via Snakebite.)"
        ),
        "id_gen_missing_new": 'Some marked side ops have no new ID. Use "Suggest free IDs".',
        "id_gen_no_out": "Set the output folder.",
        "id_gen_mkdir_err": "Could not create the output folder:\n%s",
        "id_gen_same_file": (
            "ERROR: output would overwrite the source file (%s). Choose another folder."
        ),
        "id_gen_err": "ERROR in %s: %s",
        "id_gen_warning_prefix": "    WARNING: ",
        "id_gen_next_steps": (
            "Next steps: in Snakebite, uninstall the old pack and install the new .mgsv. "
            "Then click Reload on the main window."
        ),
        "id_gen_save_note": (
            "Note: saved progress from the old mission stays tied to the old ID; the "
            "renumbered mission counts as a new mission."
        ),
        "id_title_result": "Result",
        "id_btn_open_out": "Open output folder",
        "id_btn_close": "Close",
        "warn_still_references": "%s still references %s (not modified; test the mission)",
        "warn_multi_lang_blocks": "%s: multiple language blocks; FpkEntry hash not updated",
    },
    "pt_BR": {
        # Common / shared
        "unnamed": "(sem nome)",
        "installed": "instalada",
        "installed_no_mgsv": "instalada (sem .mgsv)",
        "slot_over": "FORA (#%d)",
        "browse": "Procurar...",
        "filter_all_files": "Todos os arquivos (*)",

        # Main window - source group
        "grp_source": "Origem dos dados",
        "lbl_mod_dir": "Pasta MGS_TPP\\mod:",
        "acc_mod_dir": "Pasta MGS_TPP mod",
        "lbl_mgsv_src": "Pastas / arquivos .mgsv:",
        "acc_mgsv_src": "Pastas e arquivos .mgsv",
        "btn_folder": "Pasta...",
        "btn_files": "Arquivos...",
        "lbl_quest_lang": "Idioma das missões:",
        "tip_quest_lang": "Idioma usado para nomes e descrições das missões extraídos dos arquivos .mgsv.",
        "lbl_first_slot": "Primeiro slot addon:",
        "lbl_quest_max": "QUEST_MAX:",
        "btn_calibrate": "Calibrar pelo ih_log.txt...",
        "chk_dark_mode": "Modo escuro",
        "lbl_font": "Fonte:",
        "btn_reload": "Recarregar",
        "lbl_ui_lang": "Interface:",
        "tip_ui_lang": "Idioma da interface gráfica do Side Ops Manager.",

        # Main window - search & filters
        "lbl_search": "Buscar (id, nome, descrição, local...):",
        "acc_search": "Buscar por ID, nome, descrição ou localização",
        "lbl_show": "Mostrar:",
        "filter_all": "todas",
        "filter_enabled": "ativas",
        "filter_disabled": "desativadas",
        "filter_over_limit": "fora do limite",
        "filter_unnamed": "sem nome",

        # Main window - bulk actions
        "lbl_visible_rows": "Nas linhas visíveis:",
        "btn_enable": "Ativar",
        "btn_disable": "Desativar",
        "btn_invert": "Inverter",
        "btn_conflicts": "Conflitos / Trocar ID...",
        "btn_disable_overflow": "Desativar excedentes do limite",
        "lbl_usage_hint": "Clique na caixa ou use a barra de espaço.",

        # Main window - table & details & footer
        "col_on": "Ativa",
        "col_id": "ID",
        "col_name": "Nome",
        "col_loc": "Localização",
        "col_cat": "Categoria",
        "col_desc": "Descrição",
        "col_pack": "Pacote (.mgsv)",
        "col_slot": "Slot",
        "grp_details": "Detalhes",
        "btn_save": "Salvar lista de desativadas",

        # Main window - dialogs & status
        "dlg_pick_mod": "Selecione a pasta MGS_TPP\\mod",
        "dlg_pick_src_dir": "Pasta com arquivos .mgsv",
        "dlg_pick_src_files": "Arquivos .mgsv",
        "dlg_pick_log": "Selecione o ih_log.txt",
        "filter_log": "Log (*.txt);;Todos os arquivos (*)",
        "title_calibrate": "Calibrar",
        "cal_no_register": "Não encontrei linhas 'RegisterQuests' nesse log.",
        "cal_first_slot": "Primeiro slot addon: %d",
        "cal_qmax": "\nQUEST_MAX: %d (primeiro erro no índice %d)",
        "cal_no_qmax_err": "\n(sem erros de limite nesse log: QUEST_MAX mantido em %d)",
        "cal_nils_reenabled": (
            "\n\nO jogo consultou side ops desativadas (IsCleard = nil), o que gera o spam "
            "SortByFlags. Reativei: %s\nDesative outras para ter vaga e Salve."
        ),
        "status_loading": "Lendo...",
        "title_incomplete_group": "Grupo incompleto",
        "msg_incomplete_group": (
            "Estas side ops fazem parte de um grupo que o jogo consulta junto e estavam "
            "desativadas só em parte. Isso causa o spam 'SortByFlags ... Activable==nil'.\n\n"
            "Reativei o grupo inteiro (ainda não salvo):\n%s\n\n"
            "Se faltar vaga, desative OUTRAS side ops e clique em Salvar."
        ),
        "status_loaded": "%d side ops, %d com nome/descrição, %d pacote(s) .mgsv lidos. %s",
        "status_no_mod_note": "(pasta mod não definida: listando o conteúdo dos .mgsv)",
        "patch_installed": "InfQuest.lua: patch instalado",
        "patch_missing": "InfQuest.lua: SEM o patch (a lista não terá efeito)",
        "patch_unchecked": "InfQuest.lua: não verificado",
        "summary_bar": (
            "Ativas: %d   |   Cabem: %d   |   Excedem o limite: %d   |   "
            "Desativadas: %d   |   Visíveis: %d"
        ),
        "title_overflow": "Excedentes",
        "msg_no_overflow": "Nenhuma side op ativa excede o limite.",
        "msg_confirm_overflow": (
            "Desativar as %d side ops ativas de maior ID que não cabem no limite?"
        ),
        "detail_no_desc": "(sem descrição encontrada nos .mgsv informados)",
        "detail_location": "Local: %s [%s]%s\n",
        "detail_category": "Categoria: %s\n",
        "detail_file": "Arquivo: %s.lua%s",
        "detail_pack_sep": "   |   Pacote: ",
        "detail_multi_select": "%d side ops selecionadas (barra de espaço alterna ativa/desativada).",
        "title_save": "Salvar",
        "msg_save_no_mod": "Defina a pasta MGS_TPP\\mod (com a subpasta quests).",
        "msg_save_error": "Não consegui gravar:\n%s",
        "status_saved": "Salvo: %s (%d desativadas). Reinicie o jogo para aplicar.",
        "msg_saved": "Lista salva em:\n%s\n\n%d side ops desativadas.\nReinicie o jogo para aplicar.",

        # IdTool dialog
        "id_title": "Conflitos de ID / Trocar ID",
        "id_grp_files": "1) .mgsv que você quer verificar / corrigir",
        "id_btn_pick": "Escolher .mgsv...",
        "id_btn_remove": "Remover selecionado",
        "id_grp_ids": "2) Escolher IDs livres (só se houver conflito)",
        "id_lbl_range": "Faixa para novos IDs:",
        "id_lbl_to": "até",
        "id_btn_recheck": "Conferir de novo",
        "id_btn_suggest": "Sugerir IDs livres",
        "id_btn_keep_copy": "Manter só esta cópia (repetida)",
        "id_lbl_info": (
            "A conferência compara as side ops dos .mgsv escolhidos com as instaladas em "
            "mod\\quests (pasta mod da tela principal) e entre si. IDs baixos entram antes do "
            "corte do limite do save; a faixa padrão 30360–30399 estava sem dono na wiki quando "
            "conferi. Clique em Manter/Trocar para alternar; dois cliques em Novo ID para digitar "
            "um número."
        ),
        "id_col_action": "Ação",
        "id_col_id": "ID",
        "id_col_name": "Nome",
        "id_col_file": "Arquivo",
        "id_col_pack": "Pacote .mgsv",
        "id_col_status": "Situação",
        "id_col_new": "Novo ID",
        "id_col_slot": "Slot previsto",
        "id_grp_out": "3) Onde salvar os .mgsv corrigidos",
        "id_btn_prog_dir": "Pasta do programa",
        "id_btn_help": "Ajuda",
        "id_btn_generate": "Gerar .mgsv corrigidos",
        "id_default_out_dir": "pacotes_corrigidos",
        "id_help_title": "Ajuda - Conflitos / Trocar ID",
        "id_help_body": (
            "1. Escolha os arquivos .mgsv que deseja conferir. Se a pasta mod estiver configurada "
            "na tela principal, a comparação também inclui as missões instaladas.\n\n"
            "2. Linhas vermelhas serão geradas com outro ID; clique em Manter/Trocar para alternar "
            "a decisão. Para missões repetidas com IDs diferentes, selecione a cópia que deseja "
            "conservar e use “Manter só esta cópia”.\n\n"
            "3. Ajuste a faixa de IDs e use “Sugerir IDs livres”, ou dê duplo clique na célula "
            "Novo ID para informar um número manualmente.\n\n"
            "4. Escolha a pasta de saída e clique em “Gerar .mgsv corrigidos”."
        ),
        "id_dlg_pick_files": "Escolha o(s) .mgsv a verificar",
        "id_filter_mgsv": "MGSV mod (*.mgsv);;Todos os arquivos (*)",
        "id_dlg_pick_out": "Pasta de saída",
        "id_lbl_comparing": "Comparando com: ",
        "id_lbl_no_mod": "Pasta mod não definida na tela principal",
        "id_warn_no_quests": "Nenhuma side op (GameDir/mod/quests/*.lua) encontrada em:\n",
        "id_title_dups": "Repetidas",
        "id_msg_select_dup": 'Clique primeiro numa linha marcada como "MESMA MISSÃO".',
        "id_msg_not_dup": "Esta linha não tem cópia repetida (mesma missão com outro ID).",
        "id_title_no_ids": "Sem IDs livres",
        "id_msg_no_ids": (
            "A faixa informada não tem IDs livres suficientes (%d sem ID). Aumente a faixa."
        ),
        "id_status_dup_drop": "REPETIDA: não instale (fica %s)",
        "id_status_dup_kept": "MANTIDA (repetição resolvida)",
        "id_status_same_mission": "MESMA MISSÃO com outro ID: ",
        "id_status_free_id": "ID livre (sem conflito)",
        "id_status_already_installed": "; já instalada",
        "id_status_conflicts": "CONFLITA com ",
        "id_verdict_idle": "Escolha um ou mais .mgsv para verificar se há conflito de ID.",
        "id_verdict_bad_all": (
            "Nenhuma side op encontrada nos arquivos escolhidos "
            "(esperado: GameDir/mod/quests/*.lua dentro do .mgsv)."
        ),
        "id_verdict_no_mod": (
            "\nAtenção: a pasta mod não está definida na tela principal, então comparei só "
            "os arquivos escolhidos entre si, não com o que já está instalado."
        ),
        "id_verdict_ignored": "\nSem side ops (ignorados): ",
        "id_verdict_install_only": "instale só %s; não instale %s",
        "id_verdict_dup_header": (
            "\n⚠ MESMA MISSÃO com ID diferente (%d): o conteúdo é igual, só o ID mudou. "
            "Instalar as duas faz a missão aparecer duas vezes e gasta slots a mais; "
            "mantenha só uma.\n%s"
        ),
        "id_verdict_dup_resolved": "\n✔ Repetição resolvida por você: ",
        "id_verdict_no_conflict_dups": "Sem conflito de ID (%d side op(s) verificada(s)), mas há repetição.%s%s",
        "id_verdict_ok": (
            "✔ Nenhum conflito de ID (%d side op(s) verificada(s)). "
            "Pode instalar via Snakebite normalmente.%s%s"
        ),
        "id_verdict_diff_missions": "   ↳ são missões DIFERENTES que usam o mesmo ID",
        "id_verdict_conflict": (
            "✖ CONFLITO em %d ID(s): não instale esses .mgsv como estão. "
            "Gere a versão corrigida abaixo.\n%s%s%s"
        ),
        "id_act_ignore": "Ignorar",
        "id_act_change": "Trocar →",
        "id_act_keep": "Manter",
        "id_summary_to_change": "%d side op(s) a trocar de ID",
        "id_summary_stuck": "  |  %d instalada(s) sem .mgsv mantêm o ID",
        "id_dlg_new_id_title": "Novo ID",
        "id_dlg_new_id_prompt": "Número do novo ID (5 dígitos, ex.: 30360):",
        "id_dlg_id_in_use": "O ID q%05d já está em uso.",
        "id_title_generate": "Gerar",
        "id_gen_no_files": "Escolha um ou mais .mgsv primeiro.",
        "id_gen_no_todo": (
            "Nenhuma side op marcada para trocar de ID.\n"
            "(Sem conflitos: instale o .mgsv original pelo Snakebite.)"
        ),
        "id_gen_missing_new": 'Há side ops marcadas sem novo ID. Use "Sugerir IDs livres".',
        "id_gen_no_out": "Defina a pasta de saída.",
        "id_gen_mkdir_err": "Não consegui criar a pasta de saída:\n%s",
        "id_gen_same_file": (
            "ERRO: a saída seria o próprio arquivo de origem (%s). Escolha outra pasta."
        ),
        "id_gen_err": "ERRO em %s: %s",
        "id_gen_warning_prefix": "    AVISO: ",
        "id_gen_next_steps": (
            "Próximos passos: no Snakebite, desinstale o pacote antigo e instale o "
            "novo .mgsv. Depois, na tela principal, use Recarregar."
        ),
        "id_gen_save_note": (
            "Obs.: o progresso salvo da missão antiga fica ligado ao ID antigo; a "
            "renumerada conta como missão nova."
        ),
        "id_title_result": "Resultado",
        "id_btn_open_out": "Abrir pasta de saída",
        "id_btn_close": "Fechar",
        "warn_still_references": "%s ainda cita %s (não foi alterado; teste a missão)",
        "warn_multi_lang_blocks": "%s: vários blocos de idioma; hash do FpkEntry não atualizado",
    },
}


def tr(ui_lang, key, *args):
    """Translate a key in the given UI language, optionally formatting positional args."""
    lang = normalize_ui_lang(ui_lang)
    text = STRINGS[lang].get(key)
    if text is None:
        text = STRINGS[DEFAULT_UI_LANG].get(key, key)
    return text % args if args else text


def loc_short(code, ui_lang=DEFAULT_UI_LANG):
    """Return the localized short location name for a location code."""
    table = LOCATIONS[normalize_ui_lang(ui_lang)]
    return table[code][0] if code in table else code


def loc_long(code, ui_lang=DEFAULT_UI_LANG):
    """Return the localized location description for a location code."""
    table = LOCATIONS[normalize_ui_lang(ui_lang)]
    return table[code][1] if code in table else ""


def all_loc_texts(code):
    """Return all localized location strings for a code (used for language-agnostic search)."""
    parts = []
    for table in LOCATIONS.values():
        if code in table:
            parts.extend(table[code])
    return parts
