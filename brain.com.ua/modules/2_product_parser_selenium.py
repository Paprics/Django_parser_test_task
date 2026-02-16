from load_django import *
from parser_app.models import Product
from selenium import webdriver
from selenium.common import NoSuchElementException
from selenium.webdriver.common.by import By
from selenium.webdriver.support.wait import WebDriverWait
from selenium.webdriver.support import expected_conditions as EC
from pprint import pprint

def create_driver(headless=False):
    options = webdriver.ChromeOptions()
    options.add_argument("start-maximized")
    options.add_argument("--lang=uk-UA")
    if headless:
        options.add_argument("--headless=new")
    return webdriver.Chrome(options=options)


def search_product(driver, query: str):

    driver.get("https://brain.com.ua/")

    wait = WebDriverWait(driver, 10)

    search_form = wait.until(
        EC.visibility_of_element_located((
            By.XPATH,
            '//div[@class="header-bottom-in"]//form/input[@type="search" and @class="quick-search-input"]'
        ))
    )
    search_form.send_keys(query)

    button_search = wait.until(
        EC.element_to_be_clickable((By.XPATH, '//form[@class="qsr-form"]/input[@type="submit"]'))
    )
    button_search.click()

    wait = WebDriverWait(driver, 10)

    container = wait.until(
        EC.presence_of_element_located((By.XPATH, '//div[@class="tab-content"]'))
    )

    cards = container.find_elements(By.XPATH, './/div[contains(@class,"product-wrapper")]')
    first_card = cards[0].find_element(By.XPATH, './/div[@class="br-pp-img br-pp-img-grid"]')
    first_card.click()

def parse_title(driver):
    return driver.find_element(
        By.XPATH, '//div[contains(@class, "main-right-block ")]/h1'
    ).text


def parse_reviews(driver):
    container_review = driver.find_element(
        By.XPATH,
        '//div[contains(@class, "main-right-block")]//div[contains(@class, "fast-navigation-comments-body")]/a'
    )
    return "".join(ch for ch in container_review.text if ch.isdigit())


def parse_product_code(driver):
    el = driver.find_element(
        By.XPATH,
        '//div[@class="main-right-block "]//div[@id="product_code"]'
    )
    return el.text.split()[-1]


def parse_colors(driver):
    colors_container = driver.find_elements(
        By.XPATH,
        '//div[@class="series-colors-column"]//li/div[@class="slice"]'
    )

    return [
        color.get_dom_attribute("style").split()[-1].rstrip(";")
        for color in colors_container
    ]


def parse_memory(driver):
    memory_container = driver.find_elements(
        By.XPATH,
        '//div[contains(@class, "current-product-series")]//div[@class="series-items series-characteristics-container"]//a'
    )

    return [
        ''.join(chr for chr in item.text if chr.isdigit())
        for item in memory_container
    ]


def parse_prices(driver):
    try:
        container = driver.find_element(
            By.XPATH,
            '//div[contains(@class,"br-pr-price") and contains(@class,"main-price-block")]'
        )

        try:
            price_discounted = container.find_element(By.XPATH, './/div[contains(@class,"br-pr-np")]//span').text.strip()
        except:
            price_discounted = None

        try:
            price_original = container.find_element(By.XPATH, './/div[contains(@class,"br-pr-op")]//span').text.strip()
        except:
            price_original = None

        return price_original, price_discounted
    except:
        return None, None




def parse_images(driver):
    photo_container = driver.find_elements(
        By.XPATH,
        '//div[@class="product-modal-right"]//div[@class="slick-track"]//img[@class="dots-image"]'
    )
    return list(set(photo.get_attribute('src') for photo in photo_container))


def parse_specs(driver):
    driver.find_element(
        By.XPATH,
        '//div[@id="br-pr-7"]//button[@type="button" and @class="br-prs-button"]'
    ).click()

    spec_rows_container = driver.find_elements(By.XPATH, '//div[@class="br-pr-chr-item"]')

    product_specs = {}

    for spec_row in spec_rows_container:
        try:
            spec_title = spec_row.find_element(By.XPATH, './/h3').text.strip()
        except:
            continue

        specs_in_block = {}
        divs = spec_row.find_elements(By.XPATH, './/div[span]')
        for div in divs:
            try:
                key = div.find_element(By.XPATH, './span[1]').text.strip()
                value = div.find_element(By.XPATH, './span[2]').text.strip()
                specs_in_block[key] = value
            except:
                continue

        product_specs[spec_title] = specs_in_block

    return product_specs


def parse_product_page(driver) -> dict:

    title = parse_title(driver)
    reviews = parse_reviews(driver)
    product_code = parse_product_code(driver)
    colors = parse_colors(driver)
    memory = parse_memory(driver)
    price_original, price_discounted = parse_prices(driver)
    img_urls = parse_images(driver)
    product_specs = parse_specs(driver)

    manufacturer = product_specs.get('Інші', {}).get('Виробник')
    screen_diagonal = product_specs.get('Дисплей', {}).get('Діагональ екрану')
    screen_resolution = product_specs.get('Дисплей', {}).get('Роздільна здатність екрану')

    return {
        "title": title,
        "reviews": reviews,
        "product_code": product_code,
        "colors": colors,
        "memory": memory,
        "price_original": price_original,
        "price_discounted": price_discounted,
        "img_urls": img_urls,
        "product_specs": product_specs,
        "manufacturer": manufacturer,
        "screen_diagonal": screen_diagonal,
        "screen_resolution": screen_resolution,
    }

def print_product_info(data: dict):
    view = {
        "Полное название товара": data["title"],
        "Цвет": data["colors"],
        "Объем памяти": data["memory"],
        "Производитель": data["manufacturer"],
        "Цена обычная": data["price_original"],
        "Цена акционная": data["price_discounted"],
        "Все фото товара": data["img_urls"],
        "Код товара": data["product_code"],
        "Кол-во отзывов": data["reviews"],
        "Диагональ экрана": data["screen_diagonal"],
        "Разрешение дисплея": data["screen_resolution"],
        "Характеристики товара": data["product_specs"],
    }

    pprint(view, sort_dicts=False)

def save_product(product_info: dict):
    product = Product(
        title=product_info["title"],
        colors=product_info["colors"],
        memory=product_info["memory"],
        manufacturer=product_info["manufacturer"],
        price_original=product_info["price_original"],
        price_discounted=product_info["price_discounted"],
        product_code=product_info["product_code"],
        reviews=product_info["reviews"],
        screen_diagonal=product_info["screen_diagonal"],
        screen_resolution=product_info["screen_resolution"],
        img_urls=product_info["img_urls"],
        product_specs=product_info["product_specs"],
    )

    product.save()
    return product


def main(query: str):
    with create_driver() as driver:
        search_product(driver, query)
        product_info = parse_product_page(driver)
        print_product_info(product_info)
        result = save_product(product_info)

        print(f"Product: {result.title[:50]} | Save: id={result.id}")

if __name__ == "__main__":
    main(query='Apple iPhone 15 128GB Black')