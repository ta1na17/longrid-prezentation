import os
import time
from selenium import webdriver
from selenium.webdriver.common.by import By
from selenium.webdriver.common.keys import Keys
from selenium.webdriver.chrome.service import Service
from selenium.webdriver.chrome.options import Options
from selenium.webdriver.support.ui import WebDriverWait
from selenium.webdriver.support import expected_conditions as EC
from webdriver_manager.chrome import ChromeDriverManager
from PIL import Image
from reportlab.lib.pagesizes import letter
from reportlab.pdfgen import canvas


start_time = time.time()

chrome_options = Options()
#chrome_options.add_argument("--headless")
chrome_options.add_argument("--disable-gpu")
chrome_options.add_argument("--start-maximized")

service = Service(ChromeDriverManager().install())
driver = webdriver.Chrome(service=service, options=chrome_options)

username = ""
password = ""

url = "https://ot.imes.su/login/index.php"
print("Открываем страницу авторизации...")
driver.get(url)
time.sleep(3)

try:
    username_input = driver.find_element(By.ID, "username")
    password_input = driver.find_element(By.ID, "password")

    username_input.send_keys(username)
    password_input.send_keys(password)
    password_input.send_keys(Keys.RETURN)
    print("Ввели логин и пароль, авторизуемся")
    time.sleep(5)
except Exception as e:
    print(f"Ошибка при вводе логина/пароля: {e}")
    driver.quit()
    exit()

if "login" in driver.current_url:
    print("Неверный логин или пароль.")
    driver.quit()
    exit()
else:
    print("Успешный вход в систему!")

id = 0
longread_url = f"https://ot.imes.su/mod/scorm/view.php?id={id}"
print("Переход на страницу лонгрида")
driver.get(longread_url)
time.sleep(5)

try:
    enter_button = driver.find_element(By.ID, "n")
    enter_button.click()
    print("Нажали 'Войти' в лонгриде.")
    time.sleep(3)
except Exception as e:
    print(f"Ошибка при нажатии на 'Войти': {e}")
    driver.quit()
    exit()


def close_popup():
    try:
        print("Проверяем всплывающее окно")
        wait = WebDriverWait(driver, 5)

        iframes = driver.find_elements(By.TAG_NAME, "iframe")
        if iframes:
            driver.switch_to.frame(iframes[0])
            print("Переключились в iframe.")

        popup = wait.until(EC.presence_of_element_located((By.CLASS_NAME, "message-box")))
        print("Всплывающее окно найдено!")

        no_button = wait.until(EC.element_to_be_clickable((By.XPATH, "//button[contains(text(), 'НЕТ')]")))
        if no_button.is_displayed():
            no_button.click()
            print("Успешно нажали 'НЕТ' в всплывающем окне.")
            time.sleep(2)
        else:
            print("Кнопка 'НЕТ' найдена, но не видна. Пробуем через JavaScript...")
            driver.execute_script("arguments[0].click();", no_button)
            time.sleep(2)

        driver.switch_to.default_content()
    except Exception:
        print("Всплывающее окно не появилось.")


def save_screenshot_fixed(slide_index):
    screenshot_path = os.path.join(screenshot_folder, f"slide_{slide_index}.png")
    full_screenshot_path = os.path.join(screenshot_folder, f"full_slide_{slide_index}.png")

    try:
        driver.maximize_window()
        time.sleep(1)

        driver.save_screenshot(full_screenshot_path)

        image = Image.open(full_screenshot_path)
        left = 575
        top = 463
        right = left + 960
        bottom = top + 540

        cropped_image = image.crop((left, top, right, bottom))
        cropped_image.save(screenshot_path)
        print(f"Сохранён точный скриншот {screenshot_path}")

    except Exception as e:
        print(f"Ошибка при создании скриншота. Ошибка: {e}")
        driver.save_screenshot(screenshot_path)

    return screenshot_path

close_popup()

screenshot_folder = "screenshots"
os.makedirs(screenshot_folder, exist_ok=True)

slide_index = 1
while True:
    screenshot_path = save_screenshot_fixed(slide_index)

    close_popup()

    try:
        next_button = WebDriverWait(driver, 5).until(
            EC.element_to_be_clickable((By.CLASS_NAME, "universal-control-panel__button_next"))
        )
        next_button.click()
        print(f"Перешли на слайд {slide_index + 1}")
        time.sleep(3)
        slide_index += 1
    except Exception:
        print("Кнопка 'ДАЛЕЕ' не найдена. Достигнут конец лонгрида.")
        break

driver.quit()

pdf_path = "longread_ritorika_i_kyltyra_rechi.pdf"
c = canvas.Canvas(pdf_path, pagesize=letter)

for i in range(1, slide_index + 1):
    img_path = os.path.join(screenshot_folder, f"slide_{i}.png")
    if os.path.exists(img_path):
        c.drawImage(img_path, 50, 500, width=500, height=300)
        c.showPage()

c.save()
end_time = time.time()
all_time = end_time - start_time

print(f"PDF сохранён {pdf_path}")
print(f"Время на выполнение скрипта: {all_time}")