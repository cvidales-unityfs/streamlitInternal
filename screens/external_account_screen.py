import streamlit as st

import streamlit as st
import pandas as pd
import json
from utils.api_functions import get_liquidation_address_id, update_developer_fee, create_virtual_accounts    
from utils.logging_functions import save_fee_log
from utils.api_functions import get_virtual_accounts
from utils.logging_functions import json_response_to_flat_csv_bytes
from utils.input_validations import is_valid_routing_number, get_iban_country, is_valid_bic, is_valid_iban

def show_external_account_screen():
    """Pantalla de creación de virtual account"""
    st.markdown("### Virtual Account")
    
    # Información adicional
    #st.info("Esta herramienta te permite actualizar el developer fee para direcciones de liquidación específicas.")


    
    # Variable para almacenar la información de la dirección
    liq_address_info = None
    
    col1, col2 = st.columns([1, 1])
    
    # --- Entradas del formulario ---
    with st.form("new_external_account_form"):
        with col1:
            customer_id = st.text_input("Customer ID* ", help="Ingresa el UUID del cliente")
            account_type = st.selectbox("Account Type*", options=["us", "iban", "cable"], help="Selecciona el tipo de cuenta")
            account_owner_name = st.text_input("Account Owner Name*", help="Ingresa el nombre del propietario de la cuenta")
            bank_name = st.text_input("Bank Name*", help="Ingresa el nombre de la banca")
            account_owner_type = st.selectbox("Account Owner Type*", options=["individual", "business"], help="Selecciona el tipo de propietario de la cuenta")
            if account_owner_type == "individual":
                first_name = st.text_input("First Name*", help="Ingresa el nombre del propietario de la cuenta")
                last_name = st.text_input("Last Name*", help="Ingresa el apellido del propietario de la cuenta")
            elif account_owner_type == "business":
                business_name = st.text_input("Business Name*", help="Ingresa el nombre de la empresa")
            address_street = st.text_input("Address Street*", help="Ingresa la dirección de la cuenta")
            address_city = st.text_input("City*", help="Ingresa la ciudad de la cuenta")
            address_state = st.text_input("State", help="ISO 3166-2 letras solo para USA")
            address_postal_code = st.text_input("Postal Code", help="Ingresa el código postal de la cuenta")
            address_country = st.text_input("Country*", help="Ingresa el país de la cuenta")
            api_key = st.text_input("API Key* ", type="password", help="Ingresa tu clave de API")
        
        with col2:
            if account_type == "us":
                account_account_number = st.text_input("Account Number*", value='', help="Ingresa el número de cuenta")
                account_routing_number = st.text_input("Routing Number*", value='', help="Ingresa el número de routing")
                if account_routing_number:
                    if is_valid_routing_number(account_routing_number):
                        st.success("✅ Valid routing number")
                    else:
                        st.error("❌ Invalid routing number")
                account_checking_or_savings = st.selectbox("Checking or Savings*", options=["checking", "savings"], help="Selecciona el tipo de cuenta")
            elif account_type == "iban":
                iban_account_number = st.text_input("IBAN*", value='', help="Ingresa el número de cuenta")
                if iban_account_number:
                    if is_valid_iban(iban_account_number):
                        st.success("✅ Valid IBAN")
                    else:
                        st.error("❌ Invalid IBAN")
                iban_bic = st.text_input("BIC*", help="Ingresa el BIC")
                if iban_bic:
                    if is_valid_bic(iban_bic):
                        st.success("✅ Valid BIC")
                    else:
                        st.error("❌ Invalid BIC")

            elif account_type == "cable":
                cable_account_number = st.text_input("Account Number*", value='', help="Ingresa el número de cuenta")
        
        submitted = st.form_submit_button("Add External Account")
    iban_country = get_iban_country(iban_account_number)
    if account_type == "us":
        currency = "usd"
    elif account_type == "iban":
        currency = "eur"
    elif account_type == "cable":
        currency = "mxn"
    # --- Procesar formulario ---
    
    external_account_payload = {'customer_id': customer_id, 'account_type':account_type, 'account_owner_name':account_owner_name, 'bank_name':bank_name, 'account_owner_type':account_owner_type, 
                                'first_name':first_name, 'last_name':last_name, 'business_name':business_name, 'address_street':address_street, 'address_city':address_city, 'address_state':address_state, 
                                'address_postal_code':address_postal_code, 'address_country':address_country, 
                                'account_account_number':account_account_number, 'account_routing_number':account_routing_number, 'account_checking_or_savings':account_checking_or_savings, 
                                'iban_account_number':iban_account_number, 'iban_bic':iban_bic, 
                                'cable_account_number':cable_account_number, 
                                'api_key':api_key}
    if submitted:
        if not all([customer_id, account_type, account_owner_name, bank_name, account_owner_type , address_street, address_city, address_postal_code, address_country, api_key]):
            st.error("❌ Hay campos vacíos. Por favor completa todos los campos.")
        else:
            with st.spinner("Procesando solicitud..."):


                status_code, response_text, success = create_virtual_accounts(external_account_payload)
                
                
                if success:
                    st.subheader("Respuesta de la API")
                    st.code(response_text)
                    
                    if status_code == 201:
                        st.success("✅ Virtual account creada exitosamente.")
                        # --- NUEVO: Botón para descargar la información de la cuenta creada ---
                        
                        try:
                            response_dict = json.loads(response_text)
                        except Exception:
                            response_dict = {"error": "No se pudo parsear la respuesta como JSON"}
                        st.download_button(
                            label="Descargar información de la cuenta",
                            data=json.dumps(response_dict, indent=2, ensure_ascii=False),
                            file_name="virtual_account_info.json",
                            mime="application/json"
                        )
                    else:
                        st.warning(f"⚠️ La operación se completó pero con código de estado: {status_code}")
                else:
                    st.error(f"❌ Error inesperado: {response_text}")
                    
    st.markdown("### Client accounts")

    
    with st.form("Download client accounts"):
        
        customer_id = st.text_input("Customer ID* ", help="Ingresa el UUID del cliente")
        api_key = st.text_input("API Key* ", type="password", help="Ingresa tu clave de API")
        
        clientaccount_csv = st.form_submit_button("Download client accounts")
    
    if clientaccount_csv:
        print(customer_id)
        print(api_key)
        if  all([customer_id, api_key]):

            status_code, response_text, success = get_virtual_accounts(customer_id, api_key)
            print(response_text)
            
            if success:

                try:
                    csv_bytes = json_response_to_flat_csv_bytes(response_text)
                    st.download_button(
                        label="Descargar CSV",
                        data=csv_bytes,
                        file_name="client_accounts.csv",
                        mime="text/csv"
                    )
                except Exception as e:
                    st.error(f"Error procesando el JSON: {e}")
                    