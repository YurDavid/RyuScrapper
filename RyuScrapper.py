import os
import time
import requests
from bs4 import BeautifulSoup
from selenium import webdriver
from selenium.webdriver.chrome.service import Service
from selenium.webdriver.chrome.options import Options
from webdriver_manager.chrome import ChromeDriverManager
from dotenv import load_dotenv

load_dotenv()
SERIES_URL = os.getenv("SERIES_URL")

# === Configuration ===
base_dir = os.getcwd()
series_url = SERIES_URL  # change for another series
wait_time = 3  # seconds to wait for page to load

# === Selenium setup ===
chrome_options = Options()
chrome_options.add_argument("--disable-gpu")
chrome_options.add_argument("--no-sandbox")

driver = webdriver.Chrome(service=Service(ChromeDriverManager().install()), options=chrome_options)

# Step 1: Load series page
driver.get(series_url)
time.sleep(wait_time)  # wait for JS to populate the chapter links

# Step 2: Grab all chapter links
soup = BeautifulSoup(driver.page_source, "html.parser")
chapter_links = [a['href'] for a in soup.select("div.m-main a") if a.get('href')]

print(f"Found {len(chapter_links)} chapters/pages.")

for idx, chapter_url in enumerate(chapter_links, start=1):
    print(f"\nProcessing Chapter/Page {idx}: {chapter_url}")
    driver.get(chapter_url)
    time.sleep(wait_time)  # wait for JS to render images

    # Step 3: Grab all comic images
    chap_soup = BeautifulSoup(driver.page_source, "html.parser")
    images = [img['src'] for img in chap_soup.select("img.m-viewer-page-comic-img") if img.get('src')]

    print(f"Found {len(images)} images in Chapter/Page {idx}")

    if not images:
        print("No images found. Skipping...")
        continue

    # Step 4: Create folder for this chapter/page
    chapter_folder = os.path.join(base_dir, f"Episode_{idx}")
    os.makedirs(chapter_folder, exist_ok=True)

    # Step 5: Download all images
    for j, img_url in enumerate(images, start=1):
        try:
            img_data = requests.get(img_url).content
            img_path = os.path.join(chapter_folder, f"{j:02d}.jpg")
            with open(img_path, "wb") as f:
                f.write(img_data)
                
            print(f"Saved {img_path}")
        except requests.exceptions.RequestException as e:
            print(f"Failed to download image {img_url}: {e}")

driver.quit()
print("\nAll done!")
