from app.data import generate_user_id, generate_product_id, now_string


class User:
    def __init__(self, user_dict):
        self.id = user_dict.get('id')
        self.full_name = user_dict.get('full_name')
        self.email = user_dict.get('email')
        self.role = user_dict.get('role')

    def can_view_users(self):
        return self.role == 'Owner'

    def can_manage_products(self):
        return self.role == 'Owner'

    def can_log_sales(self):
        return self.role in ['Owner', 'Employee']


class ProductService:
    def __init__(self, data_manager):
        self.data_manager = data_manager

    def get_all_products(self):
        return self.data_manager.load_products()

    def add_product(self, name, category, price, stock, created_by):
        products = self.get_all_products()
        new_product = {
            'id': generate_product_id(products),
            'name': name.strip(),
            'category': category.strip(),
            'price': float(price),
            'stock': int(stock),
            'sales': 0,
            'low_stock_flag': int(stock) < 5,
            'created_by': created_by,
            'created_at': now_string()
        }
        products.append(new_product)
        self.data_manager.save_products(products)
        return new_product

    def update_product(self, product_id, name, category, price, stock):
        products = self.get_all_products()
        for item in products:
            if item['id'] == product_id:
                item['name'] = name.strip()
                item['category'] = category.strip()
                item['price'] = float(price)
                item['stock'] = int(stock)
                item['low_stock_flag'] = int(stock) < 5
                self.data_manager.save_products(products)
                return True
        return False

    def delete_product(self, product_id):
        products = self.get_all_products()
        new_products = [item for item in products if item['id'] != product_id]
        self.data_manager.save_products(new_products)
        return len(new_products) != len(products)

    def log_sale(self, product_id, quantity):
        products = self.get_all_products()
        for item in products:
            if item['id'] == product_id:
                if quantity > item['stock']:
                    return False, 'Not enough stock available.'
                item['stock'] -= int(quantity)
                item['sales'] += int(quantity)
                item['low_stock_flag'] = item['stock'] < 5
                self.data_manager.save_products(products)
                return True, 'Sale logged successfully.'
        return False, 'Product was not found.'

    def flag_low_stock(self, product_id):
        products = self.get_all_products()
        for item in products:
            if item['id'] == product_id:
                item['low_stock_flag'] = True
                self.data_manager.save_products(products)
                return True
        return False

    def get_low_stock_products(self):
        return [item for item in self.get_all_products() if item['stock'] < 5 or item['low_stock_flag']]

    def get_top_sellers(self):
        return sorted(self.get_all_products(), key=lambda x: x.get('sales', 0), reverse=True)


class UserService:
    def __init__(self, data_manager):
        self.data_manager = data_manager

    def get_all_users(self):
        return self.data_manager.load_users()

    def authenticate_user(self, email, password):
        for user in self.get_all_users():
            if user['email'].lower() == email.lower() and user['password'] == password:
                return user
        return None

    def register_user(self, full_name, email, password, role):
        users = self.get_all_users()
        if full_name.strip() == '' or email.strip() == '' or password.strip() == '':
            return False, 'Please fill in all fields.'
        for user in users:
            if user['email'].lower() == email.lower():
                return False, 'An account with this email already exists.'
        new_user = {
            'id': generate_user_id(users),
            'full_name': full_name.strip(),
            'email': email.strip(),
            'password': password,
            'role': role,
            'created_at': now_string()
        }
        users.append(new_user)
        self.data_manager.save_users(users)
        return True, 'Registration successful.'

    def safe_users_table(self):
        safe_users = []
        for user in self.get_all_users():
            safe_users.append({
                'id': user['id'],
                'full_name': user['full_name'],
                'email': user['email'],
                'role': user['role'],
                'created_at': user['created_at']
            })
        return safe_users


class OrderService:
    def __init__(self, data_manager, product_service):
        self.data_manager = data_manager
        self.product_service = product_service

    def get_all_orders(self):
        return self.data_manager.load_orders()

    def create_order(self, user_email, product_id, product_name, quantity, price):
        orders = self.get_all_orders()
        order_id = f"ORD{len(orders) + 1:03d}"
        new_order = {
            'id': order_id,
            'user_email': user_email,
            'product_id': product_id,
            'product_name': product_name,
            'quantity': quantity,
            'price': price,
            'total': float(price) * int(quantity),
            'created_at': now_string()
        }
        orders.append(new_order)
        self.data_manager.save_orders(orders)
        return new_order

    def get_customer_orders(self, user_email):
        all_orders = self.get_all_orders()
        return [order for order in all_orders if order['user_email'] == user_email]

    def delete_order(self, order_id):
        orders = self.get_all_orders()
        order_to_delete = None
        
        for order in orders:
            if order['id'] == order_id:
                order_to_delete = order
                break
        
        if order_to_delete:
            # Restore the stock
            products = self.product_service.get_all_products()
            for product in products:
                if product['id'] == order_to_delete['product_id']:
                    product['stock'] += int(order_to_delete['quantity'])
                    product['sales'] -= int(order_to_delete['quantity'])
                    self.data_manager.save_products(products)
                    break
            
            # Remove the order
            new_orders = [order for order in orders if order['id'] != order_id]
            self.data_manager.save_orders(new_orders)
            return True, 'Order deleted successfully.'
        
        return False, 'Order not found.'

