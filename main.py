import sys
import os
from PyQt5.QtWidgets import QApplication, QWidget, QLabel, QPushButton, QVBoxLayout, QComboBox, QHBoxLayout, QFrame
from PyQt5.QtCore import Qt, QTimer, QRectF, QUrl
from PyQt5.QtGui import QPainter, QBrush, QColor, QFont
from PyQt5.QtMultimedia import QSoundEffect

TEMPOS_POMODORO = {
    "5 minutos": (5, 2),
    "15 minutos": (15, 3),
    "25 minutos": (25, 5),
    "45 minutos": (45, 5),
    "60 minutos": (60, 10),
}

class BarraCircular(QWidget):
    def __init__(self, tamanho=200):
        super().__init__()
        self.tamanho = tamanho
        self.percentual = 1.0
        self.cor = QColor("#00ff00")
        self.setFixedSize(self.tamanho, self.tamanho)
    
    def atualizar(self, percentual, cor):
        self.percentual = percentual
        self.cor = QColor(cor)
        self.update()
    
    def paintEvent(self, event):
        painter = QPainter(self)
        painter.setRenderHint(QPainter.Antialiasing)
        ret = QRectF(0, 0, self.tamanho, self.tamanho)
        painter.setBrush(QColor("#333333"))
        painter.setPen(Qt.NoPen)
        painter.drawEllipse(ret)
        painter.setBrush(QBrush(self.cor))
        angulo = int(self.percentual * 360 * 16)
        painter.drawPie(ret, 90 * 16, -angulo)

class PomodoroAPP(QWidget):
    def __init__(self):
        super().__init__()
        self.setWindowTitle("Foco Pomodoro")
        self.setFixedSize(380, 460)
        self.setStyleSheet("background-color: #121212; font-family: 'Segoe UI';")
        self.minutos = 15
        self.pausa = 3
        self.segundos_restantes = self.minutos * 60
        self.em_pausa = False
        self.caminho_som = os.path.join(os.path.dirname(__file__), "alarme.wav")
        self.alarme = QSoundEffect()
        if os.path.exists(self.caminho_som):
            self.alarme.setSource(QUrl.fromLocalFile(self.caminho_som))
            self.alarme.setVolume(0.8)
        self.timer = QTimer()
        self.timer.timeout.connect(self.atualizar_tempo)
        self.criar_interface()
        self.combo.setCurrentText("15 minutos")
        self.atualizar_label()

    def criar_interface(self):
        layout_principal = QVBoxLayout()
        layout_principal.setAlignment(Qt.AlignCenter)
        layout_principal.setSpacing(20)
        self.combo = QComboBox()
        self.combo.addItems(TEMPOS_POMODORO.keys())
        self.combo.setStyleSheet("""
            QComboBox {
                background-color: #1f1f1f;
                border: 1px solid #444;
                padding: 10px;
                font-family: 'Segoe UI';
                font-size: 16px;
                color: #ffffff;
            }
            QComboBox QAbstractItemView {
                background-color: #1f1f1f;
                color: #ffffff;
                selection-background-color: #444;
                font-family: 'Segoe UI';
                font-size: 16px;
            }
        """)
        self.combo.currentTextChanged.connect(self.definir_tempo)
        self.barra = BarraCircular(tamanho=200)
        self.label_tempo = QLabel("15:00")
        self.label_tempo.setAlignment(Qt.AlignCenter)
        self.label_tempo.setStyleSheet("color: #00ff00;")
        self.label_tempo.setFont(QFont("Segoe UI", 28, QFont.Bold))
        self.botao_iniciar = QPushButton("Iniciar")
        self.botao_pausar = QPushButton("Pausar")
        self.botao_resetar = QPushButton("Redefinir")
        for botao in [self.botao_iniciar, self.botao_pausar, self.botao_resetar]:
            botao.setStyleSheet("""
                QPushButton {
                    background-color: #333;
                    padding: 12px;
                    border-radius: 10px;
                    font-size: 16px;
                    color: #ffffff;
                }
                QPushButton:hover { background-color: #444; }
            """)
            botao.setCursor(Qt.PointingHandCursor)
        self.botao_iniciar.clicked.connect(self.iniciar_timer)
        self.botao_pausar.clicked.connect(self.pausar_timer)
        self.botao_resetar.clicked.connect(self.resetar_timer)
        layout_botoes = QHBoxLayout()
        layout_botoes.addWidget(self.botao_iniciar)
        layout_botoes.addWidget(self.botao_pausar)
        layout_botoes.addWidget(self.botao_resetar)
        linha = QFrame()
        linha.setFrameShape(QFrame.HLine)
        linha.setFrameShadow(QFrame.Sunken)
        linha.setFixedHeight(2)
        linha.setStyleSheet("background-color: #666; border: none;")
        layout_principal.addWidget(self.combo)
        layout_principal.addWidget(self.barra, alignment=Qt.AlignCenter)
        layout_principal.addWidget(self.label_tempo)
        layout_principal.addWidget(linha)
        layout_principal.addLayout(layout_botoes)
        self.setLayout(layout_principal)

    def definir_tempo(self, texto):
        self.minutos, self.pausa = TEMPOS_POMODORO[texto]
        self.segundos_restantes = self.minutos * 60
        self.em_pausa = False
        self.atualizar_label()

    def iniciar_timer(self):
        if self.segundos_restantes <= 0:
            self.segundos_restantes = self.minutos * 60
        self.timer.start(1000)
        self.botao_iniciar.setEnabled(False)

    def pausar_timer(self):
        self.timer.stop()
        self.botao_iniciar.setEnabled(True)

    def resetar_timer(self):
        self.timer.stop()
        self.em_pausa = False
        self.segundos_restantes = self.minutos * 60
        self.botao_iniciar.setEnabled(True)
        self.atualizar_label()

    def tocar_alarme(self, repeticoes=10, intervalo=1050):
        if self.alarme.source().isValid():
            for i in range(repeticoes):
                QTimer.singleShot(i * intervalo, lambda: self.alarme.play())

    def atualizar_tempo(self):
        if self.segundos_restantes > 0:
            self.segundos_restantes -= 1
        else:
            self.timer.stop()
            self.tocar_alarme()
            if self.em_pausa:
                self.segundos_restantes = self.minutos * 60
                self.em_pausa = False
                self.label_tempo.setText("Pronto para começar!")
                self.botao_iniciar.setEnabled(True)
            else:
                self.iniciar_pausa()
        self.atualizar_label()

    def iniciar_pausa(self):
        self.label_tempo.setText("Pausa...")
        self.segundos_restantes = self.pausa * 60
        self.em_pausa = True
        self.timer.start(1000)

    def atualizar_label(self):
        minutos = self.segundos_restantes // 60
        segundos = self.segundos_restantes % 60
        self.label_tempo.setText(f"{minutos:02d}:{segundos:02d}")
        cor = "#00bfff" if self.em_pausa else "#00ff00"
        total = self.pausa * 60 if self.em_pausa else self.minutos * 60
        percentual = self.segundos_restantes / total if total else 0
        self.barra.atualizar(percentual, cor)

if __name__ == "__main__":
    app = QApplication(sys.argv)
    janela = PomodoroAPP()
    janela.show()
    sys.exit(app.exec_())