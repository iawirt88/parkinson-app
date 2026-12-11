# Целочисленные признаки с диапазоном
INTEGER_LIMITS = {
    "Age": (50, 90),
    "SystolicBP": (90, 180),
    "DiastolicBP": (60, 120),
}

# Числовые признаки, включая дробные
FLOAT_LIMITS = {
    "BMI": (15, 40),
    "AlcoholConsumption": (0, 20),
    "PhysicalActivity": (0, 10),
    "DietQuality": (0, 10),
    "SleepQuality": (4, 10),
    "CholesterolTotal": (150, 300),
    "CholesterolLDL": (50, 200),
    "CholesterolHDL": (20, 100),
    "CholesterolTriglycerides": (50, 400),
    "UPDRS": (0, 199),
    "MoCA": (0, 30),
    "FunctionalAssessment": (0, 10),
}

# Категориальные признаки
CATEGORIES = {
    "Gender": {0, 1},
    "Ethnicity": {0, 1, 2, 3},
    "EducationLevel": {0, 1, 2, 3},
    "Smoking": {0, 1},
    "FamilyHistoryParkinsons": {0, 1},
    "TraumaticBrainInjury": {0, 1},
    "Hypertension": {0, 1},
    "Diabetes": {0, 1},
    "Depression": {0, 1},
    "Stroke": {0, 1},
    "Tremor": {0, 1},
    "Rigidity": {0, 1},
    "Bradykinesia": {0, 1},
    "PosturalInstability": {0, 1},
    "SpeechProblems": {0, 1},
    "SleepDisorders": {0, 1},
    "Constipation": {0, 1},
}

# Признаки по порядку
FEATURES = [
    "Age", "Gender", "Ethnicity", "EducationLevel",
    "BMI", "Smoking", "AlcoholConsumption",
    "PhysicalActivity", "DietQuality", "SleepQuality",
    "FamilyHistoryParkinsons", "TraumaticBrainInjury",
    "Hypertension", "Diabetes", "Depression", "Stroke",
    "SystolicBP", "DiastolicBP",
    "CholesterolTotal", "CholesterolLDL",
    "CholesterolHDL", "CholesterolTriglycerides",
    "UPDRS", "MoCA", "FunctionalAssessment",
    "Tremor", "Rigidity", "Bradykinesia",
    "PosturalInstability", "SpeechProblems",
    "SleepDisorders", "Constipation",
]


def check_value(name, value):
    """Преобразует и проверяет один признак."""
    text = str(value).strip()
    if not text:
        raise ValueError(f"{name}: поле не заполнено")
    try:
        if name in INTEGER_LIMITS or name in CATEGORIES:
            number = int(float(text))
        else:
            number = float(text.replace(",", "."))
    except ValueError:
        raise ValueError(f"{name}: неверное число")

    if name in INTEGER_LIMITS or name in FLOAT_LIMITS:
        if name in INTEGER_LIMITS:
            low, high = INTEGER_LIMITS[name]
        else:
            low, high = FLOAT_LIMITS[name]

        if not low <= number <= high:
            raise ValueError(f"{name}: допустимо от {low} до {high}")

    elif name in CATEGORIES:
        if number not in CATEGORIES[name]:
            raise ValueError(f"{name}: недопустимое значение {number}")
    else:
        raise ValueError(f"Неизвестный признак: {name}")

    return number


def parse_patient(values):
    if len(values) != len(FEATURES):
        raise ValueError("Нужно ровно 32 признака")
    patient = {}
    for name, value in zip(FEATURES, values):
        patient[name] = check_value(name, value)
    return patient


def validate_diagnosis(value):
    number = float(value)

    if number != 0 and number != 1:
        raise ValueError("Diagnosis должен быть 0 или 1")

    return int(number)

