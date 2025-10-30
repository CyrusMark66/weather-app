import sys
import requests
from PyQt5.QtWidgets import (
    QApplication, QWidget, QLabel, QPushButton,
    QVBoxLayout, QLineEdit, QHBoxLayout, QMessageBox, QComboBox, QFrame, QGraphicsDropShadowEffect
)
from PyQt5.QtGui import QPixmap, QFont, QColor, QPalette, QLinearGradient, QBrush
from PyQt5.QtCore import Qt, QTimer, QPropertyAnimation, QRect

# ==========================
# 🔑 API KEY
# ==========================
API_KEY = "155f2aa4da1deb24e7bb48b4011614ee"  # Your API key


class WeatherApp(QWidget):
    def __init__(self):
        super().__init__()
        self.setWindowTitle("🌦️ Real-Time Weather App")
        self.setGeometry(300, 150, 420, 550)

        # Timer for auto-refresh
        self.timer = QTimer()
        self.timer.timeout.connect(self.auto_refresh)

        self.init_ui()

    def init_ui(self):
        # --- Layouts ---
        main_layout = QVBoxLayout()
        main_layout.setSpacing(15)
        main_layout.setContentsMargins(20, 20, 20, 20)

        # --- Title ---
        title = QLabel("🌍 Real-Time Weather App")
        title.setFont(QFont("Segoe UI", 18, QFont.Bold))
        title.setAlignment(Qt.AlignCenter)
        title.setStyleSheet("""
            color: white;
            font-weight: bold;
            letter-spacing: 1px;
        """)

        # Add a glow-like shadow effect to title
        shadow = QGraphicsDropShadowEffect()
        shadow.setBlurRadius(20)
        shadow.setColor(QColor(0, 0, 0))
        shadow.setOffset(0, 0)
        title.setGraphicsEffect(shadow)

        # --- Search Bar ---
        input_layout = QHBoxLayout()
        self.city_input = QLineEdit()
        self.city_input.setPlaceholderText("Enter city name (e.g. Nairobi)")
        self.city_input.setFont(QFont("Segoe UI", 12))
        self.city_input.setStyleSheet("""
            QLineEdit {
                border: 2px solid rgba(255,255,255,0.4);
                border-radius: 10px;
                padding: 8px;
                background-color: rgba(255,255,255,0.2);
                color: white;
            }
            QLineEdit:focus {
                border-color: white;
                background-color: rgba(255,255,255,0.3);
            }
        """)

        search_btn = QPushButton("Get Weather")
        search_btn.setFont(QFont("Segoe UI", 11, QFont.Bold))
        search_btn.setCursor(Qt.PointingHandCursor)
        search_btn.setStyleSheet("""
            QPushButton {
                background-color: qlineargradient(
                    spread:pad, x1:0, y1:0, x2:1, y2:1,
                    stop:0 #0078D7, stop:1 #00C6FF);
                border-radius: 10px;
                color: white;
                padding: 8px 15px;
            }
            QPushButton:hover {
                background-color: #00AEEF;
            }
        """)
        search_btn.clicked.connect(self.get_weather)

        input_layout.addWidget(self.city_input)
        input_layout.addWidget(search_btn)

        # --- Weather Card Frame ---
        self.card = QFrame()
        self.card.setStyleSheet("""
            QFrame {
                background-color: rgba(255, 255, 255, 0.25);
                border-radius: 20px;
                border: 1px solid rgba(255,255,255,0.3);
            }
        """)
        card_layout = QVBoxLayout(self.card)
        card_layout.setAlignment(Qt.AlignCenter)

        self.icon_label = QLabel()
        self.icon_label.setAlignment(Qt.AlignCenter)

        self.temp_label = QLabel("-- °C")
        self.temp_label.setFont(QFont("Segoe UI", 48, QFont.Bold))
        self.temp_label.setAlignment(Qt.AlignCenter)
        self.temp_label.setStyleSheet("color: white;")

        # Optional: Glow effect for the temperature label
        temp_glow = QGraphicsDropShadowEffect()
        temp_glow.setBlurRadius(30)
        temp_glow.setColor(QColor(0, 200, 255))
        temp_glow.setOffset(0, 0)
        self.temp_label.setGraphicsEffect(temp_glow)

        self.desc_label = QLabel("Weather Description")
        self.desc_label.setFont(QFont("Segoe UI", 16))
        self.desc_label.setAlignment(Qt.AlignCenter)
        self.desc_label.setStyleSheet("color: white;")

        self.extra_label = QLabel("Humidity: --% | Wind: -- km/h")
        self.extra_label.setFont(QFont("Segoe UI", 12))
        self.extra_label.setAlignment(Qt.AlignCenter)
        self.extra_label.setStyleSheet("color: #e0e0e0;")

        card_layout.addWidget(self.icon_label)
        card_layout.addWidget(self.temp_label)
        card_layout.addWidget(self.desc_label)
        card_layout.addWidget(self.extra_label)

        # --- Refresh Dropdown ---
        self.refresh_dropdown = QComboBox()
        self.refresh_dropdown.addItems(["No Auto-Refresh", "Every 1 Min", "Every 5 Min", "Every 10 Min"])
        self.refresh_dropdown.currentIndexChanged.connect(self.set_auto_refresh)
        self.refresh_dropdown.setStyleSheet("""
            QComboBox {
                background-color: rgba(255,255,255,0.2);
                color: white;
                padding: 5px;
                border-radius: 8px;
                border: 1px solid rgba(255,255,255,0.3);
            }
            QComboBox::drop-down {
                border: none;
            }
        """)

        # --- Add Widgets ---
        main_layout.addWidget(title)
        main_layout.addLayout(input_layout)
        main_layout.addWidget(self.card)
        main_layout.addWidget(self.refresh_dropdown)
        main_layout.addStretch()

        self.setLayout(main_layout)
        self.update_background("default")

    # -------------------------------
    # 🌐 Fetch Weather Data
    # -------------------------------
    def get_weather(self):
        city = self.city_input.text().strip()
        if not city:
            QMessageBox.warning(self, "Error", "Please enter a city name.")
            return

        # Default to Kenya if no country specified
        city_query = city if "," in city else f"{city},KE"
        url = f"https://api.openweathermap.org/data/2.5/weather?q={city_query}&appid={API_KEY}&units=metric"

        try:
            response = requests.get(url)
            data = response.json()

            if response.status_code == 200:
                temp = data["main"]["temp"]
                desc = data["weather"][0]["description"]
                humidity = data["main"]["humidity"]
                wind = data["wind"]["speed"]
                icon = data["weather"][0]["icon"]

                # Update UI
                self.temp_label.setText(f"{temp:.1f}°C")
                self.desc_label.setText(desc.capitalize())
                self.extra_label.setText(f"Humidity: {humidity}% | Wind: {wind} km/h")

                # Load weather icon
                icon_url = f"http://openweathermap.org/img/wn/{icon}@2x.png"
                pixmap = QPixmap()
                pixmap.loadFromData(requests.get(icon_url).content)
                self.icon_label.setPixmap(pixmap)

                # Update background and animate card
                self.update_background(desc)
                self.animate_card()
            else:
                QMessageBox.warning(self, "Error", f"City '{city}' not found.")
        except Exception as e:
            QMessageBox.critical(self, "Error", f"Unable to fetch data:\n{e}")

    # -------------------------------
    # 🕐 Auto Refresh
    # -------------------------------
    def set_auto_refresh(self):
        option = self.refresh_dropdown.currentText()
        if option == "No Auto-Refresh":
            self.timer.stop()
        else:
            minutes = int(option.split()[1])
            self.timer.start(minutes * 60 * 1000)

    def auto_refresh(self):
        if self.city_input.text():
            self.get_weather()

    # -------------------------------
    # 🎨 Dynamic Gradient Background
    # -------------------------------
    def update_background(self, condition):
        gradient = QLinearGradient(0, 0, 0, self.height())

        if "rain" in condition.lower():
            gradient.setColorAt(0, QColor(60, 80, 120))
            gradient.setColorAt(1, QColor(100, 120, 160))
        elif "cloud" in condition.lower():
            gradient.setColorAt(0, QColor(130, 130, 130))
            gradient.setColorAt(1, QColor(90, 90, 110))
        elif "clear" in condition.lower():
            gradient.setColorAt(0, QColor(255, 180, 70))
            gradient.setColorAt(1, QColor(255, 120, 40))
        elif "snow" in condition.lower():
            gradient.setColorAt(0, QColor(220, 240, 255))
            gradient.setColorAt(1, QColor(180, 200, 230))
        else:
            gradient.setColorAt(0, QColor(40, 60, 90))
            gradient.setColorAt(1, QColor(20, 30, 60))

        palette = QPalette()
        palette.setBrush(QPalette.Window, QBrush(gradient))
        self.setAutoFillBackground(True)
        self.setPalette(palette)

    # -------------------------------
    # 💫 Animation Effect
    # -------------------------------
    def animate_card(self):
        animation = QPropertyAnimation(self.card, b"geometry")
        animation.setDuration(600)
        animation.setStartValue(QRect(self.card.x(), self.card.y() + 20, self.card.width(), self.card.height()))
        animation.setEndValue(QRect(self.card.x(), self.card.y(), self.card.width(), self.card.height()))
        animation.start()


# -------------------------------
# 🚀 Run the App
# -------------------------------
if __name__ == "__main__":
    app = QApplication(sys.argv)
    window = WeatherApp()
    window.show()
    sys.exit(app.exec_())
