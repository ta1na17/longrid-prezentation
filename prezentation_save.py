import os
import time
import re
import requests
from selenium import webdriver
from selenium.webdriver.common.by import By
from selenium.webdriver.common.keys import Keys
from selenium.webdriver.chrome.service import Service
from selenium.webdriver.chrome.options import Options
from webdriver_manager.chrome import ChromeDriverManager

start_time = time.time()

def sanitize_filename(name):
    return re.sub(r'[\\/*?:"<>|]', "_", name)

chrome_options = Options()
# chrome_options.add_argument("--headless")
chrome_options.add_argument("--disable-gpu")
chrome_options.add_argument("--start-maximized")

driver = webdriver.Chrome(service=Service(ChromeDriverManager().install()), options=chrome_options)

username = ""
password = ""

print("[INFO] Авторизация...")
driver.get("https://ot.imes.su/login/index.php")
time.sleep(3)
driver.find_element(By.ID, "username").send_keys(username)
driver.find_element(By.ID, "password").send_keys(password + Keys.RETURN)
time.sleep(5)

if "login" in driver.current_url:
    print("Неверный логин или пароль.")
    driver.quit()
    exit()

id = 0
course_url = f"https://ot.imes.su/course/view.php?id={id}"
driver.get(course_url)
time.sleep(5)

all_items = driver.find_elements(By.XPATH, "//li[contains(@class, 'activity')]")
print(f"Найдено блоков активности: {len(all_items)}")

lessons = []
for item in all_items:
    try:
        name = item.text.strip()
        if "Видеоурок" not in name:
            continue
        link = item.find_element(By.TAG_NAME, "a").get_attribute("href")
        lessons.append((name, link))
    except Exception as e:
        print(f"Проблема с элементом: {e}")

print(f"Отфильтровано видеоуроков: {len(lessons)}")

os.makedirs("Физкультура", exist_ok=True)

session = requests.Session()
for cookie in driver.get_cookies():
    session.cookies.set(cookie['name'], cookie['value'])

for name, link in lessons:
    safe_name = sanitize_filename(name)
    print(f"Переход к уроку: {name}")
    driver.get(link)
    time.sleep(5)

    try:
        download_link = driver.find_element(By.XPATH, "//a[@title='СКАЧАТЬ ПРЕЗЕНТАЦИЮ']").get_attribute("href")
        print(f"Скачивание по ссылке: {download_link}")

        response = session.get(download_link)
        file_path = f"Физкультура/{safe_name}.pdf"

        with open(file_path, "wb") as f:
            f.write(response.content)
        print(f"Сохранено: {file_path}")
    except Exception as e:
        print(f"Не удалось найти или скачать презентацию для {name}: {e}")

driver.quit()
print(f"Завершено за {round(time.time() - start_time, 2)} сек.")
