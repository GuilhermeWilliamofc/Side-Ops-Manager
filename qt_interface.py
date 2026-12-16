"""PyQt5 interface for Side Ops Manager; domain and file formats stay in the main module."""

import ctypes
import io
import json
import os
import re
import sys

from PIL import Image, ImageOps
from PyQt5.QtCore import Qt, pyqtSignal, QObject
from PyQt5.QtGui import QColor, QFont, QIcon, QPainter, QPalette, QPixmap
from PyQt5.QtWidgets import (
    QApplication, QCheckBox, QComboBox, QDialog, QFileDialog, QGridLayout,
    QGroupBox, QHBoxLayout, QHeaderView, QInputDialog, QLabel, QLineEdit,
    QListWidget, QMainWindow, QMessageBox, QPlainTextEdit, QPushButton, QSpinBox, QSplitter,
    QSizePolicy, QTreeWidget, QTreeWidgetItem, QVBoxLayout, QWidget,
)


class Value(QObject):
    changed = pyqtSignal(object)

    def __init__(self, value):
        super(Value, self).__init__()
        self._value = value

    def get(self):
        return self._value

    def set(self, value):
        self._value = value
        self.changed.emit(value)


class BackgroundWidget(QWidget):
    def __init__(self, parent=None):
        super(BackgroundWidget, self).__init__(parent)
        self.image = QPixmap()
        self.base = QColor("#1e1f22")

    def paintEvent(self, _event):
        painter = QPainter(self)
        painter.fillRect(self.rect(), self.base)
        if not self.image.isNull():
            scaled = self.image.scaled(
                self.size(), Qt.KeepAspectRatioByExpanding, Qt.SmoothTransformation
            )
            x = (self.width() - scaled.width()) // 2
            y = (self.height() - scaled.height()) // 2
            painter.setOpacity(0.38)
            painter.drawPixmap(x, y, scaled)
            painter.setOpacity(1)
            tint = QColor(self.base)
            tint.setAlpha(115)
            painter.fillRect(self.rect(), tint)
        painter.end()
        _event.accept()


class QuestTree(QTreeWidget):
    def __init__(self, parent=None):
        super(QuestTree, self).__init__(parent)
        self.space_callback = None
        self._fit_column = 5
        self._fitting_columns = False
        self.header().sectionResized.connect(self._on_section_resized)

    def keyPressEvent(self, event):
        if event.key() == Qt.Key_Space and self.space_callback:
            self.space_callback()
            event.accept()
            return
        super(QuestTree, self).keyPressEvent(event)

    def resizeEvent(self, event):
        super(QuestTree, self).resizeEvent(event)
        self.fit_description_column()

    def _on_section_resized(self, index, _old_size, _new_size):
        if index != self._fit_column:
            self.fit_description_column()

    def fit_description_column(self):
        if self._fitting_columns or self.columnCount() <= self._fit_column:
            return
        fixed_width = sum(
            self.columnWidth(index)
            for index in range(self.columnCount())
            if index != self._fit_column
        )
        width = max(130, self.viewport().width() - fixed_width)
        if width != self.columnWidth(self._fit_column):
            self._fitting_columns = True
            try:
                self.setColumnWidth(self._fit_column, width)
            finally:
                self._fitting_columns = False


class App(object):
    COLS = ("on", "id", "name", "loc", "cat", "desc", "pack", "slot")

    def __init__(self, logic, cfg_path=None):
        self.logic = logic
        self.root = QMainWindow()
        self.cfg_file = cfg_path or logic.config_path()
        self.cfg = {"mod_dir": "", "mgsv_sources": "", "lang": "eng",
                    "first_slot": 169, "quest_max": 250, "dark": True, "font_size": 10}
        try:
            with open(self.cfg_file, "r", encoding="utf-8") as f:
                self.cfg.update(json.load(f))
        except Exception:
            pass

        self.quests = []
        self.disabled = set()
        self.sort_col, self.sort_rev = "id", False
        self.packs = []
        self.qmap = {}
        self._id_tool = None

        self.root.setWindowTitle(logic.APP_TITLE)
        self.root.resize(1240, 760)
        self.root.setMinimumSize(980, 560)
        self._build_ui()
        icon = logic.load_image("images/icon.ico")
        if icon:
            self.root.setWindowIcon(QIcon(self._pixmap_from_pil(icon)))
        self.apply_theme()
        self.reload()

    def _build_ui(self):
        self.background = BackgroundWidget()
        self.background.setObjectName("appBackground")
        self.root.setCentralWidget(self.background)
        layout = QVBoxLayout(self.background)
        layout.setContentsMargins(8, 8, 8, 5)
        layout.setSpacing(5)

        top_row = QHBoxLayout()
        top_row.setSpacing(8)
        self.logo_label = QLabel()
        self.logo_label.setAlignment(Qt.AlignCenter)
        self.logo_label.setFixedSize(126, 112)
        self.logo_label.setStyleSheet("background: transparent;")
        top_row.addWidget(self.logo_label, 0)

        source = QGroupBox("Origem dos dados")
        source_layout = QGridLayout(source)
        source_layout.setContentsMargins(8, 12, 8, 7)
        source_layout.setHorizontalSpacing(6)
        source_layout.setVerticalSpacing(4)
        self.v_mod = Value(self.cfg["mod_dir"])
        self.v_src = Value(self.cfg["mgsv_sources"])
        self.v_lang = Value(self.cfg["lang"])
        self.v_first = Value(int(self.cfg["first_slot"]))
        self.v_qmax = Value(int(self.cfg["quest_max"]))
        self.v_dark = Value(bool(self.cfg.get("dark", True)))
        self.v_font = Value(int(self.cfg.get("font_size", 10)))

        source_layout.addWidget(QLabel("Pasta MGS_TPP\\mod:"), 0, 0)
        self.mod_entry = QLineEdit(self.v_mod.get())
        self.mod_entry.setSizePolicy(QSizePolicy.Ignored, QSizePolicy.Fixed)
        self.mod_entry.setAccessibleName("Pasta MGS_TPP mod")
        self.mod_entry.textChanged.connect(self.v_mod.set)
        self.v_mod.changed.connect(self.mod_entry.setText)
        source_layout.addWidget(self.mod_entry, 0, 1)
        self._button("Procurar...", self.pick_mod, source_layout, 0, 2)
        source_layout.addWidget(QLabel("Pastas / arquivos .mgsv:"), 1, 0)
        self.src_entry = QLineEdit(self.v_src.get())
        self.src_entry.setSizePolicy(QSizePolicy.Ignored, QSizePolicy.Fixed)
        self.src_entry.setAccessibleName("Pastas e arquivos .mgsv")
        self.src_entry.textChanged.connect(self.v_src.set)
        self.v_src.changed.connect(self.src_entry.setText)
        source_layout.addWidget(self.src_entry, 1, 1)
        file_buttons = QWidget()
        file_row = QHBoxLayout(file_buttons)
        file_row.setContentsMargins(0, 0, 0, 0)
        self._button("Pasta...", self.add_src_dir, file_row)
        self._button("Arquivos...", self.add_src_files, file_row)
        source_layout.addWidget(file_buttons, 1, 2)

        options = QGridLayout()
        options.setHorizontalSpacing(6)
        options.setVerticalSpacing(4)
        options.addWidget(QLabel("Idioma dos textos:"), 0, 0)
        self.lang_box = QComboBox()
        self.lang_box.addItems(self.logic.LANGS)
        self.lang_box.setCurrentText(self.v_lang.get())
        self.lang_box.currentTextChanged.connect(self.v_lang.set)
        self.v_lang.changed.connect(self.lang_box.setCurrentText)
        options.addWidget(self.lang_box, 0, 1)
        options.addWidget(QLabel("Primeiro slot addon:"), 0, 2)
        self.first_spin = self._spin(1, 999, self.v_first)
        self.v_first.changed.connect(self.refresh)
        options.addWidget(self.first_spin, 0, 3)
        options.addWidget(QLabel("QUEST_MAX:"), 0, 4)
        self.qmax_spin = self._spin(1, 999, self.v_qmax)
        self.v_qmax.changed.connect(self.refresh)
        options.addWidget(self.qmax_spin, 0, 5)
        calibrate_button = QPushButton("Calibrar pelo ih_log.txt...")
        calibrate_button.clicked.connect(self.calibrate)
        options.addWidget(calibrate_button, 1, 0, 1, 6)
        self.dark_check = QCheckBox("Modo escuro")
        self.dark_check.setChecked(self.v_dark.get())
        self.dark_check.toggled.connect(self.v_dark.set)
        self.v_dark.changed.connect(self.dark_check.setChecked)
        self.v_dark.changed.connect(self.apply_theme)
        options.addWidget(self.dark_check, 2, 0)
        options.addWidget(QLabel("Fonte:"), 2, 1)
        self.font_spin = self._spin(8, 20, self.v_font)
        self.v_font.changed.connect(self.apply_theme)
        options.addWidget(self.font_spin, 2, 2)
        self._button("Recarregar", self.reload, options, 2, 3)
        source_layout.addLayout(options, 2, 0, 1, 3)
        source_layout.setColumnStretch(1, 1)
        top_row.addWidget(source, 1)
        layout.addLayout(top_row)

        search_row = QHBoxLayout()
        search_row.addWidget(QLabel("Buscar (id, nome, descrição, local...):"))
        self.search_entry = QLineEdit()
        self.search_entry.setSizePolicy(QSizePolicy.Ignored, QSizePolicy.Fixed)
        self.search_entry.setClearButtonEnabled(True)
        self.search_entry.setAccessibleName("Buscar por ID, nome, descrição ou localização")
        self.search_entry.textChanged.connect(self.refresh)
        search_row.addWidget(self.search_entry, 1)
        search_row.addWidget(QLabel("Mostrar:"))
        self.filter_box = QComboBox()
        self.filter_box.addItems(["todas", "ativas", "desativadas", "fora do limite", "sem nome"])
        self.filter_box.currentTextChanged.connect(self.refresh)
        search_row.addWidget(self.filter_box)
        layout.addLayout(search_row)

        actions = QGridLayout()
        actions.setHorizontalSpacing(5)
        actions.addWidget(QLabel("Nas linhas visíveis:"), 0, 0)
        self._button("Ativar", lambda: self.bulk("on"), actions, 0, 1)
        self._button("Desativar", lambda: self.bulk("off"), actions, 0, 2)
        self._button("Inverter", lambda: self.bulk("invert"), actions, 0, 3)
        self._button("Conflitos / Trocar ID...", self.open_idtool, actions, 0, 5)
        self._button("Desativar excedentes do limite", self.disable_overflow, actions, 1, 5)
        usage_hint = QLabel("Clique na caixa ou use a barra de espaço.")
        actions.addWidget(usage_hint, 1, 0, 1, 4)
        actions.setColumnStretch(4, 1)
        layout.addLayout(actions)

        footer = QVBoxLayout()
        self.lbl_sum = QLabel()
        self.lbl_sum.setWordWrap(True)
        self.lbl_sum.setSizePolicy(QSizePolicy.Ignored, QSizePolicy.Preferred)
        footer.addWidget(self.lbl_sum, 1)
        footer_actions = QHBoxLayout()
        self.lbl_patch = QLabel()
        self.lbl_patch.setSizePolicy(QSizePolicy.Ignored, QSizePolicy.Fixed)
        footer_actions.addWidget(self.lbl_patch, 1)
        self._button("Salvar lista de desativadas", self.save, footer_actions)
        footer.addLayout(footer_actions)

        self.tree = QuestTree()
        self.tree.setColumnCount(len(self.COLS))
        self.tree.setHeaderLabels(["Ativa", "ID", "Nome", "Localização", "Categoria",
                                   "Descrição", "Pacote (.mgsv)", "Slot"])
        self.tree.setSelectionMode(QTreeWidget.ExtendedSelection)
        self.tree.setAlternatingRowColors(False)
        self.tree.setAutoFillBackground(False)
        self.tree.viewport().setAutoFillBackground(False)
        self.tree.viewport().setAttribute(Qt.WA_TranslucentBackground, True)
        self.tree.space_callback = lambda: self.toggle(self._selected_keys())
        self.tree.itemClicked.connect(self.on_click)
        self.tree.itemSelectionChanged.connect(self.on_select)
        self.tree.header().sectionClicked.connect(self.sort_by_index)
        self.tree.header().setSectionResizeMode(QHeaderView.Interactive)
        self.tree.header().setStretchLastSection(False)
        self.tree.setColumnWidth(0, 54)
        self.tree.setColumnWidth(1, 76)
        self.tree.setColumnWidth(2, 180)
        self.tree.setColumnWidth(3, 130)
        self.tree.setColumnWidth(4, 105)
        self.tree.setColumnWidth(5, 400)
        self.tree.setColumnWidth(6, 160)
        self.tree.setColumnWidth(7, 85)
        self.tree.fit_description_column()
        splitter = QSplitter(Qt.Vertical)
        splitter.addWidget(self.tree)
        detail_group = QGroupBox("Detalhes")
        detail_layout = QVBoxLayout(detail_group)
        detail_layout.setContentsMargins(5, 10, 5, 5)
        self.detail = QPlainTextEdit()
        self.detail.setReadOnly(True)
        self.detail.setAutoFillBackground(False)
        self.detail.viewport().setAutoFillBackground(False)
        self.detail.viewport().setAttribute(Qt.WA_TranslucentBackground, True)
        detail_layout.addWidget(self.detail)
        splitter.addWidget(detail_group)
        splitter.setStretchFactor(0, 4)
        splitter.setStretchFactor(1, 2)
        layout.addWidget(splitter, 1)
        layout.addLayout(footer)
        self.status = QLabel("")
        self.status.setObjectName("statusLine")
        self.status.setWordWrap(True)
        self.status.setMaximumHeight(42)
        self.status.setSizePolicy(QSizePolicy.Ignored, QSizePolicy.Preferred)
        layout.addWidget(self.status)

    @staticmethod
    def _button(text, callback, layout, row=None, column=None):
        button = QPushButton(text)
        button.clicked.connect(callback)
        if row is not None and column is not None:
            layout.addWidget(button, row, column)
        else:
            layout.addWidget(button)
        return button

    @staticmethod
    def _spin(minimum, maximum, value):
        spin = QSpinBox()
        spin.setRange(minimum, maximum)
        spin.setValue(int(value.get()))
        spin.valueChanged.connect(value.set)
        value.changed.connect(spin.setValue)
        return spin

    @property
    def theme(self):
        return self.logic.THEMES["dark" if self.v_dark.get() else "light"]

    def apply_theme(self):
        theme = self.theme
        size = max(8, min(20, int(self.v_font.get())))
        self.root.setFont(QFont("Segoe UI", size))
        self.lang_box.setMinimumHeight(self.lang_box.fontMetrics().height() + 8)
        self.background.base = QColor(theme["bg"])
        background_path = "images/background_dark_mode.png" if self.v_dark.get() else \
            "images/background_light_mode.png"
        image = self.logic.load_image(background_path)
        self.background.image = self._pixmap_from_pil(image) if image else QPixmap()
        self.background.update()

        logo = self.logic.load_image("images/side_ops_manager_logo.png")
        if logo:
            gray = ImageOps.grayscale(logo.convert("RGB"))
            alpha = ImageOps.invert(gray)
            mark_color = "#ffffff" if self.v_dark.get() else "#111111"
            color = Image.new("RGB", logo.size, mark_color)
            color.putalpha(alpha)
            self.logo_label.setPixmap(self._pixmap_from_pil(color).scaled(
                112, 104, Qt.KeepAspectRatio, Qt.SmoothTransformation))

        css_color = lambda name, alpha=255: self._rgba(theme[name], alpha)
        self.root.setStyleSheet("""
            QWidget { color: %(fg)s; font-size: %(size)dpt; }
            #appBackground { background-color: %(bg)s; }
            QGroupBox {
                background-color: %(panel)s;
                border: 1px solid %(border)s;
                border-radius: 4px;
                margin-top: 7px;
                padding-top: 5px;
            }
            QGroupBox::title { subcontrol-origin: margin; left: 8px; padding: 0 3px; }
            QLabel, QSplitter { background: transparent; }
            QLineEdit, QComboBox, QSpinBox, QPlainTextEdit, QTreeWidget, QListWidget {
                background-color: %(field)s;
                border: 1px solid %(border)s;
                border-radius: 3px;
                selection-background-color: %(sel)s;
                selection-color: %(selfg)s;
            }
            QPlainTextEdit { background: transparent; border: none; }
            QPlainTextEdit::viewport { background: transparent; }
            QLineEdit:focus, QComboBox:focus, QSpinBox:focus, QPlainTextEdit:focus,
            QTreeWidget:focus, QListWidget:focus, QPushButton:focus {
                border: 1px solid %(sel)s;
            }
            QComboBox { padding: 2px 6px; }
            QComboBox QAbstractItemView {
                background-color: %(field)s;
                color: %(fg)s;
                border: 1px solid %(border)s;
                selection-background-color: %(sel)s;
                selection-color: %(selfg)s;
            }
            QComboBox QAbstractItemView::item { padding: 3px 5px; }
            QTreeWidget::item { padding: 3px 2px; }
            QTreeWidget::item:selected { background-color: %(sel)s; color: %(selfg)s; }
            QHeaderView::section {
                background-color: %(head)s;
                color: %(fg)s;
                border: 0;
                border-right: 1px solid %(border)s;
                border-bottom: 1px solid %(border)s;
                padding: 5px 4px;
            }
            QHeaderView { background-color: %(headbase)s; }
            QHeaderView::viewport { background-color: %(headbase)s; }
            QSplitter::handle { background-color: %(border)s; }
            QSplitter::handle:hover { background-color: %(button)s; }
            QPushButton {
                background-color: %(button)s;
                border: 1px solid %(border)s;
                border-radius: 3px;
                padding: 5px 9px;
            }
            QPushButton:hover { background-color: %(active)s; }
            QPushButton:pressed { padding-top: 6px; padding-bottom: 4px; }
            QCheckBox { spacing: 5px; background: transparent; }
            QScrollBar:vertical { width: 12px; background: %(bg)s; }
            QScrollBar:horizontal { height: 12px; background: %(bg)s; }
            QScrollBar::handle { background: %(button)s; min-height: 24px; }
            QScrollBar::add-line, QScrollBar::sub-line { width: 0; height: 0; }
            #statusLine {
                background-color: %(panel)s;
                border: 1px solid %(border)s;
                padding: 3px 6px;
            }
        """ % {
            "fg": theme["fg"], "size": size, "bg": css_color("bg"),
            "panel": css_color("field", 218), "field": css_color("field", 198),
            "border": theme["border"], "sel": theme["sel"], "selfg": theme["selfg"],
            "head": css_color("head", 235), "headbase": theme["head"],
            "button": css_color("btn", 226),
            "active": css_color("btnact", 238),
        })
        detail_palette = self.detail.palette()
        detail_palette.setColor(QPalette.Base, QColor(0, 0, 0, 0))
        self.detail.setPalette(detail_palette)
        self.detail.viewport().setPalette(detail_palette)
        self.update_patch_label()
        self.refresh()
        self.save_cfg()

    @staticmethod
    def _rgba(value, alpha):
        color = QColor(value)
        return "rgba(%d, %d, %d, %d)" % (color.red(), color.green(), color.blue(), alpha)

    @staticmethod
    def _tint_row(row, color, alpha, column_count):
        background = QColor(color)
        background.setAlpha(alpha)
        for column in range(column_count):
            row.setBackground(column, background)

    @staticmethod
    def _pixmap_from_pil(image):
        if image is None:
            return QPixmap()
        data = io.BytesIO()
        image.save(data, format="PNG")
        pixmap = QPixmap()
        pixmap.loadFromData(data.getvalue(), "PNG")
        return pixmap

    def _selected_keys(self):
        return [str(item.data(0, Qt.UserRole)) for item in self.tree.selectedItems()]

    def open_idtool(self):
        if self._id_tool and self._id_tool.isVisible():
            self._id_tool.raise_()
            self._id_tool.activateWindow()
            return
        self._id_tool = IdTool(self)
        self._id_tool.show()

    def pick_mod(self):
        directory = QFileDialog.getExistingDirectory(self.root, "Selecione a pasta MGS_TPP\\mod",
                                                     self.v_mod.get())
        if directory:
            self.v_mod.set(directory)
            self.reload()

    def add_src_dir(self):
        directory = QFileDialog.getExistingDirectory(self.root, "Pasta com arquivos .mgsv")
        if directory:
            self._append_src(directory)

    def add_src_files(self):
        files, _ = QFileDialog.getOpenFileNames(
            self.root, "Arquivos .mgsv", "", "MGSV mod (*.mgsv)")
        for path in files:
            self._append_src(path)

    def _append_src(self, path):
        current = self.v_src.get().strip()
        self.v_src.set((current + ";" if current else "") + path)
        self.reload()

    def calibrate(self):
        path, _ = QFileDialog.getOpenFileName(self.root, "Selecione o ih_log.txt", "",
                                              "Log (*.txt);;Todos os arquivos (*)")
        if not path:
            return
        try:
            nils = self.logic.nil_quests_from_log(path)
        except OSError:
            nils = set()
        first, qmax = self.logic.calibrate_from_log(path)
        if first is None:
            QMessageBox.information(self.root, "Calibrar",
                                    "Nao encontrei linhas 'RegisterQuests' nesse log.")
            return
        self.v_first.set(first)
        message = "Primeiro slot addon: %d" % first
        if qmax:
            self.v_qmax.set(qmax)
            message += "\nQUEST_MAX: %d (primeiro erro no indice %d)" % (qmax, qmax)
        else:
            message += "\n(sem erros de limite nesse log: QUEST_MAX mantido em %d)" % self.v_qmax.get()
        back = sorted(number for number in nils if number in self.disabled)
        if back:
            for number in back:
                self.disabled.discard(number)
            self.fix_groups()
            self.refresh()
            message += ("\n\nO jogo consultou side ops desativadas (IsCleard = nil), o que gera o spam "
                        "SortByFlags. Reativei: " + ", ".join(back) +
                        "\nDesative outras para ter vaga e Salve.")
        QMessageBox.information(self.root, "Calibrar", message)

    def quests_dir(self):
        directory = self.v_mod.get().strip().strip('"')
        return os.path.join(directory, "quests") if directory else ""

    def reload(self):
        self.status.setText("Lendo...")
        QApplication.processEvents()
        lang = self.v_lang.get()
        qdir = self.quests_dir()
        self.packs = [self.logic.PackIndex(path) for path in
                      self.logic.collect_mgsv_paths(self.v_src.get().split(";"))]
        pack_of = {}
        for pack in self.packs:
            for stem in pack.quests:
                pack_of.setdefault(stem, pack)

        quests = {}
        if qdir and os.path.isdir(qdir):
            for filename in sorted(os.listdir(qdir)):
                if not filename.lower().endswith(".lua"):
                    continue
                stem = filename[:-4]
                if stem == self.logic.DISABLED_LIST_STEM:
                    continue
                quest = self.logic.Quest(stem)
                quest.installed = True
                try:
                    with open(os.path.join(qdir, filename), "r", encoding="utf-8",
                              errors="replace") as stream:
                        self.logic.parse_lua_meta(stream.read(), quest)
                except OSError:
                    pass
                quests[stem] = quest
            self.disabled = self.logic.read_disabled_file(qdir)
        else:
            for stem, pack in pack_of.items():
                quest = self.logic.Quest(stem)
                self.logic.parse_lua_meta(pack.quests[stem], quest)
                quests[stem] = quest
            self.disabled = set()

        for stem, quest in quests.items():
            pack = pack_of.get(stem)
            if pack and quest.qid:
                quest.pack = pack.name
                if not (quest.location and quest.category and quest.fpk_hint):
                    self.logic.parse_lua_meta(pack.quests[stem], quest)
                quest.title, quest.desc = pack.lookup(quest.qid, lang)
                quest.title = quest.title.strip()
                quest.desc = quest.desc.strip()

        self.quests = list(quests.values())
        self.qmap = quests
        fixed = self.fix_groups()
        self.update_patch_label()
        self.refresh()
        if fixed:
            names = "\n".join("  %s: %s" % (group, ", ".join(sorted(off)))
                             for group, off in fixed)
            QMessageBox.warning(
                self.root, "Grupo incompleto",
                "Estas side ops fazem parte de um grupo que o jogo consulta junto e estavam "
                "desativadas so em parte. Isso causa o spam 'SortByFlags ... Activable==nil'.\n\n"
                "Reativei o grupo inteiro (ainda nao salvo):\n%s\n\n"
                "Se faltar vaga, desative OUTRAS side ops e clique em Salvar." % names)
        named = sum(1 for quest in self.quests if quest.title)
        self.status.setText("%d side ops, %d com nome/descricao, %d pacote(s) .mgsv lidos. %s" % (
            len(self.quests), named, len(self.packs),
            "" if qdir and os.path.isdir(qdir) else
            "(pasta mod nao definida: listando o conteudo dos .mgsv)"))
        self.save_cfg()

    def update_patch_label(self):
        directory = self.v_mod.get().strip().strip('"')
        path = os.path.join(directory, "modules", "InfQuest.lua") if directory else ""
        if path and os.path.isfile(path):
            try:
                with open(path, "r", encoding="utf-8", errors="replace") as stream:
                    patched = "disabledListName" in stream.read()
            except OSError:
                patched = False
            text, color = (("InfQuest.lua: patch instalado", self.theme["good"]) if patched else
                           ("InfQuest.lua: SEM o patch (a lista não terá efeito)", self.theme["bad"]))
        else:
            text, color = "InfQuest.lua: não verificado", self.theme["dim"]
        self.lbl_patch.setText(text)
        self.lbl_patch.setStyleSheet("color: %s; background: transparent;" % color)

    def save_cfg(self):
        self.cfg.update({"mod_dir": self.v_mod.get(), "mgsv_sources": self.v_src.get(),
                         "lang": self.v_lang.get(), "dark": bool(self.v_dark.get()),
                         "font_size": int(self.v_font.get()),
                         "first_slot": int(self.v_first.get()), "quest_max": int(self.v_qmax.get())})
        try:
            with open(self.cfg_file, "w", encoding="utf-8") as stream:
                json.dump(self.cfg, stream, indent=2)
        except OSError:
            pass

    def capacity(self):
        return int(self.v_qmax.get()) - int(self.v_first.get())

    def compute_slots(self):
        first, maximum = int(self.v_first.get()), int(self.v_qmax.get())
        enabled = sorted((quest for quest in self.quests
                          if quest.stem not in self.disabled and quest.num is not None),
                         key=lambda quest: (quest.num, quest.stem))
        slots = {quest.stem: first + index for index, quest in enumerate(enabled)}
        over = sum(1 for slot in slots.values() if slot > maximum - 1)
        return slots, over

    def visible(self, quest, slots):
        selected_filter = self.filter_box.currentText()
        maximum = int(self.v_qmax.get() or 0)
        enabled = quest.stem not in self.disabled
        if selected_filter == "ativas" and not enabled:
            return False
        if selected_filter == "desativadas" and enabled:
            return False
        if selected_filter == "fora do limite" and not (
                enabled and slots.get(quest.stem, 0) > maximum - 1):
            return False
        if selected_filter == "sem nome" and quest.title:
            return False
        terms = self.logic.norm(self.search_entry.text()).split()
        return not terms or all(term in quest.search_blob() for term in terms)

    def sort_by_index(self, index):
        if 0 <= index < len(self.COLS):
            self.sort_by(self.COLS[index])

    def sort_by(self, column):
        if self.sort_col == column:
            self.sort_rev = not self.sort_rev
        else:
            self.sort_col, self.sort_rev = column, False
        self.refresh()

    def refresh(self):
        if not hasattr(self, "tree"):
            return
        try:
            maximum = int(self.v_qmax.get())
        except (TypeError, ValueError):
            return
        selected = set(self._selected_keys())
        scroll = self.tree.verticalScrollBar().value()
        slots, over = self.compute_slots()

        def key(quest):
            column = self.sort_col
            if column == "id":
                return (quest.num if quest.num is not None else 10 ** 9, quest.stem)
            if column == "on":
                return (quest.stem in self.disabled, quest.num or 0)
            if column == "slot":
                return (slots.get(quest.stem, 10 ** 9), quest.num or 0)
            values = {"name": quest.display_name, "loc": self.logic.loc_short(quest.location),
                      "cat": quest.category, "desc": quest.desc, "pack": quest.pack}
            return (self.logic.norm(values[column]), quest.num or 0)

        self.tree.clear()
        shown = 0
        for quest in sorted(self.quests, key=key, reverse=self.sort_rev):
            if not self.visible(quest, slots):
                continue
            enabled = quest.stem not in self.disabled
            slot = slots.get(quest.stem)
            slot_text = "-" if not enabled else "?" if slot is None else (
                "FORA (#%d)" % slot if slot > maximum - 1 else "#%d" % slot)
            values = ["☑" if enabled else "☐", quest.qid or quest.stem,
                      quest.display_name, self.logic.loc_short(quest.location),
                      quest.category.replace("_", " ").title(), quest.desc.replace("\n", " "),
                      quest.pack, slot_text]
            row = QTreeWidgetItem(values)
            row.setData(0, Qt.UserRole, quest.stem)
            if not enabled:
                self._tint_row(row, self.theme["dim"], 42, len(self.COLS))
                for column in range(len(self.COLS)):
                    row.setForeground(column, QColor(self.theme["dim"]))
            elif slot is not None and slot > maximum - 1:
                self._tint_row(row, self.theme["over"], 84, len(self.COLS))
            else:
                self._tint_row(row, self.theme["good"], 26, len(self.COLS))
            if enabled and not quest.title:
                row.setForeground(2, QColor(self.theme["noname"]))
            tooltip = quest.display_name
            if quest.location:
                tooltip += "\n[%s] %s" % (quest.location, self.logic.loc_short(quest.location))
            if quest.desc:
                tooltip += "\n\n" + quest.desc
            for column in range(2, 7):
                row.setToolTip(column, tooltip)
            self.tree.addTopLevelItem(row)
            if quest.stem in selected:
                row.setSelected(True)
            shown += 1
        self.tree.verticalScrollBar().setValue(scroll)

        enabled_count = sum(1 for quest in self.quests if quest.stem not in self.disabled)
        text = ("Ativas: %d   |   Cabem: %d   |   Excedem o limite: %d   |   "
                "Desativadas: %d   |   Visíveis: %d" % (
                    enabled_count, self.capacity(), over, len(self.quests) - enabled_count, shown))
        self.lbl_sum.setText(text)
        self.lbl_sum.setStyleSheet("color: %s; background: transparent;" %
                                   (self.theme["bad"] if over else self.theme["good"]))
        self.on_select()

    def expand_groups(self, stems):
        result = set(stems)
        for quest in self.quests:
            group = self.logic.group_key(quest.stem)
            if group and any(self.logic.group_key(stem) == group for stem in stems):
                result.add(quest.stem)
        return result

    def fix_groups(self):
        fixed = []
        for group in self.logic.GROUP_PREFIXES:
            members = [quest.stem for quest in self.quests if quest.stem.startswith(group)]
            off = [member for member in members if member in self.disabled]
            if off and len(off) != len(members):
                for member in off:
                    self.disabled.discard(member)
                fixed.append((group, off))
        return fixed

    def toggle(self, stems):
        stems = list(self.expand_groups(stems))
        if not stems:
            return
        all_on = all(stem not in self.disabled for stem in stems)
        for stem in stems:
            if all_on:
                self.disabled.add(stem)
            else:
                self.disabled.discard(stem)
        self.refresh()

    def on_click(self, item, column):
        if column == 0:
            self.toggle([str(item.data(0, Qt.UserRole))])

    def bulk(self, mode):
        slots, _ = self.compute_slots()
        visible = [quest for quest in self.quests if self.visible(quest, slots)]
        before = {quest.stem: quest.stem not in self.disabled for quest in visible}
        for quest in visible:
            if mode == "on":
                self.disabled.discard(quest.stem)
            elif mode == "off":
                self.disabled.add(quest.stem)
            elif before[quest.stem]:
                self.disabled.add(quest.stem)
            else:
                self.disabled.discard(quest.stem)
        for quest in visible:
            group = self.logic.group_key(quest.stem)
            if group:
                for member in self.quests:
                    if member.stem.startswith(group):
                        if quest.stem in self.disabled:
                            self.disabled.add(member.stem)
                        else:
                            self.disabled.discard(member.stem)
        self.refresh()

    def disable_overflow(self):
        slots, over = self.compute_slots()
        if not over:
            QMessageBox.information(self.root, "Excedentes",
                                    "Nenhuma side op ativa excede o limite.")
            return
        maximum = int(self.v_qmax.get())
        answer = QMessageBox.question(
            self.root, "Excedentes",
            "Desativar as %d side ops ativas de maior ID que nao cabem no limite?" % over,
            QMessageBox.Yes | QMessageBox.No, QMessageBox.No)
        if answer != QMessageBox.Yes:
            return
        for stem, slot in slots.items():
            if slot > maximum - 1:
                self.disabled.add(stem)
        for group in self.logic.GROUP_PREFIXES:
            members = [quest.stem for quest in self.quests if quest.stem.startswith(group)]
            if any(member in self.disabled for member in members):
                self.disabled.update(members)
        self.refresh()

    def on_select(self):
        selected = self._selected_keys()
        if len(selected) == 1:
            quest = self.qmap.get(selected[0])
            if quest:
                text = quest.display_name + "\n\n"
                text += (quest.desc or "(sem descrição encontrada nos .mgsv informados)") + "\n\n"
                if quest.location:
                    description = self.logic.loc_long(quest.location)
                    text += "Local: %s [%s]%s\n" % (
                        self.logic.loc_short(quest.location), quest.location,
                        " - " + description if description else "")
                if quest.category:
                    text += "Categoria: %s\n" % quest.category.replace("_", " ").title()
                text += "Arquivo: %s.lua%s" % (
                    quest.stem, ("   |   Pacote: " + quest.pack) if quest.pack else "")
            else:
                text = ""
        elif len(selected) > 1:
            text = "%d side ops selecionadas (barra de espaço alterna ativa/desativada)." % len(selected)
        else:
            text = ""
        self.detail.setPlainText(text)

    def save(self):
        qdir = self.quests_dir()
        if not qdir or not os.path.isdir(qdir):
            QMessageBox.critical(self.root, "Salvar",
                                 "Defina a pasta MGS_TPP\\mod (com a subpasta quests).")
            return
        self.fix_groups()
        self.refresh()
        try:
            path = self.logic.write_disabled_file(qdir, self.disabled)
        except OSError as error:
            QMessageBox.critical(self.root, "Salvar", "Nao consegui gravar:\n%s" % error)
            return
        self.status.setText("Salvo: %s (%d desativadas). Reinicie o jogo para aplicar." %
                            (path, len(self.disabled)))
        QMessageBox.information(
            self.root, "Salvar", "Lista salva em:\n%s\n\n%d side ops desativadas.\n"
            "Reinicie o jogo para aplicar." % (path, len(self.disabled)))


class IdTool(QDialog):
    COLS = ("act", "num", "name", "stem", "pack", "status", "new", "slot")

    def __init__(self, app):
        super(IdTool, self).__init__(app.root)
        self.app = app
        self.logic = app.logic
        self.setWindowFlag(Qt.WindowContextHelpButtonHint, False)
        self.setWindowTitle("Conflitos de ID / Trocar ID")
        self.resize(1180, 760)
        self.setWindowModality(Qt.NonModal)
        self.files = []
        self.packs = []
        self.items = []
        self.conflicts = {}
        self.dups = []
        self.dup_of = {}
        self.dup_keep = {}
        self.dropped = set()
        self.plan = {}
        self._build_ui()
        self.apply_theme()
        self.analyze(quiet=True)

    def _build_ui(self):
        layout = QVBoxLayout(self)
        layout.setContentsMargins(8, 8, 8, 8)
        layout.setSpacing(5)
        files_group = QGroupBox("1) .mgsv que você quer verificar / corrigir")
        files_group.setSizePolicy(QSizePolicy.Preferred, QSizePolicy.Maximum)
        files_layout = QVBoxLayout(files_group)
        file_actions = QHBoxLayout()
        self._button("Escolher .mgsv...", self.pick_files, file_actions)
        self._button("Remover selecionado", self.remove_file, file_actions)
        self.lbl_mod = QLabel()
        self.lbl_mod.setWordWrap(False)
        self.lbl_mod.setAlignment(Qt.AlignRight | Qt.AlignVCenter)
        self.lbl_mod.setSizePolicy(QSizePolicy.Ignored, QSizePolicy.Fixed)
        file_actions.addWidget(self.lbl_mod, 1)
        files_layout.addLayout(file_actions)
        self.lst = QListWidget()
        self.lst.setSizePolicy(QSizePolicy.Preferred, QSizePolicy.Fixed)
        self.lst.setMaximumHeight(74)
        files_layout.addWidget(self.lst)
        layout.addWidget(files_group)

        self.banner = QLabel()
        self.banner.setWordWrap(True)
        self.banner.setMinimumHeight(52)
        self.banner.setContentsMargins(10, 7, 10, 7)
        layout.addWidget(self.banner)

        ids_group = QGroupBox("2) Escolher IDs livres (só se houver conflito)")
        ids_layout = QVBoxLayout(ids_group)
        actions = QGridLayout()
        actions.setHorizontalSpacing(6)
        actions.addWidget(QLabel("Faixa para novos IDs:"), 0, 0)
        self.v_lo = Value(int(self.app.cfg.get("id_lo", 30360)))
        self.v_hi = Value(int(self.app.cfg.get("id_hi", 30399)))
        self.lo_spin = App._spin(10000, 99999, self.v_lo)
        self.hi_spin = App._spin(10000, 99999, self.v_hi)
        actions.addWidget(self.lo_spin, 0, 1)
        actions.addWidget(QLabel("até"), 0, 2)
        actions.addWidget(self.hi_spin, 0, 3)
        self._button("Conferir de novo", self.analyze, actions, 0, 4)
        self._button("Sugerir IDs livres", lambda: self.assign_all(), actions, 0, 5)
        keep_button = QPushButton("Manter só esta cópia (repetida)")
        keep_button.clicked.connect(self.keep_only_selected)
        actions.addWidget(keep_button, 1, 0, 1, 6)
        ids_layout.addLayout(actions)
        self.lbl_info = QLabel(
            "A conferência compara as side ops dos .mgsv escolhidos com as instaladas em mod\\quests "
            "(pasta mod da tela principal) e entre si. IDs baixos entram antes do corte do limite do save; "
            "a faixa padrão 30360–30399 estava sem dono na wiki quando conferi. Clique em Manter/Trocar "
            "para alternar; dois cliques em Novo ID para digitar um número.")
        self.lbl_info.setWordWrap(True)
        self.lbl_info.setSizePolicy(QSizePolicy.Ignored, QSizePolicy.Preferred)
        ids_layout.addWidget(self.lbl_info)
        layout.addWidget(ids_group)

        self.tree = QTreeWidget()
        self.tree.setSizePolicy(QSizePolicy.Ignored, QSizePolicy.Expanding)
        self.tree.setColumnCount(len(self.COLS))
        self.tree.setHeaderLabels(["Ação", "ID", "Nome", "Arquivo", "Pacote .mgsv",
                                   "Situação", "Novo ID", "Slot previsto"])
        self.tree.setSelectionMode(QTreeWidget.SingleSelection)
        self.tree.setColumnWidth(0, 82)
        self.tree.setColumnWidth(1, 66)
        self.tree.setColumnWidth(2, 230)
        self.tree.setColumnWidth(3, 145)
        self.tree.setColumnWidth(4, 155)
        self.tree.setColumnWidth(5, 260)
        self.tree.setColumnWidth(6, 80)
        self.tree.setColumnWidth(7, 100)
        self.tree.itemClicked.connect(self.on_click)
        self.tree.itemDoubleClicked.connect(self.on_double)
        layout.addWidget(self.tree, 1)

        output_group = QGroupBox("3) Onde salvar os .mgsv corrigidos")
        output_layout = QHBoxLayout(output_group)
        self.default_out = os.path.join(self.logic.get_base_path(), "pacotes_corrigidos")
        self.v_out = Value(self.app.cfg.get("id_out") or self.default_out)
        self.out_entry = QLineEdit(self.v_out.get())
        self.out_entry.setSizePolicy(QSizePolicy.Ignored, QSizePolicy.Fixed)
        self.out_entry.textChanged.connect(self.v_out.set)
        self.v_out.changed.connect(self.out_entry.setText)
        output_layout.addWidget(self.out_entry, 1)
        self._button("Procurar...", self.pick_out, output_layout)
        self._button("Pasta do programa", lambda: self.v_out.set(self.default_out), output_layout)
        layout.addWidget(output_group)
        footer = QHBoxLayout()
        self.lbl = QLabel()
        footer.addWidget(self.lbl, 1)
        self._button("Ajuda", self.show_help, footer)
        self._button("Gerar .mgsv corrigidos", self.generate, footer)
        layout.addLayout(footer)

    def show_help(self):
        QMessageBox.information(
            self, "Ajuda - Conflitos / Trocar ID",
            "1. Escolha os arquivos .mgsv que deseja conferir. Se a pasta mod estiver "
            "configurada na tela principal, a comparação também inclui as missões instaladas.\n\n"
            "2. Linhas vermelhas serão geradas com outro ID; clique em Manter/Trocar para "
            "alternar a decisão. Para missões repetidas com IDs diferentes, selecione a cópia "
            "que deseja conservar e use “Manter só esta cópia”.\n\n"
            "3. Ajuste a faixa de IDs e use “Sugerir IDs livres”, ou dê duplo clique na célula "
            "Novo ID para informar um número manualmente.\n\n"
            "4. Escolha a pasta de saída e clique em “Gerar .mgsv corrigidos”.")

    @staticmethod
    def _button(text, callback, layout, row=None, column=None):
        button = QPushButton(text)
        button.clicked.connect(callback)
        if row is not None and column is not None:
            layout.addWidget(button, row, column)
        else:
            layout.addWidget(button)
        return button

    def apply_theme(self):
        theme = self.app.theme
        self.setFont(self.app.root.font())
        self.setStyleSheet(self.app.root.styleSheet() + """
            QDialog { background-color: %s; }
        """ % App._rgba(theme["bg"], 246))
        self.banner.setStyleSheet(
            "background-color: %s; color: %s; border: 1px solid %s;" %
            (App._rgba(theme["field"], 225), theme["fg"], theme["border"]))
        self.lbl_mod.setStyleSheet("color: %s; background: transparent;" % theme["dim"])

    def pick_files(self):
        files, _ = QFileDialog.getOpenFileNames(
            self, "Escolha o(s) .mgsv a verificar", "", "MGSV mod (*.mgsv);;Todos os arquivos (*)")
        for path in files:
            if path not in self.files:
                self.files.append(path)
        self.refresh_files()
        if self.files:
            self.analyze()

    def remove_file(self):
        for index in sorted((self.lst.row(item) for item in self.lst.selectedItems()), reverse=True):
            del self.files[index]
        self.refresh_files()
        self.analyze()

    def refresh_files(self):
        self.lst.clear()
        self.lst.addItems(self.files)

    def pick_out(self):
        directory = QFileDialog.getExistingDirectory(self, "Pasta de saída", self.v_out.get())
        if directory:
            self.v_out.set(directory)

    def analyze(self, quiet=False):
        app = self.app
        qdir = app.quests_dir()
        self.has_mod = bool(qdir and os.path.isdir(qdir))
        self.lbl_mod.setText(("Comparando com: " + qdir) if self.has_mod
                             else "Pasta mod não definida na tela principal")
        self.packs = [self.logic.PackIndex(path) for path in self.files]
        self.bad = [pack.name for pack in self.packs if not pack.quests]
        self.items = self.logic.collect_items(
            qdir, self.packs, app.v_lang.get(), ref_packs=getattr(app, "packs", []))
        self.conflicts = self.logic.find_conflicts(self.items)
        self.dups = self.logic.find_duplicates(self.items)
        self.dup_of = dict((item.key, group) for group in self.dups for item in group)
        self.dropped = set()
        for group in self.dups:
            kept = self.kept_key(group)
            if kept:
                self.dropped.update(item.key for item in group if item.key != kept)
        live = [item for item in self.items if item.key not in self.dropped]
        self.conflicts = self.logic.find_conflicts(live)
        self.plan = dict((item.key, {"item": item, "change": False, "new": None})
                         for item in self.items)
        for group in self.conflicts.values():
            keeper = self.logic.pick_keeper(group)
            for item in group:
                if item is not keeper and item.patchable:
                    self.plan[item.key]["change"] = True
        self.assign_all(refresh=False)
        self.refresh()
        if self.bad and not quiet:
            QMessageBox.warning(
                self, "Conflitos / Trocar ID",
                "Nenhuma side op (GameDir/mod/quests/*.lua) encontrada em:\n" +
                "\n".join(self.bad))

    def kept_key(self, group):
        key = self.dup_keep.get(group[0].norm)
        return key if key in [item.key for item in group] else None

    def keep_only_selected(self):
        selection = self.tree.selectedItems()
        if not selection:
            QMessageBox.information(
                self, "Repetidas", 'Clique primeiro numa linha marcada como "MESMA MISSÃO".')
            return
        key = str(selection[0].data(0, Qt.UserRole))
        item = self.plan[key]["item"] if key in self.plan else None
        group = self.dup_of.get(key)
        if not item or not group:
            QMessageBox.information(
                self, "Repetidas", "Esta linha não tem cópia repetida (mesma missão com outro ID).")
            return
        if self.kept_key(group) == key:
            self.dup_keep.pop(group[0].norm, None)
        else:
            self.dup_keep[group[0].norm] = key
        self.analyze(quiet=True)
        for index in range(self.tree.topLevelItemCount()):
            row = self.tree.topLevelItem(index)
            if row.data(0, Qt.UserRole) == key:
                row.setSelected(True)
                break

    def used_ids(self, exclude=None):
        used = set(item.num for item in self.items if item.num is not None)
        for key, plan in self.plan.items():
            if plan["new"] and key != exclude:
                used.add(plan["new"])
        return used

    def free_id(self, exclude=None):
        try:
            low, high = int(self.v_lo.get()), int(self.v_hi.get())
        except (TypeError, ValueError):
            return None
        result = self.logic.suggest_ids(1, self.used_ids(exclude), low, high)
        return result[0] if result else None

    def assign_all(self, refresh=True):
        missing = 0
        for key, plan in self.plan.items():
            if plan["change"] and not plan["new"]:
                number = self.free_id(exclude=key)
                if number:
                    plan["new"] = number
                else:
                    missing += 1
        if missing:
            QMessageBox.warning(
                self, "Sem IDs livres",
                "A faixa informada não tem IDs livres suficientes (%d sem ID). Aumente a faixa." %
                missing)
        if refresh:
            self.refresh()

    def slot_of(self, number):
        try:
            first, maximum = int(self.app.v_first.get()), int(self.app.v_qmax.get())
        except (TypeError, ValueError):
            return None
        numbers = set(quest.num for quest in self.app.quests
                      if quest.installed and quest.num is not None and
                      quest.stem not in self.app.disabled)
        for plan in self.plan.values():
            item = plan["item"]
            if item.packs and item.key not in self.dropped:
                num = plan["new"] if plan["change"] and plan["new"] else item.num
                if num is not None:
                    numbers.add(num)
        for plan in self.plan.values():
            item = plan["item"]
            if plan["change"] and item.installed and item.num is not None and item.num != plan["new"]:
                numbers.discard(item.num)
        if number not in numbers:
            return None
        slot = first + sorted(numbers).index(number)
        return slot, slot > maximum - 1

    def _title(self, obj, length=60):
        title = (obj.title or "").strip()
        return (title[:length - 1] + "…") if len(title) > length else title

    def _src(self, obj):
        if obj.installed and not obj.packs:
            return "instalada" + (" - %s" % obj.title_src if obj.title_src else "")
        return obj.packs[0].name if obj.packs else "instalada"

    def _lab(self, obj):
        title = self._title(obj)
        return "q%05d%s [%s]" % (
            obj.num, (' "%s"' % title) if title else "", self._src(obj))

    def _where(self, obj):
        title = self._title(obj)
        origin = " (instalada)" if obj.installed and not obj.packs else (
            " (%s)" % obj.packs[0].name if obj.packs else "")
        return "%s%s%s" % (obj.stem, (' "%s"' % title) if title else "", origin)

    def status_of(self, item, in_conflict, group):
        duplicate_group = self.dup_of.get(item.key)
        if duplicate_group and self.kept_key(duplicate_group):
            if item.key in self.dropped:
                keeper = [obj for obj in duplicate_group
                          if obj.key == self.kept_key(duplicate_group)][0]
                return "REPETIDA: não instale (fica %s)" % self._where(keeper)
            if not in_conflict:
                return "MANTIDA (repetição resolvida)"
        duplicates = [obj for obj in self.dup_of.get(item.key, []) if obj is not item]
        if duplicate_group and self.kept_key(duplicate_group):
            duplicates = []
        duplicate_text = ("MESMA MISSÃO com outro ID: " +
                          ", ".join(self._where(obj) for obj in duplicates)) if duplicates else ""
        if not in_conflict:
            if duplicate_text:
                return duplicate_text
            return "ID livre (sem conflito)" + (
                "; já instalada" if item.installed and item.packs else "")
        others = [obj for obj in group if obj is not item]
        text = "CONFLITA com " + ", ".join(self._where(obj) for obj in others)
        return text + ("  |  " + duplicate_text if duplicate_text else "")

    def set_banner(self, kind, text):
        theme = self.app.theme
        colors = {"ok": ("#1e7a3c", "#ffffff"), "bad": ("#b3261e", "#ffffff"),
                  "warn": ("#b26a00", "#ffffff"),
                  "idle": (App._rgba(theme["field"], 225), theme["dim"])}
        background, foreground = colors[kind]
        self.banner.setText(text)
        self.banner.setStyleSheet(
            "background-color: %s; color: %s; border: 1px solid %s;" %
            (background, foreground, theme["border"]))

    def verdict(self):
        if not self.files:
            return "idle", "Escolha um ou mais .mgsv para verificar se há conflito de ID."
        if self.bad and len(self.bad) == len(self.files):
            return "warn", ("Nenhuma side op encontrada nos arquivos escolhidos "
                            "(esperado: GameDir/mod/quests/*.lua dentro do .mgsv).")
        incomplete = ""
        if not self.has_mod:
            incomplete = ("\nAtenção: a pasta mod não está definida na tela principal, então comparei só "
                          "os arquivos escolhidos entre si, não com o que já está instalado.")
        if self.bad:
            incomplete += "\nSem side ops (ignorados): " + ", ".join(self.bad)
        pack_conflicts = dict((num, group) for num, group in self.conflicts.items()
                              if any(item.packs for item in group))
        duplicate_lines, resolved = [], []
        for group in self.dups:
            kept = self.kept_key(group)
            if kept:
                keeper = [obj for obj in group if obj.key == kept][0]
                resolved.append("instale só %s; não instale %s" % (
                    self._lab(keeper), ", ".join(self._lab(obj) for obj in group if obj is not keeper)))
                continue
            duplicate_lines.append(" = ".join(self._lab(item) for item in group))
        duplicate_text = ""
        if duplicate_lines:
            duplicate_text = ("\n⚠ MESMA MISSÃO com ID diferente (%d): o conteúdo é igual, só o ID mudou. "
                              "Instalar as duas faz a missão aparecer duas vezes e gasta slots a mais; "
                              "mantenha só uma.\n%s" %
                              (len(duplicate_lines), "\n".join(duplicate_lines)))
        if resolved:
            duplicate_text += "\n✔ Repetição resolvida por você: " + " | ".join(resolved)
        pack_conflicts = dict((num, group) for num, group in pack_conflicts.items()
                              if any(item.key not in self.dropped for item in group))
        if not pack_conflicts:
            checked = sum(1 for item in self.items if item.packs and item.key not in self.dropped)
            if duplicate_lines:
                return "warn", ("Sem conflito de ID (%d side op(s) verificada(s)), mas há repetição.%s%s" %
                                (checked, duplicate_text, incomplete))
            kind = "ok" if self.has_mod else "warn"
            return kind, ("✔ Nenhum conflito de ID (%d side op(s) verificada(s)). "
                          "Pode instalar via Snakebite normalmente.%s%s" %
                          (checked, duplicate_text, incomplete))
        lines = []
        for number in sorted(pack_conflicts):
            group = pack_conflicts[number]
            lines.append("q%05d: %s" % (number, "  ×  ".join(
                "%s%s [%s]" % (item.stem, (' "%s"' % self._title(item)) if item.title else "",
                               self._src(item)) for item in group)))
            if len(set(item.title for item in group if item.title)) > 1:
                lines.append("   ↳ são missões DIFERENTES que usam o mesmo ID")
        return "bad", ("✖ CONFLITO em %d ID(s): não instale esses .mgsv como estão. "
                       "Gere a versão corrigida abaixo.\n%s%s%s" %
                       (len(pack_conflicts), "\n".join(lines), duplicate_text, incomplete))

    def refresh(self):
        self.tree.clear()
        conflict_nums = set(self.conflicts)
        theme = self.app.theme
        for item in self.items:
            conflict = item.num in conflict_nums
            if not item.packs and not conflict and item.key not in self.dup_of:
                continue
            plan = self.plan[item.key]
            group = self.conflicts.get(item.num, [])
            if item.key in self.dropped:
                action = "Ignorar"
            elif plan["change"]:
                action = "Trocar →"
            else:
                action = "Manter"
            target = plan["new"] if plan["change"] and plan["new"] else (
                item.num if item.packs else None)
            if item.key in self.dropped:
                target = None
            slot = self.slot_of(target) if target else None
            slot_text = ""
            if slot:
                slot_text = ("FORA (#%d)" % slot[0]) if slot[1] else "#%d" % slot[0]
            row = QTreeWidgetItem([
                action, item.qid or "?", item.title or "(sem nome)", item.stem + ".lua",
                item.packs[0].name if item.packs else "instalada",
                self.status_of(item, conflict, group),
                ("q%05d" % plan["new"]) if plan["new"] else "", slot_text])
            row.setData(0, Qt.UserRole, item.key)
            if item.key in self.dropped:
                App._tint_row(row, theme["dim"], 42, len(self.COLS))
                for column in range(len(self.COLS)):
                    row.setForeground(column, QColor(theme["dim"]))
            elif plan["change"]:
                App._tint_row(row, theme["bad"], 76, len(self.COLS))
            elif not item.packs:
                App._tint_row(row, theme["dim"], 34, len(self.COLS))
                for column in range(len(self.COLS)):
                    row.setForeground(column, QColor(theme["dim"]))
            elif conflict:
                App._tint_row(row, theme["warn"], 48, len(self.COLS))
            else:
                App._tint_row(row, theme["good"], 26, len(self.COLS))
            self.tree.addTopLevelItem(row)
        kind, text = self.verdict()
        self.set_banner(kind, text)
        count = sum(1 for plan in self.plan.values() if plan["change"])
        stuck = [item for group in self.conflicts.values() for item in group if not item.patchable]
        if not self.files:
            self.lbl.setText("")
        else:
            message = "%d side op(s) a trocar de ID" % count
            if stuck:
                message += "  |  %d instalada(s) sem .mgsv mantêm o ID" % len(stuck)
            self.lbl.setText(message)
            self.lbl.setStyleSheet("color: %s; background: transparent;" %
                                   (theme["bad"] if kind == "bad" else theme["good"]))

    def on_click(self, item, column):
        if column != 0:
            return
        key = str(item.data(0, Qt.UserRole))
        plan = self.plan[key]
        if not plan["item"].patchable or key in self.dropped:
            return
        plan["change"] = not plan["change"]
        if plan["change"] and not plan["new"]:
            plan["new"] = self.free_id(exclude=key)
        elif not plan["change"]:
            plan["new"] = None
        self.refresh()

    def on_double(self, item, column):
        if column != 6:
            return
        key = str(item.data(0, Qt.UserRole))
        if key not in self.plan or not self.plan[key]["item"].patchable:
            return
        plan = self.plan[key]
        initial = plan["new"] or self.free_id(exclude=key) or 30360
        number, accepted = QInputDialog.getInt(
            self, "Novo ID", "Número do novo ID (5 dígitos, ex.: 30360):",
            initial, 10000, 99999)
        if not accepted:
            return
        if number in self.used_ids(exclude=key):
            QMessageBox.warning(self, "Novo ID", "O ID q%05d já está em uso." % number)
            return
        plan["change"], plan["new"] = True, number
        self.refresh()

    def generate(self):
        todo = [plan for plan in self.plan.values()
                if plan["change"] and plan["item"].key not in self.dropped]
        if not self.files:
            QMessageBox.information(self, "Gerar", "Escolha um ou mais .mgsv primeiro.")
            return
        if not todo:
            QMessageBox.information(
                self, "Gerar", "Nenhuma side op marcada para trocar de ID.\n"
                "(Sem conflitos: instale o .mgsv original pelo Snakebite.)")
            return
        if any(not plan["new"] for plan in todo):
            QMessageBox.warning(
                self, "Gerar", 'Há side ops marcadas sem novo ID. Use "Sugerir IDs livres".')
            return
        output = self.v_out.get().strip().strip('"')
        if not output:
            QMessageBox.warning(self, "Gerar", "Defina a pasta de saída.")
            return
        try:
            os.makedirs(output, exist_ok=True)
        except OSError as error:
            QMessageBox.critical(self, "Gerar", "Não consegui criar a pasta de saída:\n%s" % error)
            return
        try:
            self.app.cfg["id_lo"], self.app.cfg["id_hi"] = int(self.v_lo.get()), int(self.v_hi.get())
            self.app.cfg["id_out"] = output
            self.app.save_cfg()
        except (TypeError, ValueError):
            pass

        by_pack = {}
        for plan in todo:
            by_pack.setdefault(plan["item"].packs[0].path, []).append(plan)
        report = []
        for path, plans in by_pack.items():
            mapping = dict((plan["item"].stem,
                            self.logic.with_number(plan["item"].stem, plan["new"]))
                           for plan in plans)
            base = os.path.splitext(os.path.basename(path))[0]
            base = re.sub(r"(_q\d{5})+$", "", base)
            out_path = os.path.join(
                output, base + "_" + "_".join(self.logic.qid_of(number)
                                               for number in mapping.values()) + ".mgsv")
            if os.path.abspath(out_path) == os.path.abspath(path):
                report.append("ERRO: a saída seria o próprio arquivo de origem (%s). "
                              "Escolha outra pasta." % path)
                continue
            try:
                warnings = self.logic.renumber_mgsv(path, mapping, out_path)
            except Exception as error:
                report.append("ERRO em %s: %s" % (os.path.basename(path), error))
                continue
            report.append("OK  %s\n    %s" % (
                out_path, "; ".join("%s -> %s" % (self.logic.qid_of(old),
                                                  self.logic.qid_of(new))
                                    for old, new in mapping.items())))
            report.extend("    AVISO: " + warning for warning in warnings)
        report.extend(["", "Próximos passos: no Snakebite, desinstale o pacote antigo e instale o "
                       "novo .mgsv. Depois, na tela principal, use Recarregar.",
                       "Obs.: o progresso salvo da missão antiga fica ligado ao ID antigo; a "
                       "renumerada conta como missão nova."])
        self.show_report("\n".join(report), output)

    def show_report(self, text, folder=None):
        dialog = QDialog(self)
        dialog.setWindowTitle("Resultado")
        dialog.resize(900, 420)
        layout = QVBoxLayout(dialog)
        box = QPlainTextEdit()
        box.setReadOnly(True)
        box.setPlainText(text)
        layout.addWidget(box, 1)
        buttons = QHBoxLayout()
        if folder:
            self._button("Abrir pasta de saída",
                         lambda: self.logic.open_folder(folder), buttons)
        buttons.addStretch(1)
        self._button("Fechar", dialog.accept, buttons)
        layout.addLayout(buttons)
        dialog.setStyleSheet(self.app.root.styleSheet() + """
            QDialog { background-color: %s; }
        """ % App._rgba(self.app.theme["bg"], 246))
        dialog.show()
        self._report_dialog = dialog


def run(logic):
    try:
        ctypes.windll.shcore.SetProcessDpiAwareness(1)
    except Exception:
        pass
    app = QApplication.instance() or QApplication(sys.argv)
    app.setApplicationName(logic.APP_TITLE)
    window = App(logic)
    window.root.show()
    return app.exec_()
