import streamlit as st
import magazyn

# Ustawienia strony Streamlit
st.set_page_config(page_title="System Zarządzania Magazynem", layout="centered")
st.title("📦 System Zarządzania Magazynem (Etap 1)")
st.subheader("Praca w pamięci RAM - bez zapisu trwałych danych")

# 5. Inicjalizacja danych w st.session_state (wykonywana tylko raz na sesję)
if "towary" not in st.session_state:
    st.session_state["towary"] = magazyn.generuj_towary(seed=42)

# Formularz operacji magazynowych
st.write("### Wykonaj operację")
with st.form(key="operacja_form"):
    # Pole wyboru/wpisywania towaru
    nazwa_input = st.text_input("Nazwa towaru:", value="").strip()
    
    # Wybór ilości (min. 1)
    ilosc_input = st.number_input("Ilość (szt.):", min_value=1, value=1, step=1)
    
    # Wybór rodzaju operacji
    typ_operacji = st.radio("Typ operacji:", ["Przyjęcie", "Wydanie"])
    
    submit_button = st.form_submit_button(label="Zatwierdź")

# Obsługa wysłania formularza
if submit_button:
    if not nazwa_input:
        st.warning("Proszę wpisać nazwę towaru.")
    else:
        try:
            if typ_operacji == "Przyjęcie":
                # Wywołanie funkcji z magazyn.py i przypisanie wyniku do session_state
                st.session_state["towary"] = magazyn.przyjecie(
                    st.session_state["towary"], nazwa_input, ilosc_input
                )
                st.success(f"Pomyślnie przyjęto {ilosc_input} szt. towaru '{nazwa_input.lower()}'.")
            
            elif typ_operacji == "Wydanie":
                # Wywołanie funkcji z magazyn.py i przypisanie wyniku do session_state
                st.session_state["towary"] = magazyn.wydanie(
                    st.session_state["towary"], nazwa_input, ilosc_input
                )
                st.success(f"Pomyślnie wydano {ilosc_input} szt. towaru '{nazwa_input.lower()}'.")
        
        except ValueError as e:
            # Prezentacja błędów biznesowych użytkownikowi
            st.error(f"Błąd operacji: {str(e)}")

# Wyświetlenie aktualnego stanu magazynu pod formularzem
st.write("---")
st.write("### 📋 Aktualny stan asortymentu")
st.dataframe(st.session_state["towary"], use_container_width=True)

# Wyświetlenie metryk z dodatkowej funkcji (podsumowanie)
stats = magazyn.podsumowanie_magazynu(st.session_state["towary"])

col1, col2, col3 = st.columns(3)
with col1:
    st.metric("Łączny zapas (szt.)", stats["razem_sztuk"])
with col2:
    st.metric("Unikalne pozycje", stats["unikalne_pozycje"])
with col3:
    st.metric("Największy zapas", stats["najwiekszy_zapas"])
