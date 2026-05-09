import os


class AIChatAssistant:
    def __init__(self, product_service):
        self.product_service = product_service

    def build_inventory_context(self):
        products = self.product_service.get_all_products()
        lines = []
        for item in products:
            lines.append(
                f"{item['name']} | category: {item['category']} | price: ${item['price']:.2f} | "
                f"stock: {item['stock']} | sales: {item['sales']} | low stock: {item['low_stock_flag']}"
            )
        return '\n'.join(lines)

    def fallback_response(self, user_prompt):
        prompt = user_prompt.lower()
        products = self.product_service.get_all_products()

        if 'low stock' in prompt:
            low_items = self.product_service.get_low_stock_products()
            if not low_items:
                return 'There are currently no low-stock items.'
            response = 'These items are currently low on stock:\n'
            for item in low_items:
                response += f"- {item['name']} (Stock: {item['stock']})\n"
            return response

        if 'best selling' in prompt or 'most popular' in prompt:
            top_items = self.product_service.get_top_sellers()[:3]
            response = 'Top selling products:\n'
            for item in top_items:
                response += f"- {item['name']} (Sales: {item['sales']})\n"
            return response

        if 'out of stock' in prompt:
            out_items = [item for item in products if item['stock'] == 0]
            if not out_items:
                return 'No items are currently out of stock.'
            response = 'These items are out of stock:\n'
            for item in out_items:
                response += f"- {item['name']}\n"
            return response

        if 'catalog' in prompt or 'show products' in prompt:
            response = 'Current catalog:\n'
            for item in products:
                response += f"- {item['name']} | ${item['price']:.2f} | Stock: {item['stock']}\n"
            return response

        if 'help' in prompt:
            return (
                'Try asking:\n'
                '- What items are low on stock?\n'
                '- What are the best selling products?\n'
                '- Which items are out of stock?\n'
                '- Show products in the catalog\n'
                '- What should we restock first?'
            )

        return 'OpenAI is not connected right now, but I can still answer basic inventory questions. Type help to see examples.'

    def generate_response(self, user_prompt):
        api_key = os.getenv('OPENAI_API_KEY')
        if not api_key:
            return self.fallback_response(user_prompt)

        try:
            from openai import OpenAI
            client = OpenAI(api_key=api_key)
            context = self.build_inventory_context()
            system_message = (
                'You are an inventory assistant for a small bakery business. '
                'Use the inventory data to give short, helpful answers about stock, sales, restocking, and product decisions. '
                'Do not make up products that are not listed.'
            )
            user_message = f"Inventory data:\n{context}\n\nUser question: {user_prompt}"
            response = client.chat.completions.create(
                model='gpt-4o-mini',
                messages=[
                    {'role': 'system', 'content': system_message},
                    {'role': 'user', 'content': user_message}
                ],
                temperature=0.3
            )
            return response.choices[0].message.content
        except Exception as error:
            return f'AI connection error: {error}. The app can still use the basic inventory assistant.'
