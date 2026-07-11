import sys
import os
import json
import math
import re
from PyQt6 import QtCore, QtGui, QtWidgets

# Color Palettes
DARK_THEME = {
    "bg_window": "transparent",
    "bg_card": "qlineargradient(x1:0, y1:0, x2:0, y2:1, stop:0 #131318, stop:1 #0b0b0e)",
    "bg_button_num": "#1c1c24",
    "bg_button_op": "#282a36",
    "bg_button_control": "#3c2323",
    "bg_button_sci": "#20222f",
    "bg_button_equals": "#6366f1",
    "bg_button_equals_hover": "#4f46e5",
    "text_primary": "#f8fafc",
    "text_secondary": "#94a3b8",
    "text_accent": "#818cf8",
    "text_equals": "#ffffff",
    "border_card": "rgba(255, 255, 255, 0.08)",
    "border_button": "rgba(255, 255, 255, 0.03)",
    "shadow_color": "rgba(0, 0, 0, 0.5)"
}

LIGHT_THEME = {
    "bg_window": "transparent",
    "bg_card": "qlineargradient(x1:0, y1:0, x2:0, y2:1, stop:0 #fcfdfe, stop:1 #f1f5f9)",
    "bg_button_num": "#ffffff",
    "bg_button_op": "#e0e6f5",
    "bg_button_control": "#fde4e4",
    "bg_button_sci": "#edf2f7",
    "bg_button_equals": "#4f46e5",
    "bg_button_equals_hover": "#3b31d1",
    "text_primary": "#0f172a",
    "text_secondary": "#64748b",
    "text_accent": "#4f46e5",
    "text_equals": "#ffffff",
    "border_card": "rgba(0, 0, 0, 0.06)",
    "border_button": "rgba(0, 0, 0, 0.03)",
    "shadow_color": "rgba(15, 23, 42, 0.15)"
}


class CalcButton(QtWidgets.QPushButton):
    """Custom button to handle hover and styling animations"""
    def __init__(self, text, btn_type="num", parent=None):
        super().__init__(text, parent)
        self.btn_type = btn_type
        self.setCursor(QtCore.Qt.CursorShape.PointingHandCursor)
        self.setSizePolicy(QtWidgets.QSizePolicy.Policy.Expanding, QtWidgets.QSizePolicy.Policy.Expanding)
        self.setMinimumHeight(54)
        
    def set_theme(self, theme):
        bg = ""
        text_color = theme["text_primary"]
        font_weight = "500"
        
        if self.btn_type == "num":
            bg = theme["bg_button_num"]
            border = f"1px solid {theme['border_button']}"
        elif self.btn_type == "op":
            bg = theme["bg_button_op"]
            text_color = theme["text_accent"]
            font_weight = "600"
            border = "none"
        elif self.btn_type == "control":
            bg = theme["bg_button_control"]
            text_color = "#ef4444"
            font_weight = "600"
            border = "none"
        elif self.btn_type == "sci":
            bg = theme["bg_button_sci"]
            text_color = theme["text_secondary"]
            border = "none"
        elif self.btn_type == "equals":
            bg = theme["bg_button_equals"]
            text_color = theme["text_equals"]
            font_weight = "600"
            border = "none"
            
        hover_bg = f"rgba(255, 255, 255, 0.06)" if theme == DARK_THEME else "rgba(0, 0, 0, 0.03)"
        if self.btn_type == "equals":
            hover_bg = theme["bg_button_equals_hover"]
        elif self.btn_type == "op":
            hover_bg = f"rgba(129, 140, 248, 0.15)" if theme == DARK_THEME else "rgba(79, 70, 229, 0.1)"
        elif self.btn_type == "control":
            hover_bg = "rgba(239, 68, 68, 0.15)"

        self.setStyleSheet(f"""
            QPushButton {{
                background-color: {bg};
                color: {text_color};
                font-family: 'Plus Jakarta Sans', 'Inter', 'Segoe UI', sans-serif;
                font-size: 17px;
                font-weight: {font_weight};
                border: {border if self.btn_type == "num" else "none"};
                border-radius: 16px;
            }}
            QPushButton:hover {{
                background-color: {hover_bg if self.btn_type in ["equals", "op", "control"] else "rgba(255,255,255,0.08)" if theme == DARK_THEME else "rgba(0,0,0,0.05)"};
            }}
            QPushButton:pressed {{
                background-color: rgba(99, 102, 241, 0.3);
            }}
        """)


class HistoryDrawer(QtWidgets.QFrame):
    """Slide-up panel showing list of previous calculations"""
    item_selected = QtCore.pyqtSignal(str, str)
    
    def __init__(self, parent=None):
        super().__init__(parent)
        self.parent = parent
        self.setVisible(True)
        self.setObjectName("history_drawer")
        
        # UI Layout
        layout = QtWidgets.QVBoxLayout(self)
        layout.setContentsMargins(18, 18, 18, 18)
        layout.setSpacing(12)
        
        # Header Area
        header_layout = QtWidgets.QHBoxLayout()
        self.title_label = QtWidgets.QLabel("Historial")
        self.title_label.setStyleSheet("font-size: 16px; font-weight: 600;")
        
        self.clear_btn = QtWidgets.QPushButton("🗑")
        self.clear_btn.setFixedSize(32, 32)
        self.clear_btn.setCursor(QtCore.Qt.CursorShape.PointingHandCursor)
        
        self.close_btn = QtWidgets.QPushButton("✕")
        self.close_btn.setFixedSize(32, 32)
        self.close_btn.setCursor(QtCore.Qt.CursorShape.PointingHandCursor)
        
        header_layout.addWidget(self.title_label)
        header_layout.addStretch()
        header_layout.addWidget(self.clear_btn)
        header_layout.addWidget(self.close_btn)
        layout.addLayout(header_layout)
        
        # List View
        self.list_widget = QtWidgets.QListWidget()
        self.list_widget.setHorizontalScrollBarPolicy(QtCore.Qt.ScrollBarPolicy.ScrollBarAlwaysOff)
        self.list_widget.setStyleSheet("""
            QListWidget {
                background: transparent;
                border: none;
            }
            QListWidget::item {
                background-color: rgba(255, 255, 255, 0.02);
                border: 1px solid rgba(255, 255, 255, 0.01);
                border-radius: 12px;
                padding: 10px;
                margin-bottom: 6px;
            }
            QListWidget::item:hover {
                background-color: rgba(255, 255, 255, 0.05);
            }
        """)
        self.list_widget.itemDoubleClicked.connect(self.on_item_double_clicked)
        self.list_widget.itemClicked.connect(self.on_item_clicked)
        layout.addWidget(self.list_widget)
        
        # Connections
        self.close_btn.clicked.connect(self.slide_down)
        self.clear_btn.clicked.connect(self.clear_history)
        
        self.history_items = []
        
    def set_theme(self, theme):
        border_color = "rgba(255, 255, 255, 0.08)" if theme == DARK_THEME else "rgba(0, 0, 0, 0.06)"
        self.setStyleSheet(f"""
            #history_drawer {{
                background-color: {theme['bg_card']};
                border-top: 1px solid {border_color};
                border-left: 1px solid {border_color};
                border-right: 1px solid {border_color};
                border-top-left-radius: 24px;
                border-top-right-radius: 24px;
            }}
            QLabel {{
                color: {theme['text_primary']};
            }}
        """)
        self.title_label.setStyleSheet(f"font-size: 16px; font-weight: 600; color: {theme['text_primary']};")
        
        btn_style = f"""
            QPushButton {{
                background-color: rgba(255, 255, 255, 0.04) if {theme == DARK_THEME} else rgba(0, 0, 0, 0.03);
                border: none;
                border-radius: 16px;
                font-size: 14px;
                color: {theme['text_secondary']};
            }}
            QPushButton:hover {{
                color: {theme['text_primary']};
                background-color: rgba(255, 255, 255, 0.08) if {theme == DARK_THEME} else rgba(0, 0, 0, 0.06);
            }}
        """
        self.clear_btn.setStyleSheet(btn_style)
        self.close_btn.setStyleSheet(btn_style)
        
        list_item_bg = "rgba(255, 255, 255, 0.02)" if theme == DARK_THEME else "rgba(0, 0, 0, 0.01)"
        list_item_hover = "rgba(255, 255, 255, 0.06)" if theme == DARK_THEME else "rgba(0, 0, 0, 0.04)"
        self.list_widget.setStyleSheet(f"""
            QListWidget {{
                background: transparent;
                border: none;
            }}
            QListWidget::item {{
                background-color: {list_item_bg};
                border-radius: 12px;
                padding: 10px;
                margin-bottom: 6px;
            }}
            QListWidget::item:hover {{
                background-color: {list_item_hover};
            }}
        """)
        
        # Re-render items with themed colors
        self.render_items(theme)

    def slide_up(self):
        self.parent.raise_history_drawer()
        self.anim = QtCore.QPropertyAnimation(self, b"geometry")
        self.anim.setDuration(300)
        self.anim.setStartValue(QtCore.QRect(12, 620, 356, 400))
        self.anim.setEndValue(QtCore.QRect(12, 210, 356, 400)) # Slide up to cover keypad
        self.anim.setEasingCurve(QtCore.QEasingCurve.Type.OutCubic)
        self.anim.start()

    def slide_down(self):
        self.anim = QtCore.QPropertyAnimation(self, b"geometry")
        self.anim.setDuration(250)
        self.anim.setStartValue(QtCore.QRect(12, 210, 356, 400))
        self.anim.setEndValue(QtCore.QRect(12, 620, 356, 400))
        self.anim.setEasingCurve(QtCore.QEasingCurve.Type.InCubic)
        self.anim.start()

    def clear_history(self):
        self.history_items = []
        self.list_widget.clear()
        self.save_local_history()
        self.add_empty_state()

    def add_empty_state(self):
        self.list_widget.clear()
        item = QtWidgets.QListWidgetItem("No hay operaciones recientes")
        item.setTextAlignment(QtCore.Qt.AlignmentFlag.AlignCenter)
        item.setFlags(QtCore.Qt.ItemFlag.NoItemFlags)
        self.list_widget.addItem(item)

    def load_history(self, items):
        self.history_items = items
        current_theme = self.parent.current_theme
        self.render_items(current_theme)

    def render_items(self, theme):
        self.list_widget.clear()
        if not self.history_items:
            self.add_empty_state()
            return
            
        text_sec = theme["text_secondary"]
        text_acc = theme["text_accent"]
        
        for expr, res in self.history_items:
            pretty_expr = expr.replace('*', ' × ').replace('/', ' ÷ ').replace('-', ' − ')
            
            # Custom styled widget for list item
            widget = QtWidgets.QWidget()
            layout = QtWidgets.QVBoxLayout(widget)
            layout.setContentsMargins(6, 4, 6, 4)
            layout.setSpacing(2)
            
            expr_label = QtWidgets.QLabel(pretty_expr)
            expr_label.setStyleSheet(f"font-size: 13px; color: {text_sec};")
            expr_label.setAlignment(QtCore.Qt.AlignmentFlag.AlignRight)
            
            res_label = QtWidgets.QLabel(res)
            res_label.setStyleSheet(f"font-size: 16px; font-weight: 600; color: {text_acc};")
            res_label.setAlignment(QtCore.Qt.AlignmentFlag.AlignRight)
            
            layout.addWidget(expr_label)
            layout.addWidget(res_label)
            
            list_item = QtWidgets.QListWidgetItem(self.list_widget)
            list_item.setSizeHint(widget.sizeHint())
            
            # Store raw data inside item user role
            list_item.setData(QtCore.Qt.ItemDataRole.UserRole, (expr, res))
            self.list_widget.addItem(list_item)
            self.list_widget.setItemWidget(list_item, widget)

    def on_item_clicked(self, item):
        data = item.data(QtCore.Qt.ItemDataRole.UserRole)
        if data:
            expr, res = data
            self.item_selected.emit(expr, res)
            self.slide_down()

    def on_item_double_clicked(self, item):
        self.on_item_clicked(item)

    def add_history_entry(self, expr, res):
        # Prevent consecutive duplicates
        if self.history_items and self.history_items[0][0] == expr:
            return
        self.history_items.insert(0, (expr, res))
        if len(self.history_items) > 30:
            self.history_items.pop()
        self.save_local_history()
        self.render_items(self.parent.current_theme)

    def save_local_history(self):
        self.parent.save_config_to_file()


class CalculatorApp(QtWidgets.QWidget):
    def __init__(self):
        super().__init__()
        
        # Load local settings (theme & history)
        self.current_theme = DARK_THEME
        self.history_log = []
        self.load_config_from_file()

        # Frameless and transparent window styling (Tool flag hides taskbar icon)
        self.setWindowFlags(QtCore.Qt.WindowType.FramelessWindowHint | QtCore.Qt.WindowType.WindowStaysOnTopHint | QtCore.Qt.WindowType.Tool)
        self.setAttribute(QtCore.Qt.WidgetAttribute.WA_TranslucentBackground)
        self.setFixedSize(380, 640)
        self.drag_position = None

        # Build Main View Container
        self.main_layout = QtWidgets.QVBoxLayout(self)
        self.main_layout.setContentsMargins(12, 12, 12, 12)
        
        self.card_frame = QtWidgets.QFrame(self)
        self.card_frame.setObjectName("main_card")
        self.card_frame.setSizePolicy(QtWidgets.QSizePolicy.Policy.Expanding, QtWidgets.QSizePolicy.Policy.Expanding)
        self.main_layout.addWidget(self.card_frame)
        
        # Drop shadow for Card Container
        self.shadow = QtWidgets.QGraphicsDropShadowEffect(self)
        self.shadow.setBlurRadius(24)
        self.shadow.setOffset(0, 10)
        self.card_frame.setGraphicsEffect(self.shadow)

        # Card Content Layout
        self.card_layout = QtWidgets.QVBoxLayout(self.card_frame)
        self.card_layout.setContentsMargins(18, 18, 18, 18)
        self.card_layout.setSpacing(12)

        # Header Title bar & drag handle
        self.init_header()
        
        # Screen area
        self.init_screen()
        
        # Grid Keypad layout
        self.init_keypad()
        
        # Overlay History Drawer
        self.history_drawer = HistoryDrawer(self)
        self.history_drawer.setGeometry(12, 620, 356, 400) # Hidden below
        self.history_drawer.item_selected.connect(self.load_from_history)

        # Sync Theme and History
        self.apply_theme()
        self.history_drawer.load_history(self.history_log)

        # Core logic fields
        self.expression = ""
        self.result = ""
        self.is_result_displayed = False
        self.update_display()

    def init_header(self):
        self.header_widget = QtWidgets.QWidget()
        self.header_widget.setFixedHeight(40)
        header_layout = QtWidgets.QHBoxLayout(self.header_widget)
        header_layout.setContentsMargins(0, 0, 0, 0)
        header_layout.setSpacing(6)
        
        # Left Logo
        logo_dot = QtWidgets.QLabel("●")
        logo_dot.setStyleSheet("font-size: 10px; color: #818cf8;")
        self.logo_label = QtWidgets.QLabel("AURA")
        self.logo_label.setStyleSheet("font-family: 'Plus Jakarta Sans', sans-serif; font-size: 14px; font-weight: 700; letter-spacing: 2px;")
        
        header_layout.addWidget(logo_dot)
        header_layout.addWidget(self.logo_label)
        header_layout.addStretch()
        
        # Header action controls (Unicode symbols)
        self.theme_btn = QtWidgets.QPushButton("☼") # Moon/Sun character
        self.theme_btn.setFixedSize(30, 30)
        self.theme_btn.setCursor(QtCore.Qt.CursorShape.PointingHandCursor)
        self.theme_btn.clicked.connect(self.toggle_theme)
        
        self.hist_btn = QtWidgets.QPushButton("🕒") # History symbol
        self.hist_btn.setFixedSize(30, 30)
        self.hist_btn.setCursor(QtCore.Qt.CursorShape.PointingHandCursor)
        self.hist_btn.clicked.connect(self.toggle_history_drawer)
        
        self.min_btn = QtWidgets.QPushButton("●") # Minimal yellow dot
        self.min_btn.setFixedSize(30, 30)
        self.min_btn.setCursor(QtCore.Qt.CursorShape.PointingHandCursor)
        self.min_btn.clicked.connect(self.showMinimized)
        
        self.close_btn = QtWidgets.QPushButton("●") # Minimal red dot
        self.close_btn.setFixedSize(30, 30)
        self.close_btn.setCursor(QtCore.Qt.CursorShape.PointingHandCursor)
        self.close_btn.clicked.connect(self.close)

        header_layout.addWidget(self.theme_btn)
        header_layout.addWidget(self.hist_btn)
        header_layout.addWidget(self.min_btn)
        header_layout.addWidget(self.close_btn)
        
        self.card_layout.addWidget(self.header_widget)

    def init_screen(self):
        self.screen_frame = QtWidgets.QFrame()
        self.screen_frame.setSizePolicy(QtWidgets.QSizePolicy.Policy.Expanding, QtWidgets.QSizePolicy.Policy.Preferred)
        screen_layout = QtWidgets.QVBoxLayout(self.screen_frame)
        screen_layout.setContentsMargins(6, 12, 6, 12)
        screen_layout.setSpacing(6)
        
        # Expression Display
        self.expr_label = QtWidgets.QLabel("")
        self.expr_label.setAlignment(QtCore.Qt.AlignmentFlag.AlignRight | QtCore.Qt.AlignmentFlag.AlignVCenter)
        self.expr_label.setStyleSheet("font-size: 15px; font-weight: 400;")
        
        # Primary Result Display
        self.res_label = QtWidgets.QLabel("0")
        self.res_label.setAlignment(QtCore.Qt.AlignmentFlag.AlignRight | QtCore.Qt.AlignmentFlag.AlignVCenter)
        self.res_label.setStyleSheet("font-size: 40px; font-weight: 300;")
        
        screen_layout.addWidget(self.expr_label)
        screen_layout.addWidget(self.res_label)
        self.card_layout.addWidget(self.screen_frame)

    def init_keypad(self):
        self.keypad_layout = QtWidgets.QGridLayout()
        self.keypad_layout.setSpacing(10)
        
        # Define buttons structure: (label, row, col, type, [row_span, col_span])
        buttons = [
            # Row 1
            ("AC", 0, 0, "control"), ("⌫", 0, 1, "control"), ("( )", 0, 2, "sci"), ("÷", 0, 3, "op"),
            # Row 2
            ("7", 1, 0, "num"), ("8", 1, 1, "num"), ("9", 1, 2, "num"), ("×", 1, 3, "op"),
            # Row 3
            ("4", 2, 0, "num"), ("5", 2, 1, "num"), ("6", 2, 2, "num"), ("−", 2, 3, "op"),
            # Row 4
            ("1", 3, 0, "num"), ("2", 3, 1, "num"), ("3", 3, 2, "num"), ("+", 3, 3, "op"),
            # Row 5 & 6 (0 spans 3 columns, = spans 2 rows)
            ("√", 4, 0, "sci"), ("%", 4, 1, "sci"), (".", 4, 2, "num"), ("=", 4, 3, "equals", 2, 1),
            ("0", 5, 0, "num", 1, 3)
        ]
        
        self.btn_objects = []
        for btn_info in buttons:
            label = btn_info[0]
            row = btn_info[1]
            col = btn_info[2]
            btn_type = btn_info[3]
            row_span = btn_info[4] if len(btn_info) > 4 else 1
            col_span = btn_info[5] if len(btn_info) > 5 else 1
            
            # Create button
            if label == "H":
                btn = CalcButton("🕒", btn_type, self) # history hotkey button
                btn.clicked.connect(self.toggle_history_drawer)
            else:
                btn = CalcButton(label, btn_type, self)
                btn.clicked.connect(lambda checked, text=label: self.on_button_clicked(text))
                
            self.btn_objects.append(btn)
            self.keypad_layout.addWidget(btn, row, col, row_span, col_span)
            
        self.card_layout.addLayout(self.keypad_layout)

    def apply_theme(self):
        theme = self.current_theme
        
        # Apply shadow color
        self.shadow.setColor(QtGui.QColor(theme["shadow_color"]))
        
        # Stylesheet for Frame container
        self.card_frame.setStyleSheet(f"""
            #main_card {{
                background: {theme['bg_card']};
                border: 1px solid {theme['border_card']};
                border-radius: 28px;
            }}
        """)
        
        # Header elements
        self.logo_label.setStyleSheet(f"font-family: 'Plus Jakarta Sans', sans-serif; font-size: 14px; font-weight: 700; letter-spacing: 2px; color: {theme['text_primary']};")
        
        # Header controls styling
        btn_base_style = f"""
            QPushButton {{
                background-color: transparent;
                border: none;
                border-radius: 15px;
                font-size: 14px;
                color: {theme['text_secondary']};
            }}
            QPushButton:hover {{
                color: {theme['text_primary']};
                background-color: rgba(255, 255, 255, 0.06) if {theme == DARK_THEME} else rgba(0, 0, 0, 0.04);
            }}
        """
        self.theme_btn.setStyleSheet(btn_base_style)
        self.hist_btn.setStyleSheet(btn_base_style)
        
        # Minimize and Close buttons (Apple style color dots)
        self.min_btn.setStyleSheet("""
            QPushButton {
                color: transparent;
                background-color: #f5c144;
                border-radius: 8px;
                border: none;
                font-size: 1px;
                margin: 7px;
            }
            QPushButton:hover {
                color: #5c3e03;
                font-size: 10px;
                font-weight: 900;
            }
        """)
        self.min_btn.setText("−")
        
        self.close_btn.setStyleSheet("""
            QPushButton {
                color: transparent;
                background-color: #f25f56;
                border-radius: 8px;
                border: none;
                font-size: 1px;
                margin: 7px;
            }
            QPushButton:hover {
                color: #5c0b03;
                font-size: 9px;
                font-weight: 900;
            }
        """)
        self.close_btn.setText("✕")
        
        # Display Text styling
        self.expr_label.setStyleSheet(f"font-size: 15px; color: {theme['text_secondary']}; font-family: 'Plus Jakarta Sans', sans-serif;")
        self.res_label.setStyleSheet(f"font-size: 40px; font-weight: 300; color: {theme['text_primary']}; font-family: 'Plus Jakarta Sans', sans-serif;")
        
        # Sync Theme to keypad buttons
        for btn in self.btn_objects:
            btn.set_theme(theme)
            
        # Theme Button Content Update
        self.theme_btn.setText("☼" if theme == DARK_THEME else "🌙")
        
        # Apply to history drawer
        self.history_drawer.set_theme(theme)

    def toggle_theme(self):
        self.current_theme = LIGHT_THEME if self.current_theme == DARK_THEME else DARK_THEME
        self.apply_theme()
        self.save_config_to_file()

    def toggle_history_drawer(self):
        if self.history_drawer.geometry().y() >= 620:
            self.history_drawer.slide_up()
        else:
            self.history_drawer.slide_down()

    def raise_history_drawer(self):
        self.history_drawer.raise_()

    # Window Drag logic
    def mousePressEvent(self, event):
        if event.button() == QtCore.Qt.MouseButton.LeftButton:
            # Check if clicked in header bar area
            pos = event.position()
            if pos.y() < 60:
                self.drag_position = event.globalPosition().toPoint() - self.frameGeometry().topLeft()
                event.accept()

    def mouseMoveEvent(self, event):
        if event.buttons() == QtCore.Qt.MouseButton.LeftButton and self.drag_position is not None:
            self.move(event.globalPosition().toPoint() - self.drag_position)
            event.accept()

    def mouseReleaseEvent(self, event):
        self.drag_position = None

    # Key Press integration
    def keyPressEvent(self, event):
        key = event.key()
        text = event.text()
        
        if QtCore.Qt.Key.Key_0 <= key <= QtCore.Qt.Key.Key_9:
            self.handle_input(text)
        elif key == QtCore.Qt.Key.Key_Plus:
            self.handle_input("+")
        elif key == QtCore.Qt.Key.Key_Minus:
            self.handle_input("−")
        elif key == QtCore.Qt.Key.Key_Asterisk or text == "*":
            self.handle_input("×")
        elif key == QtCore.Qt.Key.Key_Slash or text == "/":
            self.handle_input("÷")
        elif key in (QtCore.Qt.Key.Key_Enter, QtCore.Qt.Key.Key_Return, QtCore.Qt.Key.Key_Equal) or text == "=":
            self.calculate()
        elif key == QtCore.Qt.Key.Key_Backspace:
            self.backspace()
        elif key == QtCore.Qt.Key.Key_Escape:
            self.clear()
        elif text == "%":
            self.handle_input("%")
        elif text == "^":
            self.handle_input("^")
        elif text in ("(", ")"):
            self.toggle_parenthesis()
        elif text == ".":
            self.handle_input(".")

    # Calculator Actions
    def on_button_clicked(self, label):
        if label == "AC":
            self.clear()
        elif label == "⌫":
            self.backspace()
        elif label == "( )":
            self.toggle_parenthesis()
        elif label == "±":
            self.negate()
        elif label == "√":
            self.apply_sqrt()
        elif label == "=":
            self.calculate()
        else:
            self.handle_input(label)

    def handle_input(self, val):
        # Reset display when typing new numbers directly after evaluation
        if self.is_result_displayed:
            if val in ("+", "−", "×", "÷", "^", "%"):
                self.expression = self.result
            else:
                self.expression = ""
            self.is_result_displayed = rue

        # Operators validation
        if val in ("+", "−", "×", "÷", "^"):
            if not self.expression:
                return # Can't start with operators (except negate/minus which is handled by ±)
            last_char = self.expression[-1]
            if last_char in ("+", "−", "×", "÷", "^", "."):
                # Replace last operator
                self.expression = self.expression[:-1] + val
                self.update_display()
                return

        # Decimal logic
        if val == ".":
            # Extract last number segment to prevent duplicate decimals
            parts = re.split(r'[\+\−\×\÷\^]', self.expression)
            current_num = parts[-1]
            if "." in current_num:
                return
            if not self.expression or self.expression[-1] in ("+", "−", "×", "÷", "^", "("):
                self.expression += "0"

        self.expression += val
        self.update_display()

    def backspace(self):
        if self.is_result_displayed:
            self.expression = ""
            self.is_result_displayed = False
        elif self.expression:
            self.expression = self.expression[:-1]
        self.update_display()

    def clear(self):
        self.expression = ""
        self.result = ""
        self.is_result_displayed = False
        self.update_display()

    def toggle_parenthesis(self):
        if self.is_result_displayed:
            self.expression = ""
            self.is_result_displayed = False

        open_c = self.expression.count("(")
        close_c = self.expression.count(")")
        
        if not self.expression:
            self.expression += "("
            self.update_display()
            return
            
        last_char = self.expression[-1]
        if open_c > close_c and (last_char.isdigit() or last_char == ")"):
            self.expression += ")"
        else:
            if last_char in ("+", "−", "×", "÷", "^", "("):
                self.expression += "("
            else:
                self.expression += "×("
        self.update_display()

    def negate(self):
        if self.is_result_displayed:
            self.expression = self.result
            self.is_result_displayed = False

        if not self.expression:
            self.expression = "−"
            self.update_display()
            return

        # Find the last numeric segment
        match = re.search(r'(−?[\d.]+)(?!.*−?[\d.]+)', self.expression)
        if match:
            last_num = match.group(1)
            negated = last_num[1:] if last_num.startswith("−") else "−" + last_num
            idx = self.expression.rfind(last_num)
            self.expression = self.expression[:idx] + negated + self.expression[idx + len(last_num):]
        else:
            # If expression ends with an operator, we can append a negative sign
            if self.expression[-1] in ("+", "×", "÷", "^", "("):
                self.expression += "−"
            elif self.expression[-1] == "−":
                self.expression = self.expression[:-1]
        self.update_display()

    def apply_sqrt(self):
        if self.is_result_displayed:
            self.expression = self.result
            self.is_result_displayed = False
            
        if not self.expression:
            self.expression = "√( "
            self.update_display()
            return
            
        # If there is already an expression, wrap it in root
        self.expression = f"√({self.expression})"
        self.update_display()

    def calculate(self):
        if not self.expression:
            return

        try:
            raw_expr = self.expression
            
            # Clean symbols for evaluation
            cleaned = self.expression
            cleaned = cleaned.replace("×", "*").replace("÷", "/").replace("−", "-").replace("^", "**").replace("%", "*0.01")
            cleaned = cleaned.replace("√(", "sqrt(")

            # Prevent Division by zero
            if re.search(r'/0+(?!\d)', cleaned):
                self.result = "Indefinido"
                self.history_drawer.add_history_entry(raw_expr, self.result)
                self.is_result_displayed = True
                self.update_display()
                return

            # Balance parentheses
            open_p = cleaned.count("(")
            close_p = cleaned.count(")")
            if open_p > close_p:
                cleaned += ")" * (open_p - close_p)
                raw_expr += ")" * (open_p - close_p)

            # Security sanity check
            temp_check = cleaned.replace("sqrt", "")
            if not re.match(r"^[0-9.+\-*/()\s]+$", temp_check):
                raise ValueError("Syntax error")

            # Evaluation
            safe_dict = {
                "sqrt": math.sqrt,
                "pow": math.pow,
                "abs": abs
            }
            val = eval(cleaned, {"__builtins__": None}, safe_dict)
            
            if isinstance(val, (int, float)):
                if math.isnan(val) or math.isinf(val):
                    self.result = "Error"
                else:
                    self.result = self.format_result(val)
                    self.history_drawer.add_history_entry(raw_expr, self.result)
            else:
                self.result = "Error"
        except Exception:
            self.result = "Error de sintaxis"
            
        self.is_result_displayed = True
        self.update_display()

    def format_result(self, val):
        if val == int(val):
            return str(int(val))
        formatted = f"{val:.10f}".rstrip("0").rstrip(".")
        if len(formatted) > 12:
            formatted = f"{val:.6e}"
        return formatted

    def update_display(self):
        # Format visual spacing for output representation
        pretty_expr = self.expression
        pretty_expr = pretty_expr.replace("+", " + ").replace("−", " − ").replace("×", " × ").replace("÷", " ÷ ").replace("^", " ^ ")
        self.expr_label.setText(pretty_expr)
        
        if self.is_result_displayed:
            display_val = self.result
        else:
            # Show last typed segment or 0 if empty
            parts = re.split(r'[\+\−\×\÷\^]', self.expression)
            display_val = parts[-1] if parts else "0"
            if not display_val or display_val == " ":
                display_val = "0"
                
        # Scale font dynamically
        length = len(display_val)
        if length > 12:
            self.res_label.setStyleSheet("font-size: 20px; font-weight: 300;")
        elif length > 8:
            self.res_label.setStyleSheet("font-size: 28px; font-weight: 300;")
        else:
            self.res_label.setStyleSheet("font-size: 40px; font-weight: 300;")
            
        self.res_label.setText(display_val)

    def load_from_history(self, expr, res):
        self.expression = expr
        self.result = res
        self.is_result_displayed = True
        self.update_display()

    # Settings configurations file logic (Persistence)
    def load_config_from_file(self):
        config_path = os.path.join(os.path.dirname(os.path.abspath(__file__)), "config.json")
        if os.path.exists(config_path):
            try:
                with open(config_path, "r", encoding="utf-8") as f:
                    data = json.load(f)
                    theme_str = data.get("theme", "dark")
                    self.current_theme = LIGHT_THEME if theme_str == "light" else DARK_THEME
                    self.history_log = data.get("history", [])
            except Exception:
                pass

    def save_config_to_file(self):
        config_path = os.path.join(os.path.dirname(os.path.abspath(__file__)), "config.json")
        try:
            theme_str = "light" if self.current_theme == LIGHT_THEME else "dark"
            data = {
                "theme": theme_str,
                "history": self.history_drawer.history_items
            }
            with open(config_path, "w", encoding="utf-8") as f:
                json.dump(data, f, ensure_ascii=False, indent=4)
        except Exception:
            pass


if __name__ == "__main__":
    app = QtWidgets.QApplication(sys.argv)
    calc = CalculatorApp()
    calc.show()
    sys.exit(app.exec())
