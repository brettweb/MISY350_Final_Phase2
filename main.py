import streamlit as st
from app.data import DataManager
from app.services import UserService, ProductService, OrderService
from app.ai_assistant import AIChatAssistant
from app.pages import (
    render_login_page,
    render_register_page,
    render_home_page,
    render_owner_dashboard,
    render_employee_dashboard,
    render_customer_dashboard,
)

st.set_page_config(
    page_title='Small Business Inventory Manager',
    layout='wide',
    initial_sidebar_state='expanded'
)


def setup_session_state():
    if 'page' not in st.session_state:
        st.session_state.page = 'login'
    if 'logged_in' not in st.session_state:
        st.session_state.logged_in = False
    if 'user' not in st.session_state:
        st.session_state.user = None
    if 'role' not in st.session_state:
        st.session_state.role = None


def render_sidebar():
    with st.sidebar:
        st.title('Navigation')
        if not st.session_state.logged_in:
            if st.button('Login', key='login_btn', type='primary', use_container_width=True):
                st.session_state.page = 'login'
                st.rerun()
            if st.button('Register', key='register_btn', use_container_width=True):
                st.session_state.page = 'register'
                st.rerun()
        else:
            st.write(f"Logged in as: **{st.session_state.role}**")
            if st.button('Home', key='home_btn', type='primary', use_container_width=True):
                st.session_state.page = 'home'
                st.rerun()
            if st.session_state.role == 'Owner':
                if st.button('Owner Dashboard', key='owner_btn', use_container_width=True):
                    st.session_state.page = 'owner'
                    st.rerun()
            if st.session_state.role == 'Employee':
                if st.button('Employee Dashboard', key='employee_btn', use_container_width=True):
                    st.session_state.page = 'employee'
                    st.rerun()
            if st.session_state.role == 'Customer':
                if st.button('Customer Page', key='customer_btn', use_container_width=True):
                    st.session_state.page = 'customer'
                    st.rerun()
            st.divider()
            if st.button('Logout', key='logout_btn', use_container_width=True):
                st.session_state.logged_in = False
                st.session_state.user = None
                st.session_state.role = None
                st.session_state.page = 'login'
                st.rerun()


def require_login():
    if not st.session_state.logged_in:
        st.warning('Please log in first.')
        st.stop()


def main():
    setup_session_state()

    data_manager = DataManager()
    user_service = UserService(data_manager)
    product_service = ProductService(data_manager)
    order_service = OrderService(data_manager, product_service)
    assistant = AIChatAssistant(product_service)

    render_sidebar()

    if st.session_state.page == 'login':
        render_login_page(user_service)
    elif st.session_state.page == 'register':
        render_register_page(user_service)
    elif st.session_state.page == 'home':
        require_login()
        render_home_page(user_service, product_service)
    elif st.session_state.page == 'owner':
        require_login()
        if st.session_state.role != 'Owner':
            st.error('You do not have permission to view this page.')
            st.stop()
        render_owner_dashboard(product_service, user_service, assistant)
    elif st.session_state.page == 'employee':
        require_login()
        if st.session_state.role != 'Employee':
            st.error('You do not have permission to view this page.')
            st.stop()
        render_employee_dashboard(product_service, assistant)
    elif st.session_state.page == 'customer':
        require_login()
        if st.session_state.role != 'Customer':
            st.error('You do not have permission to view this page.')
            st.stop()
        render_customer_dashboard(product_service, assistant, st.session_state.user['email'], order_service)


if __name__ == '__main__':
    main()
