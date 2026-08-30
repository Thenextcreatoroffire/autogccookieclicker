import time
import os
import threading

import cv2
import numpy as np
import pyautogui
from pynput import keyboard


# ============================================================
# НАСТРОЙКИ
# ============================================================

# ------------------------------------------------------------
# ГЛАВНАЯ ПЕЧЕНЬКА
# ------------------------------------------------------------
# ПОМЕНЯЙ ЭТИ КООРДИНАТЫ НА ЦЕНТР ТВОЕЙ ПЕЧЕНЬКИ

MAIN_COOKIE_X = 218
MAIN_COOKIE_Y = 444


# ------------------------------------------------------------
# GOLDEN COOKIE
# ------------------------------------------------------------

TEMPLATE_PATH = os.path.expanduser("~/golden_cookie.png")

MATCH_THRESHOLD = 0.78

SCAN_INTERVAL = 0.03


# ------------------------------------------------------------
# АВТОКЛИКЕР
# ------------------------------------------------------------

AUTOCLICKER_KEY = "q"


# ------------------------------------------------------------
# ЗАДЕРЖКИ
# ------------------------------------------------------------

# После нажатия Q ждём, пока autoclicker переключится
AUTOCLICKER_TOGGLE_DELAY = 0.15

# После клика Golden Cookie
GOLDEN_CLICK_DELAY = 0.15


# ============================================================
# СОСТОЯНИЕ
# ============================================================

running = False
exiting = False

# Блокировка, чтобы одновременно не выполнялось
# несколько операций с мышью
mouse_lock = threading.Lock()

pyautogui.PAUSE = 0


# ============================================================
# ЗАГРУЗКА GOLDEN COOKIE
# ============================================================

if not os.path.exists(TEMPLATE_PATH):

    print()
    print("ОШИБКА!")
    print()
    print("Не найден:")
    print(TEMPLATE_PATH)
    print()
    print("Создай golden_cookie.png")
    print("и положи его в домашнюю папку.")
    print()

    exit(1)


template = cv2.imread(TEMPLATE_PATH)

if template is None:

    print("Не удалось открыть golden_cookie.png")
    exit(1)


template_gray = cv2.cvtColor(
    template,
    cv2.COLOR_BGR2GRAY
)

template_h, template_w = template_gray.shape


print(
    f"Golden Cookie загружена "
    f"({template_w}x{template_h})"
)


# ============================================================
# ПОИСК GOLDEN COOKIE
# ============================================================

def find_golden_cookie():

    screenshot = pyautogui.screenshot()

    screen = np.array(screenshot)

    screen = cv2.cvtColor(
        screen,
        cv2.COLOR_RGB2BGR
    )

    screen_gray = cv2.cvtColor(
        screen,
        cv2.COLOR_BGR2GRAY
    )

    result = cv2.matchTemplate(
        screen_gray,
        template_gray,
        cv2.TM_CCOEFF_NORMED
    )

    _, max_val, _, max_loc = cv2.minMaxLoc(result)

    if max_val >= MATCH_THRESHOLD:

        x = max_loc[0]
        y = max_loc[1]

        center_x = x + template_w // 2
        center_y = y + template_h // 2

        return center_x, center_y, max_val

    return None


# ============================================================
# ПЕРЕКЛЮЧЕНИЕ АВТОКЛИКЕРА
# ============================================================

def toggle_autoclicker():

    print(
        f"[AUTOCLICKER] Нажимаю "
        f"{AUTOCLICKER_KEY.upper()}"
    )

    pyautogui.press(AUTOCLICKER_KEY)

    time.sleep(
        AUTOCLICKER_TOGGLE_DELAY
    )


# ============================================================
# ВОЗВРАТ К ГЛАВНОЙ ПЕЧЕНЬКЕ
# ============================================================

def return_to_main_cookie():

    print(
        f"[MOUSE] Возвращаюсь на "
        f"главную печеньку: "
        f"{MAIN_COOKIE_X}, "
        f"{MAIN_COOKIE_Y}"
    )

    pyautogui.moveTo(
        MAIN_COOKIE_X,
        MAIN_COOKIE_Y,
        duration=0.08
    )


# ============================================================
# ОБРАБОТКА GOLDEN COOKIE
# ============================================================

def handle_golden_cookie(
    golden_x,
    golden_y,
    confidence
):

    print()
    print("------------------------------------------")
    print(" GOLDEN COOKIE!")
    print("------------------------------------------")

    print(
        f"[GOLDEN] X={golden_x} "
        f"Y={golden_y}"
    )

    print(
        f"[GOLDEN] confidence="
        f"{confidence:.3f}"
    )


    # --------------------------------------------------------
    # 1. ОСТАНОВИТЬ АВТОКЛИКЕР
    # --------------------------------------------------------

    print(
        "[1/5] Останавливаю autoclicker"
    )

    toggle_autoclicker()


    # --------------------------------------------------------
    # 2. НАВЕСТИСЬ НА GOLDEN COOKIE
    # --------------------------------------------------------

    print(
        "[2/5] Навожусь на Golden Cookie"
    )

    pyautogui.moveTo(
        golden_x,
        golden_y,
        duration=0.08
    )


    # --------------------------------------------------------
    # 3. КЛИКНУТЬ GOLDEN COOKIE
    # --------------------------------------------------------

    print(
        "[3/5] Кликаю Golden Cookie"
    )

    pyautogui.click()

    time.sleep(
        GOLDEN_CLICK_DELAY
    )


    # --------------------------------------------------------
    # 4. ВЕРНУТЬСЯ НА ГЛАВНУЮ ПЕЧЕНЬКУ
    # --------------------------------------------------------

    print(
        "[4/5] Возвращаю курсор "
        "на главную печеньку"
    )

    return_to_main_cookie()


    # --------------------------------------------------------
    # 5. ЗАПУСТИТЬ АВТОКЛИКЕР
    # --------------------------------------------------------

    print(
        "[5/5] Запускаю autoclicker"
    )

    toggle_autoclicker()

    print("------------------------------------------")
    print()


# ============================================================
# ОСНОВНОЙ ЦИКЛ
# ============================================================

def bot_loop():

    global running

    last_golden_time = 0

    while not exiting:

        if not running:

            time.sleep(0.1)

            continue


        # ----------------------------------------------------
        # Ищем Golden Cookie
        # ----------------------------------------------------

        result = find_golden_cookie()


        if result is not None:

            golden_x, golden_y, confidence = result

            current_time = time.time()


            # ------------------------------------------------
            # Защита от повторного клика
            # ------------------------------------------------

            if current_time - last_golden_time > 0.05:

                last_golden_time = current_time


                # Блокируем операции с мышью
                with mouse_lock:

                    handle_golden_cookie(
                        golden_x,
                        golden_y,
                        confidence
                    )


                # После обработки сразу продолжаем поиск
                continue


        time.sleep(
            SCAN_INTERVAL
        )


# ============================================================
# КЛАВИАТУРА
# ============================================================

def on_press(key):

    global running
    global exiting


    try:

        # ====================================================
        # F6 — ЗАПУСК
        # ====================================================

        if key == keyboard.Key.f6:

            if not running:

                running = True

                print()
                print(
                    "=========================================="
                )
                print(
                    "[BOT] ЗАПУСК"
                )
                print(
                    "=========================================="
                )


                # ------------------------------------------------
                # СНАЧАЛА НА ГЛАВНУЮ ПЕЧЕНЬКУ
                # ------------------------------------------------

                print(
                    "[START] Навожусь "
                    "на главную печеньку"
                )

                pyautogui.moveTo(
                    MAIN_COOKIE_X,
                    MAIN_COOKIE_Y,
                    duration=0.15
                )


                # ------------------------------------------------
                # ЗАПУСКАЕМ АВТОКЛИКЕР
                # ------------------------------------------------

                print(
                    "[START] Запускаю autoclicker: Q"
                )

                pyautogui.press(
                    AUTOCLICKER_KEY
                )


                print()
                print(
                    "[BOT] РАБОТАЕТ"
                )
                print()


            else:

                running = False

                print()
                print(
                    "[BOT] ПАУЗА"
                )
                print()


        # ====================================================
        # F7 — ВЫХОД
        # ====================================================

        elif key == keyboard.Key.f7:

            print()
            print(
                "[BOT] ЗАВЕРШЕНИЕ..."
            )

            exiting = True
            running = False

            return False


    except Exception as e:

        print()
        print(
            f"[ERROR] {e}"
        )


# ============================================================
# ЗАПУСК
# ============================================================

print()
print("==========================================")
print("      COOKIE CLICKER GOLDEN BOT")
print("==========================================")
print()

print(
    f"Main Cookie: "
    f"{MAIN_COOKIE_X}, "
    f"{MAIN_COOKIE_Y}"
)

print(
    f"Golden Cookie: "
    f"{MATCH_THRESHOLD}"
)

print(
    f"Autoclicker key: "
    f"{AUTOCLICKER_KEY.upper()}"
)

print()
print(
    "F6 = START"
)
print(
    "F7 = EXIT"
)
print()

print(
    "Открой Cookie Clicker."
)

print(
    "Когда игра будет готова — нажми F6."
)

print()


# ============================================================
# ЗАПУСК ПОТОКА
# ============================================================

thread = threading.Thread(
    target=bot_loop,
    daemon=True
)

thread.start()


# ============================================================
# СЛУШАТЕЛЬ КЛАВИАТУРЫ
# ============================================================

with keyboard.Listener(
    on_press=on_press
) as listener:

    listener.join()


print()
print(
    "Программа завершена."
)