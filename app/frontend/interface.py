import asyncio
import csv
from qasync import asyncSlot
from PyQt6.QtWidgets import (
    QMainWindow,
    QWidget,
    QLabel,
    QPushButton,
    QTableWidget,
    QVBoxLayout,
    QHBoxLayout,
    QHeaderView,
    QFileDialog,
    QTableWidgetItem,
    QLineEdit,
    QDialog,
    QTextEdit,
    QMessageBox,

)
from PyQt6.QtCore import Qt
from app.backend.validation import (
    parse_patient, FEATURES, check_value,
    INTEGER_LIMITS, FLOAT_LIMITS, CATEGORIES
)


class MainWindow(QMainWindow):
    def __init__(self):
        super().__init__()

        self.backend = None
        self.setWindowTitle("Parkinson App")
        self.resize(1000, 600)

        central_widget = QWidget()
        self.setCentralWidget(central_widget)

        main_layout = QVBoxLayout(central_widget)
        main_layout.setContentsMargins(25, 25, 25, 25)
        main_layout.setSpacing(20)

        # Заголовок
        title = QLabel("Анализ данных пациентов")
        title.setObjectName("title")
        main_layout.addWidget(title)

        # Кнопки
        button_layout = QHBoxLayout()
        button_layout.setSpacing(10)

        self.open_button = QPushButton("Выбрать файл")
        self.process_button = QPushButton("Обработать данные")
        self.export_button = QPushButton("Экспортировать")
        self.add_button = QPushButton("Добавить пациента")
        self.delete_button = QPushButton("Удалить пациента")
        self.info_button = QPushButton("Допустимые значения")
        self.save_button = QPushButton("Сохранить")
        self.load_button = QPushButton("Загрузить из базы")

        button_layout.addWidget(self.open_button)
        button_layout.addWidget(self.process_button)
        button_layout.addWidget(self.export_button)
        button_layout.addWidget(self.add_button)
        button_layout.addWidget(self.delete_button)
        button_layout.addWidget(self.info_button)
        button_layout.addWidget(self.save_button)
        button_layout.addWidget(self.load_button)
        self.export_button.clicked.connect(self.export_file)
        button_layout.addStretch()

        main_layout.addLayout(button_layout)

        self.loading = False  
        self.busy = False 
        self.open_button.clicked.connect(self.open_file)
        self.add_button.clicked.connect(self.add_patient)
        self.delete_button.clicked.connect(self.delete_patient)
        self.info_button.clicked.connect(self.show_info)

        # Информация о файле
        self.file_label = QLabel("Файл не выбран")
        main_layout.addWidget(self.file_label)

        # Поиска пациента по ID
        search_layout = QHBoxLayout()

        self.search_input = QLineEdit()
        self.search_input.setPlaceholderText("Введите ID пациента")
        self.search_input.setFixedWidth(250)

        self.search_button = QPushButton("Найти")

        search_layout.addWidget(self.search_input)
        search_layout.addWidget(self.search_button)
        search_layout.addStretch()

        main_layout.addLayout(search_layout)

        self.search_button.clicked.connect(self.search_patient)

        # Таблица пациентов
        self.table = QTableWidget()
        self.table.setColumnCount(34)
        self.table.verticalHeader().setVisible(False)

        self.table.setSortingEnabled(False)
        self.sort_column = -1
        self.sort_ascending = True
        self.table.horizontalHeader().sectionClicked.connect(self.sort_table)

        self.table.setHorizontalHeaderLabels(["PatientID"] + FEATURES + ["Diagnosis"])

        self.table.horizontalHeader().setSectionResizeMode(QHeaderView.ResizeMode.Interactive) 
        self.table.horizontalHeader().setDefaultSectionSize(175)
        self.table.setAlternatingRowColors(True)
        self.table.setSelectionBehavior(QTableWidget.SelectionBehavior.SelectRows)
        self.table.setSelectionMode(QTableWidget.SelectionMode.SingleSelection)
        main_layout.addWidget(self.table)

        # Строка состояния
        self.status_label = QLabel("Готово к загрузке данных")
        main_layout.addWidget(self.status_label)

        # Оформление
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

            QTableWidget {
                background-color: white;
                alternate-background-color: #F0F0F0;
                border: 1px solid gray;
                gridline-color: lightgray;
            }

            QHeaderView::section {
                background-color: lightblue;
                padding: 8px;
                border: 1px solid gray;
            }
        """)

    @asyncSlot() 
    async def open_file(self):
        file_path, _ = QFileDialog.getOpenFileName(
            self, "Выбрать файл", "", "CSV файлы (*.csv)"
        )
        if not file_path:
            return

        self.loading = True 
        self.centralWidget().setEnabled(False) 
        self.status_label.setText("Загрузка данных...")

        try:
            # Читаем и проверяем файл не в потоке интерфейса.
            patients = await asyncio.to_thread(self.backend.read_csv, file_path)
            # Таблицу PyQt6 изменяем только в основном потоке.
            await self.backend.import_patients(patients)
            self.file_label.setText(file_path)
            self.status_label.setText(f"Загружено пациентов: {len(patients)}")
        except (OSError, UnicodeError, csv.Error, ValueError) as error:
            self.status_label.setText(f"Ошибка загрузки: {error}")
        except Exception as error:
            self.status_label.setText(f"Ошибка загрузки: {error}")
        finally:
            self.loading = False
            self.centralWidget().setEnabled(True)

    def sort_table(self, column):
        # Сортируем только по нажатию на заголовок, а не при каждой правке.
        if self.sort_column == column:
            self.sort_ascending = not self.sort_ascending
        else:
            self.sort_column = column
            self.sort_ascending = True
        # Приводим введённые значения к числам перед сортировкой.
        self.table.blockSignals(True) 
        try:
            for row in range(self.table.rowCount()):
                item = self.table.item(row, column)
                if item is None or not item.text().strip():
                    continue
                try:
                    if column == 0 or column == 33:
                        value = int(item.text())
                    elif 1 <= column <= 32:
                        value = check_value(FEATURES[column - 1], item.text())
                    else:
                        continue
                    item.setData(Qt.ItemDataRole.EditRole, value)
                except ValueError:
                    pass
        finally:
            self.table.blockSignals(False)
        if self.sort_ascending:
            order = Qt.SortOrder.AscendingOrder
        else:
            order = Qt.SortOrder.DescendingOrder
        self.table.sortItems(column, order)

    def add_patient(self):
        # Нового пациента всегда добавляем наверх.
        self.table.insertRow(0)
        for column in range(33):
            self.table.setItem(0, column, QTableWidgetItem(""))
        result = QTableWidgetItem("Не обработано")
        result.setFlags(result.flags() & ~Qt.ItemFlag.ItemIsEditable)
        self.table.setItem(0, 33, result)
        self.table.setCurrentCell(0, 0)
        self.status_label.setText("Добавлен новый пациент")

    def delete_patient(self):
        row = self.table.currentRow()
        if row == -1:
            self.status_label.setText("Сначала выберите пациента")
            return
        self.table.removeRow(row)
        self.status_label.setText("Пациент удалён")

    def export_file(self):  # Экспорт таблицы
        if self.table.rowCount() == 0:
            self.status_label.setText("Нет данных для экспорта")
            return
        file_path, _ = QFileDialog.getSaveFileName(
            self,
            "Сохранить файл",
            "patients.csv",
            "CSV файлы (*.csv)"
        )
        if not file_path:
            return
        with open(file_path, "w", encoding="utf-8-sig", newline="") as file:
            writer = csv.writer(file)
            headers = []
            for column in range(self.table.columnCount()):
                header = self.table.horizontalHeaderItem(column)
                headers.append(header.text())
            writer.writerow(headers)
            for row in range(self.table.rowCount()):
                values = []
                for column in range(self.table.columnCount()):
                    item = self.table.item(row, column)
                    if item is None:
                        values.append("")
                    else:
                        values.append(item.text())
                if values[33] == "Не обработано":
                    values[33] = ""
                writer.writerow(values)
        self.status_label.setText("Данные успешно сохранены")

    def check_data(self):
        if self.table.rowCount() == 0:
            self.status_label.setText("Таблица пустая")
            return False
        patient_ids = set()
        for row in range(self.table.rowCount()):
            # Проверяем ID пациента
            id_item = self.table.item(row, 0)
            if id_item is None or not id_item.text().strip():
                self.status_label.setText(f"Строка {row + 1}: не указан ID пациента")
                return False
            try:
                patient_id = int(id_item.text())
                if patient_id < 0:
                    raise ValueError()
            except ValueError:
                self.status_label.setText(f"Строка {row + 1}: ID должен быть неотрицательным целым числом")
                return False
            if patient_id in patient_ids:
                self.status_label.setText(f"Повторяется ID пациента: {patient_id}")
                return False
            patient_ids.add(patient_id)
            # Собираем 32 значения из таблицы
            values = []
            for column in range(1, 33):
                item = self.table.item(row, column)
                values.append(item.text() if item is not None else "")
            # Проверяем их одной функцией
            try:
                parse_patient(values)
            except ValueError as error:
                self.status_label.setText(f"Пациент с ID {patient_id}: {error}")
                return False
        self.status_label.setText("Данные проверены")
        return True

    def search_patient(self):
        patient_id = self.search_input.text().strip()
        if not patient_id:
            self.status_label.setText("Введите ID пациента")
            return
        try:
            patient_id = int(patient_id)
        except ValueError:
            self.status_label.setText("ID должен быть целым числом")
            return
        for row in range(self.table.rowCount()):
            item = self.table.item(row, 0)
            if item is not None and item.text().strip():
                if int(item.text()) == patient_id:
                    self.table.setCurrentCell(row, 0)
                    self.table.scrollToItem(item)
                    self.status_label.setText("Пациент найден")
                    return
        self.table.clearSelection() 
        self.status_label.setText("Пациент не найден")

    def show_info(self):
        dialog = QDialog(self)
        dialog.setWindowTitle("Допустимые значения признаков")
        dialog.resize(800, 550)
        layout = QVBoxLayout(dialog)
        text = QTextEdit()
        text.setReadOnly(True)
        # Русские названия признаков
        descriptions = {
            "Age": "Возраст пациента в полных годах",
            "Gender": "Пол пациента",
            "Ethnicity": "Этническая группа пациента",
            "EducationLevel": "Наивысший полученный уровень образования",
            "BMI": "Индекс массы тела. Рассчитывается как вес в килограммах, делённый на квадрат роста в метрах (кг/м²)",
            "Smoking": "Курение. 0 — не курит, 1 — курит",
            "AlcoholConsumption": "Среднее употребление алкоголя за неделю в условных единицах. 0 — не употребляет алкоголь.",
            "PhysicalActivity": "Количество часов физической активности за неделю. Например, 3.5 означает 3,5 часа",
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

        # Расшифровка категорий
        categories_info = {
            "Gender": "0 — мужской, 1 — женский",
            "Ethnicity": (
                "0 — европеоидная, 1 — афроамериканская, "
                "2 — азиатская, 3 — другая"
            ),
            "EducationLevel": (
                "0 — нет образования, 1 — средняя школа, "
                "2 — бакалавриат, 3 — более высокий уровень"
            )
        }

        lines = []
        for name in FEATURES:
            allowed = ""
            if name in INTEGER_LIMITS:
                low, high = INTEGER_LIMITS[name]
                allowed = f"Целое число от {low} до {high}"
            elif name in FLOAT_LIMITS:
                low, high = FLOAT_LIMITS[name]
                allowed = f"Число от {low} до {high}"
            elif name in CATEGORIES:
                allowed = categories_info.get(name, "0 — нет, 1 — да")
            lines.append(
                f"{descriptions[name]} ({name})\n"
                f"Допустимые значения: {allowed}"
            )
        text.setPlainText("\n\n".join(lines))
        layout.addWidget(text)
        dialog.exec()

    def closeEvent(self, event):
        if self.loading or self.busy:
            self.status_label.setText("Дождитесь завершения операции")
            event.ignore()
            return
        answer = QMessageBox.question(
            self,
            "Закрытие приложения",
            "Сохранить данные перед выходом?",
            QMessageBox.StandardButton.Yes |
            QMessageBox.StandardButton.No |
            QMessageBox.StandardButton.Cancel
        )
        if answer == QMessageBox.StandardButton.Yes:
            try:
                saved = self.backend.save_all_patients()
            except Exception as error:
                QMessageBox.warning(self, "Ошибка сохранения", str(error))
                event.ignore()
                return
            if saved:
                event.accept()
            else:
                event.ignore()
        elif answer == QMessageBox.StandardButton.No:
            event.accept()
        else:
            event.ignore()
