from selenium import webdriver
from selenium.webdriver.common.by import By
from selenium.webdriver.chrome.service import Service
from webdriver_manager.chrome import ChromeDriverManager
import time
import csv
from datetime import datetime
import os

def scrape_revolve_selenium(url, file_name, category):

    options = webdriver.ChromeOptions()
    options.add_argument("--start-maximized")
    options.add_argument("--disable-blink-features=AutomationControlled")

    driver = webdriver.Chrome(service=Service(ChromeDriverManager().install()), options=options)
    driver.get(url)

    time.sleep(3.5) 

    # -----------------------------
    # CATEGORY PATH
    # -----------------------------
    li_elements = driver.find_elements(
    By.CSS_SELECTOR,
    "#rev_content > div > nav > ol")

    texts = []

    for i, li in enumerate(li_elements):
        try:
            span = li.find_element(By.CSS_SELECTOR, "a > span")
            text = span.text.strip()
            
          #  print(f"{i}: {text}")
            texts.append(text)
            
        except Exception as e:
            print(f"{i}: No span found")

    texts = ['Women','Clothing',category]
    category_path_str = " > ".join(texts)

    # -----------------------------
    # TITLE
    # -----------------------------
    title = driver.find_element(By.CSS_SELECTOR, "h1[property='name']").text
    title = title.split('\n')[0]

    # -----------------------------
    # BRAND
    # -----------------------------
    brand = driver.find_element(By.CSS_SELECTOR, "a[property='brand']").text

    # -----------------------------
    # Image and Video URLs
    # -----------------------------
    ul = driver.find_element(
    By.CSS_SELECTOR,
    "#model-1-images ul")
    li_elements = ul.find_elements(By.TAG_NAME, "li")
    image_urls = []
    for i, li in enumerate(li_elements):
        try:
            img = li.find_element(By.TAG_NAME, "img")
            src = img.get_attribute("src") or img.get_attribute("data-lazy-srcset")
            image_urls.append(src)
            
        except Exception as e:
            print(f"{i}: No image found")

    video = 'video'

    # -----------------------------
    # COLOR
    # -----------------------------
    color = driver.find_element(By.CSS_SELECTOR, "#colors-container > span").text

    # -----------------------------
    # DESCRIPTION
    # -----------------------------
    ul = driver.find_element(By.CSS_SELECTOR, "#product-details__description > ul")
    li_elements = ul.find_elements(By.TAG_NAME, "li")
    description = [
    li.get_attribute("textContent").strip()
    for li in li_elements]

    # -----------------------------
    # PRICE AND SIZES
    # -----------------------------
    sale_price = driver.find_element(By.CSS_SELECTOR, "#markdownPrice").text
    og_price = driver.find_element(By.CSS_SELECTOR, "#retailPriceStrikethrough").text

    if not sale_price:
        sale_price = driver.find_element(By.CSS_SELECTOR, "#retailPrice").text
        og_price = sale_price

    element = driver.find_element(
    By.CSS_SELECTOR,
    "#lazy-load-size-module > div > div.product-sizes.product-sections")

    ##size-ul > li:nth-child(1) > label > span.push-button__copy

    sizes = element.get_attribute("data-available-sizes")
    sizes_list = sizes.split(",")
    if len(sizes_list)>1:
        not_avail_sizes = []
        for siz in sizes_list:
            try:
                element = driver.find_element(By.CSS_SELECTOR, f"#size-options-{siz}")
                qty = element.get_attribute("data-qty")
                if qty=="0":
                    not_avail_sizes.append(siz)
            except:
                not_avail_sizes = ['!!!!!!!!!!!!!!!!FIX']

    else:
        not_avail_sizes = []

    driver.quit()

    data = {
    "Category_path": category_path_str,
    "Title": title,
    "Brand": brand.split('\n')[1],
    "Source": url,
    "Captured_at": datetime.now().isoformat(),
    "Captured_by": "VS",
    "Color": color,
    "Marketplace": "https://www.revolve.com/",
    "Description": " | ".join(description), 
    "Sizes": ", ".join(sizes_list),
    "Not_avail_sizes": " | ".join(not_avail_sizes),
    "og_price": og_price,
    "sale_price": sale_price,
    "image_urls": " ; ".join(image_urls)}

    #print(data)

    file_exists = os.path.isfile(file_name)

    with open(file_name, mode="a", newline="", encoding="utf-8") as file:
        writer = csv.DictWriter(file, fieldnames=data.keys())

        # write header only once
        if not file_exists:
            writer.writeheader()

        writer.writerow(data)

    print(f"{title} appended to CSV")

# RUN
#file_name = "testing_ski.csv"
#category = 'Ski'
#url = "https://www.revolve.com/perfect-moment-polar-ski-jacket-in-burgundy/dp/PMOM-WO54/"
#scrape_revolve_selenium(url, file_name, category)


def all_in_page(page):
    driver = webdriver.Chrome()
    driver.get(page)

    time.sleep(5)  # let page load (you can replace with WebDriverWait later)

    ul = driver.find_element(By.CSS_SELECTOR, "#plp-prod-list")
    li_elements = ul.find_elements(By.TAG_NAME, "li")

    hrefs = []
    idx_not_working = []

    for idx, li in enumerate(li_elements):
        try:
            a_tag = li.find_element(By.CSS_SELECTOR, "a")
            href = a_tag.get_attribute("href")
            
            if href:
                hrefs.append(href)
                #print(href)
            else:
                #print(f"[{idx}] No href found !!!!!!!!!!!!!!!!!!!!! ")
                idx_not_working.append(idx)

        except Exception as e:
            #print(f"[{idx}] Error: {e}  !!!!!!!!!!!!!!!!!!!!! ")
            idx_not_working.append((idx,e))

    print(f"\nTotal hrefs collected: {len(hrefs)}")
    #print(idx_not_working)

    driver.quit()
    return hrefs

didnt_work = "didnt_work.txt"

pages = ["https://www.revolve.com/jumpsuits/br/8e3089/?navsrc=left&pageNum=1",
"https://www.revolve.com/jumpsuits/br/8e3089/?navsrc=left&pageNum=2"]
file_name = "jumpsuits.csv"
category = 'Jumpsuits'

for page in pages:
    for url in all_in_page(page):
        #print(url)
        try:
            scrape_revolve_selenium(url, file_name,category)
        except Exception as e:
            print(f"skipped {url} because {e}")
            with open(didnt_work, "a", encoding="utf-8") as f:
                f.write(url + "\n")


print(f'done all in {category}')

