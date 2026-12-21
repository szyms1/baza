%%writefile app.py
import streamlit as st
import magazyn
import pandas as pd

# Ustawienia strony Streamlit
st.set_page_config(page_title="System Zarządzania Magazynem", layout="centered")

# --- Stylizacja świąteczna: Noc, śnieg, Mikołaj i wysoki kontrast ---
swiateczny_html = """
<style>
/* Ciemne nocne tło dla całej aplikacji i wysoki kontrast dla czcionek */
.stApp {
    background-color: #0b132b !important; /* Głębsza noc */
    color: #ffffff !important;            /* Czysta biel dla maksymalnej czytelności */
}

/* Dodatkowe wymuszenie kontrastu dla nagłówków i mniejszych tekstów */
h1, h2, h3, h4, h5, h6, p, label, .stMarkdown {
    color: #ffffff !important;
    text-shadow: 1px 1px 2px rgba(0, 0, 0, 0.8); /* Delikatny cień dla lepszej ostrości */
}

/* Czytelniejsze etykiety pól formularzy */
.stWidgetFormLabel {
    color: #ffffff !important;
    font-weight: bold !important;
}

/* Efekt padającego śniegu */
@keyframes snowfall {
    0% { transform: translateY(-10px) translateX(0); opacity: 1; }
    100% { transform: translateY(100vh) translateX(50px); opacity: 0.3; }
}

.snow-container {
    position: fixed;
    top: 0;
    left: 0;
    width: 100%;
    height: 100%;
    z-index: 0;
    pointer-events: none;
}

.flake {
    position: absolute;
    top: -10px;
    background: white;
    border-radius: 50%;
    animation: snowfall linear infinite;
}

/* Przelatujący Mikołaj */
@keyframes fly-santa {
    0% { left: -150px; top: 15%; transform: scale(0.6) rotate(5deg); }
    50% { top: 12%; }
    100% { left: 100%; top: 15%; transform: scale(0.6) rotate(5deg); }
}

.santa {
    position: fixed;
    z-index: 1;
    pointer-events: none;
    animation: fly-santa 25s linear infinite;
    font-size: 3rem;
}
</style>

<div class="snow-container">
    <div class="flake" style="left: 10%; width: 4px; height: 4px; animation-duration: 10s; animation-delay: 0s;"></div>
    <div class="flake" style="left: 25%; width: 6px; height: 6px; animation-duration: 8s; animation-delay: 2s;"></div>
    <div class="flake" style="left: 40%; width: 3px; height: 3px; animation-duration: 12s; animation-delay: 1s;"></div>
    <div class="flake" style="left: 55%; width: 5px; height: 5px; animation-duration: 9s; animation-delay: 3s;"></div>
    <div class="flake" style="left: 70%; width: 7px; height: 7px; animation-duration: 11s; animation-delay: 0s;"></div>
    <div class="flake" style="left: 85%; width: 4px; height: 4px; animation-duration: 13s; animation-delay: 4s;"></div>
</div>

<div class="santa">🎅🛷🦌🦌</div>
"""

st.markdown(swiateczny_html, unsafe_allow_html=True)

st.title("📦 Świąteczny Magazyn (Etap 1)")
st.subheader("Praca w pamięci RAM - nocna aura i szybkie zarządzanie zapasami")

# 5. Inicjalizacja danych w st.session_state (wykonywana tylko raz na sesję)
if "towary" not in st.session_state:
    st.session_state["towary"] = magazyn.generuj_towary(seed=42)

# --- Sekcja szybkiej edycji dla istniejących produktów ---
st.write("### ⚡ Szybka korekta stanu towarów")
if not st.session_state["towary"].empty:
    lista_produktow = st.session_state["towary"]["nazwa"].tolist()

    col_prod, col_val, col_add, col_sub = st.columns([3, 2, 2, 2])
    with col_prod:
        wybrany_towar = st.selectbox("Wybierz towar do szybkiej zmiany:", lista_produktow, label_visibility="collapsed")
    with col_val:
        szybka_ilosc = st.number_input("Ilość:", min_value=1, value=1, step=1, key="quick_qty", label_visibility="collapsed")
    with col_add:
        if st.button("➕ Dodaj", use_container_width=True):
            st.session_state["towary"] = magazyn.przyjecie(
                st.session_state["towary"], wybrany_towar, szybka_ilosc
            )
            st.rerun()
    with col_sub:
        if st.button("➖ Odejmij", use_container_width=True):
            try:
                st.session_state["towary"] = magazyn.wydanie(
                    st.session_state["towary"], wybrany_towar, szybka_ilosc
                )
                st.rerun()
            except ValueError as e:
                st.error(str(e))
else:
    st.info("Magazyn jest pusty. Użyj poniższego formularza, aby dodać nowy produkt.")

st.write("---")

# Formularz operacji magazynowych (dodawanie nowych produktów i operacje tradycyjne)
st.write("### 🛠️ Tradycyjny formularz operacji")
with st.form(key="operacja_form"):
    nazwa_input = st.text_input("Nazwa towaru:", value="").strip()
    ilosc_input = st.number_input("Ilość (szt.):", min_value=1, value=1, step=1)
    typ_operacji = st.radio("Typ operacji:", ["Przyjęcie", "Wydanie"])
    submit_button = st.form_submit_button(label="Zatwierdź")

if submit_button:
    if not nazwa_input:
        st.warning("Proszę wpisać nazwę towaru.")
    else:
        try:
            if typ_operacji == "Przyjęcie":
                st.session_state["towary"] = magazyn.przyjecie(
                    st.session_state["towary"], nazwa_input, ilosc_input
                )
                st.success(f"Pomyślnie przyjęto {ilosc_input} szt. towaru '{nazwa_input.lower()}'.")
            elif typ_operacji == "Wydanie":
                st.session_state["towary"] = magazyn.wydanie(
                    st.session_state["towary"], nazwa_input, ilosc_input
                )
                st.success(f"Pomyślnie wydano {ilosc_input} szt. towaru '{nazwa_input.lower()}'.")
        except ValueError as e:
            st.error(f"Błąd operacji: {str(e)}")

# Wyświetlenie aktualnego stanu magazynu pod formularzem
st.write("---")
st.write("### 📋 Aktualny stan asortymentu")
st.dataframe(st.session_state["towary"], use_container_width=True)

# --- Wykres produktów ---
st.write("### 📊 Wykres ilości produktów")
if not st.session_state["towary"].empty:
    # Przygotowanie danych do wykresu
    chart_data = st.session_state["towary"].set_index("nazwa")
    st.bar_chart(chart_data["liczba"])
else:
    st.info("Brak danych do wyświetlenia wykresu.")

# Wyświetlenie metryk
st.write("---")
stats = magazyn.podsumowanie_magazynu(st.session_state["towary"])
col1, col2, col3 = st.columns(3)
with col1:
    st.metric("Łączny zapas (szt.)", stats["razem_sztuk"])
with col2:
    st.metric("Unikalne pozycje", stats["unikalne_pozycje"])
with col3:
    st.metric("Największy zapas", stats["najwiekszy_zapas"])
