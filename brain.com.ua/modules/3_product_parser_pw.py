import os
os.environ["DJANGO_ALLOW_ASYNC_UNSAFE"] = "true"
from load_django import *
from parser_app.models import Product
from playwright.sync_api import sync_playwright
from pprint import pprint
from utils import hex_to_name


def launch_browser():
    pw = sync_playwright().start()
    browser = pw.chromium.launch(headless=False)
    context = browser.new_context(
        viewport={"width": 1920, "height": 1080},
        user_agent="Mozilla/5.0 (Windows NT 10.0; Win64; x64) AppleWebKit/537.36 "
                   "(KHTML, like Gecko) Chrome/117.0.0.0 Safari/537.36",
        locale="uk-UA"
    )
    page = context.new_page()
    return page


def search_product(page, query: str):

    page.goto("https://brain.com.ua/")

    search_container = page.locator(
        'xpath=//div[@class="header-bottom"]//div[contains(@class, "search-form")]'
    )
    search_field = search_container.locator('xpath=.//input[@type="search"]')
    search_field.fill(query)

    search_button = page.locator('//input[@class="qsr-submit"]')
    search_button.wait_for(state="visible", timeout=10000)
    search_button.click(timeout=10000)

    result_container = page.locator(
        'xpath=//div[contains(@class, "active")]//div[contains(@class, "product-wrapper")]'
    )
    first_product = result_container.first
    first_product.locator('xpath=.//a').first.click()


def parse_title(page):
    return page.locator('//h1[contains(@class, "desktop-only-title")]').text_content().strip()


def parse_colors(page):
    colors_locator = page.locator('//div[@class="series-colors-column"]//div[@class="slice"]')
    colors = []
    for i in range(colors_locator.count()):
        hex_color = colors_locator.nth(i).get_attribute('style').strip(';').split(' ')[1]
        colors.append(hex_to_name(hex_color))
    return colors


def parse_memory(page):
    memory_container = page.locator(
        '//div[@class="br-wmore series-wrapper"]'
        '//div[contains(@class, "current-product-series")]'
        '//div[contains(@class, "series-characteristics-container")]'
        '//div[contains(@class, "series-item series-characteristic")]'
    )
    return [
        ''.join(
            chr for chr in i.text_content()
            if chr.isdigit()
        )
        for i in memory_container.all()
    ]


def parse_prices(page):
    price_container = page.locator(
        '//div[contains(@class, "main-price-block")]//div[@class="price-wrapper"]'
    )
    prices_raw = [" ".join(price.text_content().split()) for price in price_container.all()]

    try:
        price_original = "".join(ch for ch in prices_raw[0] if ch.isdigit())
    except IndexError:
        price_original = None

    try:
        price_discounted = "".join(ch for ch in prices_raw[1] if ch.isdigit())
    except IndexError:
        price_discounted = None

    return price_original, price_discounted


def parse_reviews(page):
    review_container = page.locator(
        '//div[contains(@class, "main-right-block")]//div[@class="fast-navigation-comments-body"]/a'
    ).first
    return review_container.text_content().strip()[0]


def parse_product_code(page):
    product_container = page.locator(
        '//div[@id="br-pr-1"]//div[@class="br-pr-code-wrapper"]//div[@id="product_code"]'
    )
    return product_container.text_content().split(':')[1].strip()


def parse_images(page):
    page.locator('//div[@id="br-pr-1"]//li[@class="open-photo"]').click()
    big_images = page.locator(
        '//div[@class="product-modal-right"]//div[contains(@class,"slick-track")]//img[@data-big-picture-src]'
    )
    return [img.get_attribute("data-big-picture-src") for img in big_images.all()]


def parse_specs(page):
    spec_sections_locator = page.locator('//div[@id="br-pr-7"]//div[@class="br-pr-chr-item"]')
    product_specs = {}
    for section in spec_sections_locator.all():
        section_title = section.locator('xpath=.//h3').text_content().strip()
        section_specs = {}
        spec_rows = section.locator('xpath=.//div/div')
        for row in spec_rows.all():
            spans = row.locator('span').all()
            if len(spans) >= 2:
                key = ' '.join(spans[0].text_content().split())
                value = ' '.join(spans[1].text_content().split())
                section_specs[key] = value
        product_specs[section_title] = section_specs
    return product_specs


def parse_product_page(page) -> dict:
    title = parse_title(page)
    colors = parse_colors(page)
    memory = parse_memory(page)
    price_original, price_discounted = parse_prices(page)
    reviews = parse_reviews(page)
    product_code = parse_product_code(page)
    img_urls = parse_images(page)
    product_specs = parse_specs(page)

    manufacturer = product_specs.get('Інші', {}).get('Виробник')
    screen_diagonal = product_specs.get('Дисплей', {}).get('Діагональ екрану')
    screen_resolution = product_specs.get('Дисплей', {}).get('Роздільна здатність екрану')

    return {
        "title": title,
        "colors": colors,
        "memory": memory,
        "price_original": price_original,
        "price_discounted": price_discounted,
        "reviews": reviews,
        "product_code": product_code,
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
        "Цена акционная (если есть)": data["price_discounted"],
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

    with launch_browser() as page:
        search_product(page, query)
        product_info = parse_product_page(page)
        print_product_info(product_info)
        result = save_product(product_info)
        print(f"Product: {result.title[:50]} | Save: id={result.id}")


if __name__ == "__main__":
    main("Apple iPhone 15 128GB Black")
