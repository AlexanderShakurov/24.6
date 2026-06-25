from newsportal.models import TestScript


def run():
    print(f"Загружаем тестовые данные")
    a = TestScript()
    try:
        a.start_test()
        print(f"Тестовые данные загружены")
    except Exception as e:
        print(f"Ошибка загрузки тестовых данных, {e}")