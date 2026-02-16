from load_django import *
from parser_app.models import Product
import requests
from bs4 import BeautifulSoup
from pprint import pprint

HEADERS = {
    "User-Agent": "Mozilla/5.0 (Windows NT 10.0; Win64; x64) "
                  "AppleWebKit/537.36 (KHTML, like Gecko) "
                  "Chrome/120.0.0.0 Safari/537.36"
}


def get_soup(url: str) -> BeautifulSoup | None:
    try:
        response = requests.get(url, headers=HEADERS)
        response.raise_for_status()
        return BeautifulSoup(response.content, 'lxml')
    except Exception as e:
        print(f"Bad response: {e}")
        return None


def get_title(soup: BeautifulSoup) -> str | None:
    try:
        return soup.find('h1', class_="desktop-only-title").text.strip()
    except AttributeError:
        return


def get_colors(soup: BeautifulSoup) -> list[str] | None:
    colors = []
    try:
        slices = soup.select('div.series-colors-column div.slice')
        for s in slices:
            style = s.get('style', '')
            if 'background:' in style:
                hex_code = style.split('background:')[1].strip('; ').strip()
                colors.append(hex_code)
    except AttributeError:
        return

    return colors



def get_memory(soup: BeautifulSoup) -> list[str] | None:
    try:
        block = soup.select_one('.stuff-series.stuff-series-characteristics')
        items = block.select('.series-item.series-characteristic')
        memory = [
            ''.join(c for c in i.get_text() if c.isdigit())
            for i in items if i.a
        ]
    except AttributeError:
        return
    return memory if memory else None


def get_prices(soup: BeautifulSoup) -> tuple[str | None, str | None]:
    try:
        price_container = soup.find("div", class_="br-pr-price main-price-block")

        try:
            price_original = price_container.find('div', class_="price-wrapper").find('span').text.strip()
        except AttributeError:
            price_original = None

        try:
            price_discounted = price_container.find('span', class_="red-price").text.strip()
        except AttributeError:
            price_discounted = None

        return price_original, price_discounted

    except AttributeError:
        return None, None



def get_images(soup: BeautifulSoup) -> list[str] | None:
    try:
        img_container = soup.find_all('a', class_="product-modal-button")
        img_urls = [
            img.find('img').get('src')
            for img in img_container if img.find('img')
        ]
    except AttributeError:
        return

    return img_urls



def get_reviews(soup: BeautifulSoup) -> str | None:
    try:
        reviews_tag = soup.select_one('a.reviews-count span')
        return reviews_tag.get_text(strip=True) if reviews_tag else 0
    except Exception:
        return None


def get_code_product(soup: BeautifulSoup) -> str | None:
    try:
        code_tag = soup.select_one('div#product_code span.br-pr-code-val')
        return  code_tag.get_text(strip=True) if code_tag else None

    except Exception:
        return None




def get_characteristics(soup: BeautifulSoup) -> dict[str, dict[str, str]] | None:
    try:
        characteristics = {}
        container = soup.find('div', class_="br-pr-tblock br-pr-chr-wrap", id="br-pr-7")
        if not container:
            return None

        for item in container.find_all('div', class_="br-pr-chr-item"):
            try:
                category_name = item.find('h3').get_text(strip=True)
                category_specs = {}

                for spec in item.find_all('div'):
                    spans = spec.find_all('span')
                    if len(spans) < 2:
                        continue
                    try:
                        key = spans[0].get_text(strip=True)
                        a_tags = spans[1].find_all('a')
                        value = ', '.join(a.get_text(strip=True) for a in a_tags) if a_tags else spans[1].get_text(strip=True)
                        clean_value = ' '.join(value.replace('\xa0', ' ').split())
                        category_specs[key] = clean_value
                    except AttributeError:
                        continue

                characteristics[category_name] = category_specs
            except AttributeError:
                continue

        return characteristics if characteristics else None
    except AttributeError:
        return None

def main(url: str):
    soup = get_soup(url)
    if not soup:
        print("Bad response")
        return

    title = get_title(soup)
    colors = get_colors(soup)
    memory = get_memory(soup)
    price_original, price_discounted = get_prices(soup)
    images = get_images(soup)
    product_code = get_code_product(soup)
    reviews = get_reviews(soup)
    characteristics = get_characteristics(soup)

    manufacturer = characteristics.get('Інші', {}).get('Виробник')
    screen_diagonal = characteristics.get('Дисплей', {}).get('Діагональ екрану')
    screen_resolution = characteristics.get('Дисплей', {}).get('Роздільна здатність екрану')

    product_info = {
        "Полное название товара": title,
        "Цвет": colors,
        "Объем памяти": memory,
        "Производитель": manufacturer,
        "Цена обычная": price_original,
        "Цена акционная (если есть)": price_discounted,
        "Все фото товара": images,
        "Код товара": product_code,
        "Кол-во отзывов": reviews,
        "Диагональ экрана": screen_diagonal,
        "Разрешение дисплея": screen_resolution,
        "Характеристики товара": characteristics
    }

    pprint(product_info, sort_dicts=False)

    product = Product.objects.create(
        title=title,
        colors=colors,
        memory=memory,
        manufacturer= manufacturer,
        price_original=price_original,
        price_discounted=price_discounted,
        product_code=product_code,
        reviews=reviews,
        screen_diagonal = screen_diagonal,
        screen_resolution = screen_resolution,
        img_urls=images,
        product_specs=characteristics
    )
    product.save()
    print(f"Product: {product.title[:50]} | Save: id={product.id}")


if __name__ == "__main__":
    URL = "https://brain.com.ua/ukr/Mobilniy_telefon_Apple_iPhone_16_Pro_Max_256GB_Black_Titanium-p1145443.html"
    main(URL)