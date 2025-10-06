import os


def process_text_for_markdown(text):
    """
    Заменяем элементы, которые зарезервированы для маркдауна
    """
    if text:
        reserved_elements = ['\\', '[', ']', '_', '*', '(', ')', '~', '`', '>', '#', '+', '-', '=', '|', '{', '}', '.', '!' ]
        good_elements = ['\n']
        for elem in reserved_elements:
            text = text.replace(elem, f'\{elem}')

        for elem in good_elements:
            text = text.replace(f'\{elem}', elem)
    else:
        text = "None"

    return text


def get_image(image_name):
    """
    Получаем изображение
    """
    return open(os.path.join(os.getcwd(), 'design', image_name),  'rb')


def get_file_full_path(full_path):
    """
    Получаем изображение
    """
    return open(full_path,  'rb')


def make_product_groups(products):
    """
    Turn db product row (domain first) -> [domain, id, product_name, product_link]
    into groups -> {domain: [[id, product_name, product_link]], ...}
    """
    products_dict = {}
    for row in products:
        domain, other = row["domain"], row

        if domain in products_dict:
            products_dict[domain].append(other)
        else:
            products_dict[domain] = [other]

    return products_dict


def make_user_products_list_message(products):
    text = ""
    for domain in products:
        text += f"*{process_text_for_markdown(domain.title())}*\n"

        for row in products[domain]:
            id, name, link, price = row["id"], row["name"], row["link"], row["price"]
            text += f"\+ [{name[:30]}\.\.\.]({link}) \- {price} руб\. \[*{id}*\]\n"

        text += '\n'

    return text.strip()
