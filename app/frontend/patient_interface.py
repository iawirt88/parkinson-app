from qasync import asyncSlot
from PyQt6.QtWidgets import (
    QMainWindow,
    QWidget,
    QLabel,
    QPushButton,
    QVBoxLayout,
    QHBoxLayout,
    QScrollArea,
    QLineEdit,
    QComboBox,
)
from main import Main
from validation import FEATURES, INTEGER_LIMITS, FLOAT_LIMITS, CATEGORIES, parse_patient


NAMES = {"Age": "Возраст пациента в полных годах",
    "Gender": "Пол пациента",
    "Ethnicity": "Этническая группа пациента",
    "EducationLevel": "Наивысший полученный уровень образования",
    "BMI": "Индекс массы тела. Рассчитывается как вес в килограммах, делённый на квадрат роста в метрах (кг/м²)",
    "Smoking": "Курение. 0 — не курит, 1 — курит",
    "AlcoholConsumption": "Употребление алкоголя: условные единицы за неделю (от 0 до 20). 0 — не употребляет.",
    "PhysicalActivity": "Физическая активность: часов в неделю (от 0 до 10). Например, 3.5 — это 3,5 часа.",
    "DietQuality": "Оценка качества питания в баллах. Чем выше значение, тем лучше питание.",
    "SleepQuality": "Оценка качества сна в баллах. Чем выше значение, тем лучше сон.",
    "FamilyHistoryParkinsons": "Наличие болезни Паркинсона у родственников. 0 — нет, 1 — да",
    "TraumaticBrainInjury": "Наличие черепно-мозговой травмы в анамнезе. 0 — нет, 1 — да",
    "Hypertension": "Наличие артериальной гипертензии (повышенного давления). 0 — нет, 1 — да",
    "Diabetes": "Наличие сахарного диабета. 0 — нет, 1 — да",
    "Depression": "Наличие депрессии. 0 — нет, 1 — да",
    "Stroke": "Перенесённый инсульт. 0 — нет, 1 — да",
    "SystolicBP": "Систолическое (верхнее) артериальное давление в мм рт. ст.",
    "DiastolicBP": "Диастолическое (нижнее) артериальное давление в мм рт. ст.",
    "CholesterolTotal": "Общий холестерин в крови, мг/дл",
    "CholesterolLDL": "Холестерин липопротеинов низкой плотности (ЛПНП, «плохой» холестерин), мг/дл",
    "CholesterolHDL": "Холестерин липопротеинов высокой плотности (ЛПВП, «хороший» холестерин), мг/дл",
    "CholesterolTriglycerides": "Уровень триглицеридов в крови, мг/дл",
    "UPDRS": "Оценка выраженности симптомов болезни Паркинсона по специальной клинической шкале. Чем выше балл, тем тяжелее проявления заболевания",
    "MoCA": "Результат Монреальской шкалы оценки когнитивных функций. Проверяет память, внимание, мышление и другие функции. Чем выше балл, тем лучше результат",
    "FunctionalAssessment": "Балльная оценка способности пациента выполнять повседневные действия. Чем выше значение, тем лучше функциональное состояние",
    "Tremor": "Наличие тремора (непроизвольного дрожания). 0 — нет, 1 — да",
    "Rigidity": "Наличие мышечной ригидности (повышенной жёсткости мышц). 0 — нет, 1 — да",
    "Bradykinesia": "Наличие брадикинезии (замедленности движений). 0 — нет, 1 — да",
    "PosturalInstability": "Наличие постуральной неустойчивости (нарушения равновесия и устойчивости тела). 0 — нет, 1 — да",
    "SpeechProblems": "Наличие нарушений речи. 0 — нет, 1 — да",
    "SleepDisorders": "Наличие расстройств сна. 0 — нет, 1 — да",
    "Constipation": "Наличие запоров. 0 — нет, 1 — да"
}

CHOICES = {
    "Gender": [(0, "Мужской"), (1, "Женский")],
    "Ethnicity": [(0, "Европеоидная"), (1, "Афроамериканская"), (2, "Азиатская"), (3, "Другая")],
    "EducationLevel": [(0, "Нет образования"), (1, "Средняя школа"), (2, "Бакалавриат"), (3, "Более высокий уровень")]
}


class PatientWindow(QMainWindow):
    def __init__(self):
        super().__init__()
        self.setWindowTitle("Parkinson App")
        self.resize(1000, 650)
        self.fields = {}

        central = QWidget()
        self.setCentralWidget(central)
        layout = QVBoxLayout(central)
        layout.setContentsMargins(25, 25, 25, 25)
        layout.setSpacing(20)

        title = QLabel("Анализ данных пациента")
        title.setObjectName("title")
        layout.addWidget(title)

        buttons = QHBoxLayout()
        self.process_button = QPushButton("Получить результат")
        buttons.addWidget(self.process_button)
        buttons.addStretch()
        layout.addLayout(buttons)

        scroll = QScrollArea()
        scroll.setWidgetResizable(True)
        layout.addWidget(scroll)

        content = QWidget()
        form = QVBoxLayout(content)
        form.setContentsMargins(10, 10, 10, 10)
        form.setSpacing(12)
        scroll.setWidget(content)

        for name in FEATURES:
            if name in CATEGORIES:
                field = QComboBox()
                field.addItem("Выберите значение", None)
                for number, description in CHOICES.get(name, [(0, "Нет"), (1, "Да")]):
                    field.addItem(description, number)
            else:
                field = QLineEdit()
                low, high = INTEGER_LIMITS.get(name) or FLOAT_LIMITS[name]
                field.setPlaceholderText(f"От {low} до {high}")
            label = QLabel(NAMES[name])
            label.setWordWrap(True)
            form.addWidget(label)
            field.setMaximumWidth(360)
            form.addWidget(field)
            self.fields[name] = field
        self.result_label = QLabel("Результат ещё не рассчитан")
        self.result_label.setWordWrap(True)
        layout.addWidget(self.result_label)

        self.process_button.clicked.connect(self.get_result)

        self.setStyleSheet("""
            QMainWindow, QWidget {
                background-color: white;
                color: black;
                font-size: 14px;
            }
            QLabel#title {
                font-size: 22px;
                font-weight: bold;
            }
            QPushButton {
                background-color: lightblue;
                border: 1px solid gray;
                border-radius: 5px;
                padding: 10px;
            }
            QPushButton:hover {
                background-color: lightgray;
            }
            QLineEdit, QComboBox {
                background-color: white;
                color: black;
                border: 1px solid gray;
                padding: 6px;
            }
        """)

    @asyncSlot()
    async def get_result(self):
        values = []
        for name in FEATURES:
            field = self.fields[name]
            if isinstance(field, QComboBox):
                value = field.currentData()
            else:
                value = field.text().strip()
            if value is None or value == "":
                self.result_label.setText(f"Ошибка: заполните поле — {NAMES[name]}")
                field.setFocus()
                return
            values.append(value)
        try:
            parse_patient(values)
        except ValueError as error:
            message = str(error)
            for name in FEATURES:
                if message.startswith(name + ":"):
                    message = message.replace(name + ":", NAMES[name] + ":", 1)
                    break
            self.result_label.setText(f"Ошибка: {message}")
            return
        self.process_button.setEnabled(False)
        self.result_label.setText("Обработка данных...")
        try:
            result = await Main.predict_single_patient(values)
            self.result_label.setText(f"Результат модели: {result}")
        except Exception as error:
            self.result_label.setText(f"Ошибка обработки: {error}")
        finally:
            self.process_button.setEnabled(True)
