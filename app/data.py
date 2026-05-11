import json
from pathlib import Path
from datetime import datetime

DATA_FOLDER = Path('.')
USERS_FILE = DATA_FOLDER / 'users.json'
PRODUCTS_FILE = DATA_FOLDER / 'products.json'
ORDERS_FILE = DATA_FOLDER / 'orders.json'


def now_string():
    return datetime.now().strftime('%Y-%m-%d %H:%M:%S')


DEFAULT_USERS = [
    {
        'id': 'U001',
        'full_name': 'Default Owner',
        'email': 'owner@shop.com',
        'password': 'owner123',
        'role': 'Owner',
        'created_at': '2026-04-10 10:23:39'
    },
    {
        'id': 'U002',
        'full_name': 'Default Employee',
        'email': 'employee@shop.com',
        'password': 'employee123',
        'role': 'Employee',
        'created_at': '2026-04-10 10:23:39'
    },
    {
        'id': 'U003',
        'full_name': 'Default Customer',
        'email': 'customer@shop.com',
        'password': 'customer123',
        'role': 'Customer',
        'created_at': '2026-04-10 10:23:39'
    }
]

DEFAULT_PRODUCTS = [
    {
        'id': 'P001',
        'name': 'Chocolate Chip Cookies',
        'category': 'Bakery',
        'price': 3.50,
        'stock': 12,
        'sales': 5,
        'low_stock_flag': False,
        'created_by': 'Owner',
        'created_at': '2026-04-10 10:23:39'
    },
    {
        'id': 'P002',
        'name': 'Blueberry Muffins',
        'category': 'Bakery',
        'price': 4.25,
        'stock': 4,
        'sales': 8,
        'low_stock_flag': True,
        'created_by': 'Owner',
        'created_at': '2026-04-10 10:23:39'
    },
    {
        'id': 'P003',
        'name': 'Coffee Cake Slice',
        'category': 'Bakery',
        'price': 4.75,
        'stock': 9,
        'sales': 3,
        'low_stock_flag': False,
        'created_by': 'Owner',
        'created_at': '2026-04-10 10:23:39'
    }
]

DEFAULT_ORDERS = []


class DataManager:
    def __init__(self, users_file=USERS_FILE, products_file=PRODUCTS_FILE, orders_file=ORDERS_FILE):
        self.users_file = Path(users_file)
        self.products_file = Path(products_file)
        self.orders_file = Path(orders_file)
        self.setup_files()

    def setup_files(self):
        if not self.users_file.exists():
            self.save_json(self.users_file, DEFAULT_USERS)
        if not self.products_file.exists():
            self.save_json(self.products_file, DEFAULT_PRODUCTS)
        if not self.orders_file.exists():
            self.save_json(self.orders_file, DEFAULT_ORDERS)

    def load_json(self, file_path):
        with open(file_path, 'r') as file:
            return json.load(file)

    def save_json(self, file_path, data):
        with open(file_path, 'w') as file:
            json.dump(data, file, indent=4)

    def load_users(self):
        return self.load_json(self.users_file)

    def save_users(self, users):
        self.save_json(self.users_file, users)

    def load_products(self):
        return self.load_json(self.products_file)

    def save_products(self, products):
        self.save_json(self.products_file, products)

    def load_orders(self):
        return self.load_json(self.orders_file)

    def save_orders(self, orders):
        self.save_json(self.orders_file, orders)


def generate_user_id(users):
    if len(users) == 0:
        return 'U001'
    numbers = [int(user['id'][1:]) for user in users if user.get('id', '').startswith('U')]
    next_number = max(numbers) + 1 if numbers else 1
    return f'U{next_number:03d}'


def generate_product_id(products):
    if len(products) == 0:
        return 'P001'
    numbers = [int(product['id'][1:]) for product in products if product.get('id', '').startswith('P')]
    next_number = max(numbers) + 1 if numbers else 1
    return f'P{next_number:03d}'
