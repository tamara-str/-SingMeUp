import csv
from pathlib import Path
from datetime import datetime, date, time, timedelta

# Отдельный файл со всеми бронированиями.
# Файл будет создан автоматически в папке data при первой записи.
DATA_DIR = Path(__file__).parent / "data"
DATA_DIR.mkdir(parents=True, exist_ok=True)
BOOKINGS_FILE = DATA_DIR / "bookings.csv"

TEACHER = "Баттулги Энхжаргал"

# Демонстрационное расписание: 0 — понедельник, 2 — среда, 4 — пятница.
SCHEDULE = {
    0: (10, 12),
    2: (14, 16),
    4: (10, 12),
}

DURATION_MINUTES = 30
MAX_BOOKINGS_PER_SLOT = 10  # Максимум студентов на один слот
CSV_FIELDS = ["student_name", "teacher", "slot", "created_at"]


def _read_bookings():
    """Читает все бронирования из отдельного CSV-файла."""
    if not BOOKINGS_FILE.exists():
        return []

    with BOOKINGS_FILE.open("r", newline="", encoding="utf-8-sig") as file:
        return list(csv.DictReader(file))


def _ensure_bookings_file():
    """Создаёт CSV с заголовками, если файла ещё нет."""
    if not BOOKINGS_FILE.exists():
        with BOOKINGS_FILE.open("w", newline="", encoding="utf-8-sig") as file:
            writer = csv.DictWriter(file, fieldnames=CSV_FIELDS)
            writer.writeheader()


def get_available_slots(days=30):
    """Возвращает свободные слоты на ближайшие дни."""
    now = datetime.now()
    bookings = _read_bookings()
    # Считаем количество записей на каждый слот этого преподавателя.
    bookings_count = {}
    for row in bookings:
        if row.get("teacher") == TEACHER:
            slot_text = row.get("slot", "")
            bookings_count[slot_text] = bookings_count.get(slot_text, 0) + 1

    slots = []

    for offset in range(days + 1):
        current_date = date.today() + timedelta(days=offset)
        if current_date.weekday() not in SCHEDULE:
            continue

        start_hour, end_hour = SCHEDULE[current_date.weekday()]
        current = datetime.combine(current_date, time(start_hour))
        end = datetime.combine(current_date, time(end_hour))

        while current < end:
            slot_text = current.strftime("%Y-%m-%d %H:%M")
            if current > now and bookings_count.get(slot_text, 0) < MAX_BOOKINGS_PER_SLOT:
                slots.append(current)
            current += timedelta(minutes=DURATION_MINUTES)

    return sorted(slots)


def get_end_time(slot):
    """Возвращает время окончания консультации с учётом её длительности."""
    return slot + timedelta(minutes=DURATION_MINUTES)


def find_nearest_slot(preferred):
    """Находит ближайший свободный слот не раньше желаемого времени."""
    for slot in get_available_slots():
        if slot >= preferred:
            return slot
    return None


def book_slot(student_name, slot):
    """Добавляет бронь в CSV, пока в слоте меньше 10 записей."""
    _ensure_bookings_file()

    slot_text = slot.strftime("%Y-%m-%d %H:%M")
    existing = _read_bookings()

    # Один слот может вместить до 10 студентов.
    slot_bookings = sum(
        1
        for row in existing
        if row.get("teacher") == TEACHER and row.get("slot") == slot_text
    )
    if slot_bookings >= MAX_BOOKINGS_PER_SLOT:
        return False

    with BOOKINGS_FILE.open("a", newline="", encoding="utf-8-sig") as file:
        writer = csv.DictWriter(file, fieldnames=CSV_FIELDS)
        writer.writerow({
            "student_name": student_name,
            "teacher": TEACHER,
            "slot": slot_text,
            "created_at": datetime.now().isoformat(timespec="seconds"),
        })

    return True


def is_available(slot):
    """Проверяет, свободен ли конкретный слот."""
    return slot in get_available_slots()


def booking_dialog():
    """Отдельный тестовый диалог записи в терминале."""
    print("\n=== Запись на консультацию SingMeUp ===")
    print("Преподаватель:", TEACHER)

    student = input("Как вас зовут? ").strip()
    if not student:
        print("Имя не может быть пустым.")
        return

    raw_time = input(
        "Желаемая дата и время (ГГГГ-ММ-ДД ЧЧ:ММ): "
    ).strip()

    try:
        preferred = datetime.strptime(raw_time, "%Y-%m-%d %H:%M")
    except ValueError:
        print("Неверный формат. Пример: 2026-12-11 10:00")
        return

    if preferred <= datetime.now():
        print("Нужно выбрать время в будущем.")
        return

    if preferred in get_available_slots():
        chosen = preferred
    else:
        chosen = find_nearest_slot(preferred)
        if chosen is None:
            print("На ближайшие 30 дней свободных мест нет.")
            return

        print(
            "Выбранное время недоступно. Ближайшее свободное время:",
            chosen.strftime("%d.%m.%Y в %H:%M")
        )
        answer = input("Записать вас на это время? (да/нет): ").strip().lower()
        if answer not in ("да", "д", "yes", "y"):
            print("Запись не создана.")
            return

    if book_slot(student, chosen):
        print("\nВы успешно записаны!")
        print("Студент:", student)
        print("Преподаватель:", TEACHER)
        print("Дата:", chosen.strftime("%d.%m.%Y"))
        print("Начало консультации:", chosen.strftime("%H:%M"))
        print("Окончание консультации:", get_end_time(chosen).strftime("%H:%M"))
        print("Запись сохранена в:", BOOKINGS_FILE)
    else:
        print("Это время только что заняли. Попробуйте выбрать другое.")


if __name__ == "__main__":
    booking_dialog()
