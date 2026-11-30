import os
from datetime import datetime
from flask import Flask, render_template
from bs4 import BeautifulSoup
from selenium import webdriver
from selenium.webdriver.chrome.service import Service
from selenium.webdriver.chrome.options import Options
from webdriver_manager.chrome import ChromeDriverManager
from selenium.webdriver.common.by import By
from selenium.webdriver.support.ui import WebDriverWait
from selenium.webdriver.support import expected_conditions as EC

app = Flask(__name__)

def get_power_lotto_numbers():
    """從台灣彩券官網爬取最新威力彩開獎號碼"""
    chrome_options = Options()
    chrome_options.add_argument("--headless")
    chrome_options.add_argument("--no-sandbox")
    chrome_options.add_argument("--disable-dev-shm-usage")

    raw_path = ChromeDriverManager().install()
    if os.name == 'nt' and not raw_path.endswith(".exe"):
        driver_dir = os.path.dirname(raw_path)
        driver_path = os.path.join(driver_dir, "chromedriver.exe")
    else:
        driver_path = raw_path

    service = Service(driver_path)
    driver = webdriver.Chrome(service=service, options=chrome_options)

    try:
        driver.get("https://www.taiwanlottery.com/")
        WebDriverWait(driver, 10).until(
            EC.presence_of_all_elements_located((By.CSS_SELECTOR, "div.result-balls"))
        )
        soup = BeautifulSoup(driver.page_source, "html.parser")
    finally:
        driver.quit()

    result_balls = soup.find_all("div", class_="result-balls")
    if len(result_balls) < 2:
        raise RuntimeError("找不到威力彩開獎區塊，網頁結構可能已變更。")

    result_ball = result_balls[1]
    ball_numbers = result_ball.find_all("div", class_="ball")
    if len(ball_numbers) < 7:
        raise RuntimeError("開獎號碼數量不足，網頁結構可能已變更。")

    first_area = [ball.text.strip() for ball in ball_numbers[:6]]
    second_area = ball_numbers[6].text.strip()

    return first_area, second_area

@app.route("/")
def index():
    fetch_time = datetime.now().strftime("%Y-%m-%d %H:%M:%S")
    try:
        first_area, second_area = get_power_lotto_numbers()
        return render_template(
            "index.html",
            lottery_name="威力彩 (Power Lottery)",
            first_area=first_area,
            second_area=second_area,
            fetch_time=fetch_time,
            error=None
        )
    except Exception as e:
        return render_template(
            "index.html",
            lottery_name="威力彩 (Power Lottery)",
            first_area=[],
            second_area="",
            fetch_time=fetch_time,
            error=f"無法取得最新開獎號碼：{str(e)}"
        )

if __name__ == "__main__":
    app.run(debug=True)