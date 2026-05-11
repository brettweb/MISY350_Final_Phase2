import time
import streamlit as st
from app.services import User


def show_test_accounts():
    with st.container(border=True):
        st.markdown('### Test Accounts')
        col1, col2 , col3 = st.columns(3)
        with col1:
            st.markdown('**Owner**')
            st.write('Email: owner@shop.com')
            st.write('Password: owner123')
        with col2:
            st.markdown('**Employee**')
            st.write('Email: employee@shop.com')
            st.write('Password: employee123')
        with col3: 
            st.markdown('**Customer**')
            st.write('Email: customer@shop.com')
            st.write('Password: customer123')


def render_login_page(user_service):
    st.title('Small Business Inventory Manager')
    st.caption('Phase 2 Final Project Version')
    show_test_accounts()

    st.divider()
    st.info('Use the test accounts above so the app opens with sample data for each role.')

    st.subheader('Login')
    email = st.text_input('Email', key='login_email')
    password = st.text_input('Password', type='password', key='login_password')
    if st.button('Login Now', key='login_submit', type='primary', use_container_width=True):
        user = user_service.authenticate_user(email, password)
        if user:
            st.session_state.logged_in = True
            st.session_state.user = user
            st.session_state.role = user['role']
            st.session_state.page = 'home'
            st.success('Login successful.')
            time.sleep(0.5)
            st.rerun()
        else:
            st.error('Invalid email or password.')


def render_register_page(user_service):
    st.title('Register New Account')
    with st.form('register_form'):
        full_name = st.text_input('Full Name')
        email = st.text_input('Email')
        password = st.text_input('Password', type='password')
        role = st.selectbox('Select Role', ['Owner', 'Employee', 'Customer'])
        submitted = st.form_submit_button('Create Account', use_container_width=True)
    if submitted:
        success, message = user_service.register_user(full_name, email, password, role)
        if success:
            st.success(message)
            time.sleep(0.5)
            st.session_state.page = 'login'
            st.rerun()
        else:
            st.error(message)


def render_home_page(user_service, product_service):
    current_user = User(st.session_state.user)
    products = product_service.get_all_products()
    low_stock = product_service.get_low_stock_products()
    top_sellers = product_service.get_top_sellers()

    st.title('Home Dashboard')
    st.success(f"Welcome, {current_user.full_name} ({current_user.role})")

    m1, m2, m3, m4 = st.columns(4)
    m1.metric('Total Products', len(products))
    m2.metric('Low Stock Items', len(low_stock))
    m3.metric('Total Sales Logged', sum(item.get('sales', 0) for item in products))
    m4.metric('User Role', current_user.role)

    if top_sellers:
        st.divider()
        st.subheader('Top Seller Snapshot')
        top = top_sellers[0]
        st.write(f"The current top seller is **{top['name']}** with **{top['sales']}** sales logged.")

    st.divider()

    if current_user.can_view_users():
        tab1, tab2, tab3 = st.tabs(['Products', 'Low Stock', 'Users'])
    else:
        tab1, tab2 = st.tabs(['Products', 'Low Stock'])

    with tab1:
        st.subheader('Product Inventory')
        st.dataframe(products, use_container_width=True, hide_index=True)

    with tab2:
        st.subheader('Items That Need Attention')
        if low_stock:
            st.dataframe(low_stock, use_container_width=True, hide_index=True)
        else:
            st.success('No low stock items right now.')

    if current_user.can_view_users():
        with tab3:
            st.subheader('Registered Users')
            st.dataframe(
                user_service.safe_users_table(),
                use_container_width=True,
                hide_index=True
            )


def render_owner_dashboard(product_service, user_service, assistant):
    st.title('Owner Dashboard')
    st.caption('Owners can create, read, update, and delete product records.')

    tab1, tab2, tab3, tab4 = st.tabs(['Inventory', 'Add Product', 'Update / Delete', 'AI Assistant'])

    with tab1:
        products = product_service.get_all_products()
        low_stock = product_service.get_low_stock_products()
        c1, c2, c3 = st.columns(3)
        c1.metric('Products', len(products))
        c2.metric('Low Stock', len(low_stock))
        c3.metric('Users', len(user_service.get_all_users()))
        st.dataframe(products, use_container_width=True, hide_index=True)

    with tab2:
        st.subheader('Add New Product')
        with st.form('add_product_form'):
            col1, col2 = st.columns(2)
            with col1:
                product_name = st.text_input('Product Name')
                category = st.text_input('Category')
            with col2:
                price = st.number_input('Price', min_value=0.0, step=0.25, format='%.2f')
                stock = st.number_input('Stock', min_value=0, step=1)
            submitted = st.form_submit_button('Add Product', type='primary', use_container_width=True)
        if submitted:
            if product_name.strip() == '' or category.strip() == '':
                st.warning('Please complete all required fields.')
            else:
                product_service.add_product(product_name, category, price, stock, st.session_state.user['full_name'])
                st.success('Product added successfully.')
                time.sleep(0.5)
                st.rerun()

    with tab3:
        products = product_service.get_all_products()
        st.subheader('Update or Delete Products')
        if not products:
            st.warning('No products available.')
        else:
            selected_product = st.selectbox(
                'Select Product',
                options=products,
                format_func=lambda x: f"{x['name']} | Stock: {x['stock']} | ${x['price']:.2f}",
                key='owner_product_selector'
            )
            with st.form('update_product_form'):
                new_name = st.text_input('Edit Name', value=selected_product['name'])
                new_category = st.text_input('Edit Category', value=selected_product['category'])
                new_price = st.number_input('Edit Price', min_value=0.0, value=float(selected_product['price']), step=0.25, format='%.2f')
                new_stock = st.number_input('Edit Stock', min_value=0, value=int(selected_product['stock']), step=1)
                update_clicked = st.form_submit_button('Update Product', use_container_width=True)
            if update_clicked:
                product_service.update_product(selected_product['id'], new_name, new_category, new_price, new_stock)
                st.success('Product updated successfully.')
                time.sleep(0.5)
                st.rerun()

            if st.button('Delete Product', key='delete_product_btn', use_container_width=True):
                product_service.delete_product(selected_product['id'])
                st.success('Product deleted successfully.')
                time.sleep(0.5)
                st.rerun()

    with tab4:
        render_ai_assistant(assistant, 'owner')


def render_employee_dashboard(product_service, assistant):
    st.title('Employee Dashboard')
    st.caption('Employees can view products, log sales, and flag low-stock items.')

    tab1, tab2, tab3, tab4 = st.tabs(['View Catalog', 'Log Sale', 'Flag Low Stock', 'AI Assistant'])

    with tab1:
        products = product_service.get_all_products()
        st.subheader('Current Catalog')
        st.dataframe(products, use_container_width=True, hide_index=True)

    with tab2:
        products = product_service.get_all_products()
        st.subheader('Log Daily Sale')
        if not products:
            st.warning('No products available.')
        else:
            selected_item = st.selectbox(
                'Select Product Sold',
                options=products,
                key='sale_selector',
                format_func=lambda x: f"{x['name']} | Stock: {x['stock']}"
            )
            quantity = st.number_input('Enter Quantity Sold', min_value=1, step=1)
            if st.button('Submit Sale', key='submit_sale_btn', type='primary', use_container_width=True):
                success, message = product_service.log_sale(selected_item['id'], quantity)
                if success:
                    st.success(message)
                    time.sleep(0.5)
                    st.rerun()
                else:
                    st.error(message)

    with tab3:
        products = product_service.get_all_products()
        st.subheader('Flag Product as Low Stock')
        if not products:
            st.warning('No products available.')
        else:
            selected_flag_item = st.selectbox(
                'Select Product to Flag',
                options=products,
                key='flag_selector',
                format_func=lambda x: f"{x['name']} | Stock: {x['stock']}"
            )
            if st.button('Flag Item', key='flag_item_btn', type='primary', use_container_width=True):
                product_service.flag_low_stock(selected_flag_item['id'])
                st.success('Item flagged as low stock.')
                time.sleep(0.5)
                st.rerun()

    with tab4:
        render_ai_assistant(assistant, 'employee')

def render_customer_dashboard(product_service, assistant, user_email, order_service):
    st.title('Customer Page')
    st.caption('Customers can place orders and use AI assistance.')

    tab1, tab2, tab3 = st.tabs(['Client Order', 'Order History', 'AI Assistance'])

    with tab1:
        st.subheader('Client Order')

        products = product_service.get_all_products()

        if not products:
            st.warning('No products are available right now.')
        else:
            available_products = [item for item in products if item['stock'] > 0]

            if not available_products:
                st.error('All products are currently out of stock.')
            else:
                selected_product = st.selectbox(
                    'Product Name',
                    options=available_products,
                    key='customer_product_selector',
                    format_func=lambda item: item['name']
                )

                st.write(f"**Price:** ${selected_product['price']:.2f}")
                st.write(f"**Current Stock:** {selected_product['stock']} available")

                quantity = st.number_input(
                    'Quantity',
                    min_value=1,
                    max_value=int(selected_product['stock']),
                    value=1,
                    step=1,
                    key='customer_quantity'
                )

                total_price = float(selected_product['price']) * int(quantity)
                st.info(f"Total Amount: ${total_price:.2f}")

                if st.button('Buy', key='customer_buy_button', type='primary', use_container_width=True):
                    success, message = product_service.log_sale(selected_product['id'], quantity)

                    if success:
                        # Create order record
                        order_service.create_order(
                            user_email,
                            selected_product['id'],
                            selected_product['name'],
                            quantity,
                            selected_product['price']
                        )
                        st.success('Order successful.')
                        time.sleep(0.5)
                        st.rerun()
                    else:
                        st.error(message)

    with tab2:
        st.subheader('Your Order History')
        customer_orders = order_service.get_customer_orders(user_email)
        
        if not customer_orders:
            st.info('You have no orders yet.')
        else:
            for order in customer_orders:
                col1, col2, col3, col4, col5, col6 = st.columns(6)
                with col1:
                    st.write(f"**{order['product_name']}**")
                with col2:
                    st.write(f"Qty: {order['quantity']}")
                with col3:
                    st.write(f"${order['total']:.2f}")
                with col4:
                    st.write(order['created_at'])
                with col5:
                    st.write(order['id'])
                with col6:
                    if st.button('Delete', key=f"delete_order_{order['id']}", use_container_width=True):
                        success, del_message = order_service.delete_order(order['id'])
                        if success:
                            st.success('Order deleted and stock updated.')
                            time.sleep(0.5)
                            st.rerun()
                        else:
                            st.error(del_message)

    with tab3:
        render_ai_assistant(assistant, 'customer')

def render_ai_assistant(assistant, role_key):
    st.subheader('AI Inventory Assistant')
    st.caption('Ask about low stock, best sellers, out-of-stock items, or restocking priorities.')

    if f'messages_{role_key}' not in st.session_state:
        st.session_state[f'messages_{role_key}'] = [
            {
                'role': 'assistant',
                'content': 'Hi! I am the inventory assistant. Ask me what needs restocking or which products are selling best.'
            }
        ]

    if st.button('Clear Messages', key=f'clear_{role_key}_messages'):
        st.session_state[f'messages_{role_key}'] = [
            {
                'role': 'assistant',
                'content': 'Messages cleared. Ask me another inventory question.'
            }
        ]
        st.rerun()

    with st.container(border=True, height=280):
        for message in st.session_state[f'messages_{role_key}']:
            with st.chat_message(message['role']):
                st.write(message['content'])

    user_input = st.chat_input('Type your inventory question here...', key=f'{role_key}_chat_input')
    if user_input:
        st.session_state[f'messages_{role_key}'].append({'role': 'user', 'content': user_input})
        response = assistant.generate_response(user_input)
        st.session_state[f'messages_{role_key}'].append({'role': 'assistant', 'content': response})
        st.rerun()
