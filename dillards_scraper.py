from selenium import webdriver
from selenium.webdriver.common.by import By
from selenium.webdriver.chrome.service import Service
from selenium.webdriver.support.ui import WebDriverWait
from selenium.webdriver.support import expected_conditions as EC
from webdriver_manager.chrome import ChromeDriverManager
import time
import csv
import json
from datetime import datetime
import os
import re

def scrape_dillards_selenium(url, file_name, category, pattern = r"\d+$"):

    match = re.search(pattern, url)
    if match:
        url_code = match.group(0)

    options = webdriver.ChromeOptions()
    options.add_argument("--start-maximized")
    options.add_argument("--disable-blink-features=AutomationControlled")
    # A real-looking UA helps a little against bot detection:
    options.add_argument(
        "user-agent=Mozilla/5.0 (Windows NT 10.0; Win64; x64) "
        "AppleWebKit/537.36 (KHTML, like Gecko) "
        "Chrome/124.0.0.0 Safari/537.36"
    )

    driver = webdriver.Chrome(
        service=Service(ChromeDriverManager().install()), options=options
    )
    driver.get(url)

    time.sleep(3.5)

    # -----------------------------
    # TITLE
    # -----------------------------
    try:
        title = driver.find_element(By.CSS_SELECTOR, "#ProductDisplay > div.row.m-0.d-flex.justify-content-between > div.col-sm-6.col-md-4.col-lg-4.col-xl-4.shopperActionsColumn > h1 > span.product__title--desc.m-b-10").text.strip() 
    except Exception:
        title = ''

    if not title:
        try:
            title = driver.find_element(By.CSS_SELECTOR,"#ProductForm > div.row > div.col-7 > h2 > span.product__title--desc.m-b-10").text.strip()
        except Exception:
            title =""

    if not title:
        try:
            title = driver.find_element(By.CSS_SELECTOR,"#BundleDisplay > div > div.row.m-0.d-flex.justify-content-between > div.col-lg-10.col-xl-10 > div > div.col-sm-4.col-md-7 > div > h1 > span.product__title--desc.m-b-10").text.strip()
        except Exception:
            title =""

    

    try:
        asin = driver.find_element(By.CSS_SELECTOR, f"#product-description-{url_code} > div:nth-child(1) > span").text.strip() 
    except Exception:
        asin = ''

    if not asin:
        try:
            asin = driver.find_element(By.CSS_SELECTOR, f"#BundleDisplay > div > div.row.m-0.d-flex.justify-content-between > div.col-lg-10.col-xl-10 > div > div.col-sm-4.col-md-7 > div > span").text.strip() 
        except Exception:
            asin = ''     

    # -----------------------------
    # BRAND
    # -----------------------------
    try:
        brand = driver.find_element(
            By.CSS_SELECTOR, "#ProductDisplay > div.row.m-0.d-flex.justify-content-between > div.col-sm-6.col-md-4.col-lg-4.col-xl-4.shopperActionsColumn > h1 > span.product__title--brand.m-b-10 > a"
        ).text.strip()
    except Exception:
        brand = ""

    if not brand:
        try:
            brand = driver.find_element(
                By.CSS_SELECTOR, "#ProductForm > div.row > div.col-7 > h2 > span.product__title--brand.m-b-10 > a"
            ).text.strip()
        except Exception:
            brand = ""

    if not brand:
        try:
            brand = driver.find_element(
                By.CSS_SELECTOR, "#BundleDisplay > div > div.row.m-0.d-flex.justify-content-between > div.col-lg-10.col-xl-10 > div > div.col-sm-4.col-md-7 > div > h1 > span.product__title--brand.m-b-10 > a"
            ).text.strip()
        except Exception:
            brand = ""


    # -----------------------------
    # RATINGS
    # -----------------------------
    try:
        rating = driver.find_element(
            By.CSS_SELECTOR, "#reviewHeader > div > div > div.bv_rating_summary_buttons_container > button:nth-child(1) > div.bv_avgRating_component_container.notranslate"
        ).text.strip()
        rating = float(rating)
        num_ratings = driver.find_element(
            By.CSS_SELECTOR, "#reviewHeader > div > div > div.bv_rating_summary_buttons_container > button:nth-child(1) > div.bv_avgRating_component_container.notranslate"
        ).text.strip()
        num_ratings = int(num_ratings)
    except Exception:
        rating = None
        num_ratings = None

    # -----------------------------
    # IMAGE URLS
    # -----------------------------
    image_urls = []

    # #BundleDisplay > img:nth-child(1)
    # https://dimg.dillards.com/is/image/DillardsZoom/mainProduct/alex-marie-liza-anywhere-everywhere-coordinating-peak-lapel-blazer---brooke-vest--alexa-high-rise-ankle-pant/00000000__20592802_03_ai.jpg
    # https://dimg.dillards.com/is/image/DillardsZoom/mainProduct/alex-marie-liza-anywhere-everywhere-coordinating-peak-lapel-blazer---brooke-vest--alexa-high-rise-ankle-pant/00000001_zi_20592802.jpg
    # https://dimg.dillards.com/is/image/DillardsZoom/mainProduct/alex-marie-liza-anywhere-everywhere-coordinating-peak-lapel-blazer---brooke-vest--alexa-high-rise-ankle-pant/00000000__20592802_01_ai.jpg

    try:
        i=1
        while i <100:
            img = driver.find_element(
                By.CSS_SELECTOR,
                f"#BundleDisplay > img:nth-child({i})",
            )
            src = (
                img.get_attribute("src")
                or img.get_attribute("data-src")
                or img.get_attribute("data-lazy-srcset")
            )
            image_urls.append(src)
            i+=1

    except Exception:
        image_urls = []

    if not image_urls:
        try:
            img = driver.find_element(
                By.CSS_SELECTOR,
                "#main-product-image",
            )
            src = (
                img.get_attribute("src")
                or img.get_attribute("data-src")
                or img.get_attribute("data-lazy-srcset")
            )
            image_urls.append(src)

            img_code = src[-12:-4]

            for i in range(9):
                image_urls.append(f"{src[:-17]}0__{img_code}_0{i+1}_ai.jpg")

        except Exception:
            image_urls = []

    video = ""

    # -----------------------------
    # COLOR
    # -----------------------------
    colors = []
    idx = 0
    while idx<100:
        try:
            color = driver.find_element(
                By.CSS_SELECTOR,
                f"#Color{idx}",
            ).text.strip()
            colors.append(color)
            idx +=1
        except Exception:
            break

    # -----------------------------
    # DESCRIPTION
    # -----------------------------

    # to get prod_id:
    # #product-description-512291253
    # #product-description-512291253 > div:nth-child(3) > ul > li:nth-child(1)
    # <div class="col-sm-12 product-description " id="product-description-512291253">
    description = []

    #click on the button to open the description
    try:
        btn = driver.find_element(
            By.CSS_SELECTOR,
            "#ProductForm > div.row > div.col-7 > div.panel.product-description-wrapper > button")
        driver.execute_script("arguments[0].scrollIntoView({block: 'center'});", btn)
        time.sleep(0.5)
        driver.execute_script("arguments[0].click();", btn)  # JS click avoids overlay/intercept issues
        time.sleep(1.5)
    except Exception as e:
        print("description expand button not found/clickable:", e)

    try:
        container = driver.find_element(By.CSS_SELECTOR, "[id^='product-description-']")
        url_code = container.get_attribute("id").replace("product-description-", "")
    except Exception:
        print('no url_code found')

    idx = 1
    while idx<100:
        try:
            bullet = driver.find_element(
                By.CSS_SELECTOR,
                f"#product-description-{url_code} > div:nth-child(3) > ul > li:nth-child({idx})",
            )
            description.append(bullet.text)
            idx+=1
        except Exception:
            break

    if not description:
        try:
            idx = 1
            while idx<100:
                bullet = driver.find_element(
                    By.CSS_SELECTOR,
                    f".col-sm-12.product-description  > div:nth-child(3) > ul > li:nth-child({idx})",
                )
                description.append(bullet.text)
                idx+=1
        except Exception:
            description = []
  
    idx =0
    while idx<100:
        try:
            bullet = driver.find_element(
                By.CSS_SELECTOR,
                f"#product-more-details-{url_code} > div > ul > li:nth-child({idx})",
            )
            description.append(bullet.text)
            idx+=1
        except Exception:
            break

    # -----------------------------
    # PRICE
    # -----------------------------
    try:
        price_el = driver.find_element(
        By.CSS_SELECTOR,
        "#ProductDisplay > div.row.m-0.d-flex.justify-content-between > div.col-sm-6.col-md-4.col-lg-4.col-xl-4.shopperActionsColumn > div.price-wrapper > div > span",)
        price = float(price_el.get_attribute("data-usd"))
    except Exception:
        price = None

    if not price:
        try:
            price_el = driver.find_element(
            By.CSS_SELECTOR,
            "#ProductForm > div.row > div.col-7 > div.price-wrapper > div > span",)
            price = float(price_el.get_attribute("data-usd"))
        except Exception:
            price = None

    # -----------------------------
    # SIZES
    # -----------------------------
    sizes_list = []
    for idx in range(10):
        try:
            size = driver.find_element(By.CSS_SELECTOR,f"#Size{idx}")
            sizes_list.append(size.text)
        except:
            break

    driver.quit()

    # -----------------------------
    # DATA
    # -----------------------------

    data = {
        "Category_path": category,
        "Title": title,
        "Brand": brand,
        "Source": url,
        "Asin":asin,
        "Captured_at": datetime.now().isoformat(),
        "Captured_by": "Selenium_Scraper",
        "Color": colors,
        "Marketplace": "https://www.dillards.com/",
        "Description": description,
        "Sizes": sizes_list,
        "price": price,
        "image_urls": image_urls,
        "Rating":rating,
        "Num_ratings": num_ratings
    }

    print(data)

    if os.path.exists(file_name):
        try:
            with open(file_name, "r", encoding="utf-8") as f:
                all_products = json.load(f)
        except json.JSONDecodeError:
            all_products = []
    else:
        all_products = []

    all_products.append(data)

    with open(file_name, "w", encoding="utf-8") as f:
        json.dump(all_products, f, indent=4, ensure_ascii=False)

    print(f"{title} appended to JSON")


# ---------------------------------------------------------------------
# COLLECT ALL PRODUCT LINKS ON A LISTING PAGE
# ---------------------------------------------------------------------
def all_in_page(page):
    options = webdriver.ChromeOptions()
    options.add_argument("--start-maximized")
    options.add_argument("--disable-blink-features=AutomationControlled")
    driver = webdriver.Chrome(
        service=Service(ChromeDriverManager().install()), options=options
    )
    driver.get(page)

    time.sleep(5)
    num = 1
    hrefs = []
    while num<1000:
        cards = driver.find_elements(
            By.CSS_SELECTOR,f"#NavigationTemplate > div:nth-child(2) > div.col-sm-10.results-column > div.CatalogEntryList.col.p-0 > div.row.tilesWrapper > div:nth-child({num}) > div:nth-child(1) > div > a")
        for a_tag in cards:
            try:
                href = a_tag.get_attribute("href")
                if href and "/p/" in href and href not in hrefs:  # **VERIFY** url pattern
                    hrefs.append(href)
            except Exception:
                break
        num+=1

    print(f"\nTotal hrefs collected: {len(hrefs)}")
    driver.quit()
    return hrefs


# =====================================================================
# RUN
# =====================================================================

category = "women-suits-suit-separates"
categories = ["women-suits-suit-separates","women-shorts","women-jumpsuits-rompers"]

didnt_work = f"didnt_work_dillards_{category}.txt"
urls_scraped = f"urls_dillards_{category}.txt"
file_name = f"dillards_{category}.json"
pattern = r"\d+$"

page = f"https://www.dillards.com/c/{category}"
pages = [page]
length = 200
for i in range(length):
    pages.append(f"{page}?pageNumber={i+2}")
# "https://www.dillards.com/c/women-suits-suit-separates?pageNumber=2"

if __name__ == "__main__":
    total_urls = 0
    for page in pages:
        all_urls = all_in_page(page)
        total_urls += len(all_urls)
        if len(all_urls)==0:
            break
        with open(urls_scraped, "a", encoding="utf-8") as f:
            f.write(f'page{page}\n')
            f.write('\n'.join(all_urls))
        for url in all_urls:
            try:
                scrape_dillards_selenium(url, file_name, category)
                time.sleep(2)  # be polite / reduce bot-flagging
            except Exception as e:
                print(f"skipped {url} because {e}")
                with open(didnt_work, "a", encoding="utf-8") as f:
                   f.write(url + "\n")

    print(f"done all in {category}")
