from selenium import webdriver
from selenium.webdriver.chrome.service import Service
from selenium.webdriver.common.by import By
from webdriver_manager.chrome import ChromeDriverManager
from bs4 import BeautifulSoup
import time

driver = webdriver.Chrome(service=Service(ChromeDriverManager().install()))
# # Step 1: Set up Chrome driver
# service = Service(r"../chromedriver-win64/chromedriver-win64/chromedriver.exe")  
# driver = webdriver.Chrome(service=service)

# Step 2: Open the webpage
driver.get("https://rohit-paradkar-portfolio.netlify.app/")
time.sleep(3)  # wait for JS to load

# Step 3: Get the rendered HTML
html = driver.page_source
soup = BeautifulSoup(html, 'html.parser')

# Step 4: Extract project categories
project_categories = soup.find_all('span', class_="project-category")

for cat in project_categories:
    print(cat.text.strip())

driver.quit()

