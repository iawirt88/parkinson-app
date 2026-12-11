import sys
import asyncio
import csv
from qasync import QEventLoop, asyncSlot
import pandas as pd
from PyQt6.QtWidgets import QApplication, QTableWidgetItem, QTableWidget
from PyQt6.QtCore import Qt, QObject
from app.backend.database import Database
from app.model.pred_model import Prediction
from app.backend.validation import (
    FEATURES,
    INTEGER_LIMITS,
    CATEGORIES,
    parse_patient,
    validate_diagnosis,
    check_value
)


class Main(QObject):
    def __init__(self, main_window):
        super().__init__()
        self.db = Database()
        self.main_window = main_window
        self.main_window.backend = self
        self.main_window.table.itemChanged.connect(self.check_patient)
        self.main_window.process_button.clicked.connect(self.run_prediction)
        self.main_window.save_button.clicked.connect(self.save_all_patients)
        self.main_window.load_button.clicked.connect(self.load_patients)

    def load_patients(self):
        table = self.main_window.table
        old_data = self.db.load_patients()
        existing_ids = set()
        for row in range(table.rowCount()):
            item = table.item(row, 0)
            if item is not None and item.text().strip():
                existing_ids.add(int(item.text()))
        table.setSortingEnabled(False)
        table.blockSignals(True)
        table.setUpdatesEnabled(False)
        for values in reversed(old_data):
            patient_id = int(values[0])
            if patient_id in existing_ids:
                continue
            table.insertRow(0)
            for column, value in enumerate(values):
                item = QTableWidgetItem()
                if column == 33 and value is None:
                    item.setText("Не обработано")
                elif column == 0 or column == 33:
                    item.setData(Qt.ItemDataRole.EditRole, int(value))
                elif FEATURES[column - 1] in INTEGER_LIMITS or FEATURES[column - 1] in CATEGORIES:
                    item.setData(Qt.ItemDataRole.EditRole, int(value))
                else:
                    item.setData(Qt.ItemDataRole.EditRole, float(value))
                if column == 0 or column == 33:
                    item.setFlags(item.flags() & ~Qt.ItemFlag.ItemIsEditable)
                table.setItem(0, column, item)
            existing_ids.add(patient_id)
        table.setUpdatesEnabled(True)
        table.blockSignals(False)
        self.main_window.status_label.setText("Пациенты из базы добавлены в таблицу")

    @staticmethod
    def read_csv(file_path):
        with open(file_path, "r", encoding="utf-8-sig", newline="") as file:
            data = list(csv.reader(file))
        if not data or not any(data):
            raise ValueError("Файл пустой")
        if data[0] and data[0][0].strip() == "PatientID":
            data = data[1:]
        checked_rows = []
        patient_ids = set()
        for values in data:
            if not any(value.strip() for value in values):
                continue
            try:
                if len(values) != 33 and len(values) != 34:
                    raise ValueError("Неправильное количество столбцов")
                patient_id = int(float(values[0]))
                if patient_id < 0 or patient_id in patient_ids:
                    raise ValueError("Неверный или повторяющийся ID")
                patient_ids.add(patient_id)
                patient = parse_patient(values[1:33])
                if len(values) == 33 or not values[33].strip():
                    diagnosis = None
                else:
                    diagnosis = validate_diagnosis(values[33])
                checked_rows.append([patient_id] + [patient[name] for name in FEATURES] + [diagnosis])
            except ValueError as error:
                raise ValueError(f"Пациент с ID {values[0]}: {error}")
        if not checked_rows:
            raise ValueError("В файле нет пациентов")
        return checked_rows

    async def import_patients(self, checked_rows):
        table = self.main_window.table
        table.blockSignals(True)
        table.setUpdatesEnabled(False)
        table.setSortingEnabled(False)
        imported_ids = {patient[0] for patient in checked_rows}
        old_patients = []
        for row in range(table.rowCount()):
            values = []
            for column in range(34):
                item = table.item(row, column)
                if item:
                    values.append(item.data(Qt.ItemDataRole.EditRole))
                else:
                    values.append("")
            if not str(values[0]).strip() or int(values[0]) not in imported_ids:
                old_patients.append(values)
        patients = checked_rows + old_patients
        table.setRowCount(len(patients))
        for row, values in enumerate(patients):
            for column, value in enumerate(values):
                item = QTableWidgetItem()
                if column == 33 and (value is None or value == "Не обработано"):
                    item.setText("Не обработано")
                elif value is None:
                    item.setText("")
                else:
                    item.setData(Qt.ItemDataRole.EditRole, value)
                if (column == 0 or column == 33) and str(values[0]).strip():
                    item.setFlags(item.flags() & ~Qt.ItemFlag.ItemIsEditable)
                table.setItem(row, column, item)
            if row % 200 == 0:
                await asyncio.sleep(0)
        table.setUpdatesEnabled(True)
        table.blockSignals(False)
        table.setSortingEnabled(False)

    def check_patient(self, item):
        row = item.row()
        column = item.column()
        text = item.text().strip()
        if not text or column == 33:
            return
        try:
            if column == 0:
                value = int(text)
                if value < 0:
                    raise ValueError("ID должен быть неотрицательным числом")
            elif 1 <= column <= 32:
                check_value(FEATURES[column - 1], text)
            else:
                return
        except ValueError as error:
            self.main_window.table.blockSignals(True)
            item.setText("")
            self.main_window.table.blockSignals(False)
            patient_id = self.main_window.table.item(row, 0).text()
            self.main_window.status_label.setText(f"Пациент с ID {patient_id}: {error}")
            return
        if 1 <= column <= 32:
            table = self.main_window.table
            table.blockSignals(True)
            table.item(row, 33).setText("Не обработано")
            table.blockSignals(False)
        self.main_window.status_label.setText("Значение проверено")

    def save_all_patients(self):
        table = self.main_window.table
        if table.rowCount() > 0 and not self.main_window.check_data():
            return False
        patients = []
        try:
            for row in range(table.rowCount()):
                values = [table.item(row, col).text() for col in range(34)]
                patient = parse_patient(values[1:33])
                if values[33] == "Не обработано":
                    diagnosis = None
                else:
                    diagnosis = validate_diagnosis(values[33])
                patients.append([int(values[0])] + [patient[name] for name in FEATURES] + [diagnosis])
            self.db.save_patients(patients)
        except Exception as error:
            self.main_window.status_label.setText(f"Ошибка сохранения: {error}")
            return False
        self.main_window.status_label.setText("Данные сохранены")
        return True

    def prepare_data(self):
        table = self.main_window.table
        patients = []
        for row in range(table.rowCount()):
            values = []
            for column in range(1, 33):
                item = table.item(row, column)
                values.append(item.text())
            patient = parse_patient(values)
            patients.append(patient)
        return pd.DataFrame(patients, columns=FEATURES)

    async def predict_patients(self):
        data = self.prepare_data()
        prediction = Prediction(data)
        results = await asyncio.to_thread(prediction.model_pred)
        return results

    @asyncSlot()
    async def run_prediction(self):
        if not self.main_window.check_data():
            return
        table = self.main_window.table
        self.main_window.busy = True
        was_sorting = table.isSortingEnabled()
        table.setSortingEnabled(False)
        table.setEditTriggers(QTableWidget.EditTrigger.NoEditTriggers)
        self.main_window.open_button.setEnabled(False)
        self.main_window.add_button.setEnabled(False)
        self.main_window.delete_button.setEnabled(False)
        self.main_window.export_button.setEnabled(False)
        self.main_window.process_button.setEnabled(False)
        self.main_window.save_button.setEnabled(False)
        self.main_window.status_label.setText("Обработка данных...")
        try:
            # Получаем предсказания модели
            results = await self.predict_patients()
            table = self.main_window.table
            # Проверяем количество результатов
            if len(results) != table.rowCount():
                raise ValueError("Количество предсказаний не совпадает с количеством пациентов")
            # Записываем результаты в таблицу
            table.blockSignals(True)
            for row, result in enumerate(results):
                diagnosis = int(result)
                table.item(row, 33).setData(Qt.ItemDataRole.EditRole, diagnosis)
            table.blockSignals(False)
            self.main_window.status_label.setText(f"Обработано пациентов: {len(results)}")
        except Exception as error:
            self.main_window.status_label.setText(f"Ошибка обработки: {error}")
        finally:
            table.setEditTriggers(
                QTableWidget.EditTrigger.DoubleClicked |
                QTableWidget.EditTrigger.EditKeyPressed |
                QTableWidget.EditTrigger.AnyKeyPressed
            )
            self.main_window.open_button.setEnabled(True)
            self.main_window.add_button.setEnabled(True)
            self.main_window.delete_button.setEnabled(True)
            self.main_window.export_button.setEnabled(True)
            self.main_window.process_button.setEnabled(True)
            self.main_window.save_button.setEnabled(True)
            self.main_window.busy = False
            table.setSortingEnabled(was_sorting)

    @staticmethod
    def predict_single_patient(values):
        patient = parse_patient(values)
        data = pd.DataFrame([patient], columns=FEATURES)
        results = Prediction(data).model_pred()
        if int(results[0]):
            return 'Предположительно болен'
        return 'Предположительно не болен'


if __name__ == "__main__":
    from app.frontend.first_window import FirstWindow
    app = QApplication(sys.argv)
    loop = QEventLoop(app)
    asyncio.set_event_loop(loop)
    app.aboutToQuit.connect(loop.stop)
    window = FirstWindow()
    window.show()
    with loop:
        loop.run_forever()