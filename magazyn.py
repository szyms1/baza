import random
import pandas as pd

def generuj_towary(seed=42):
    """
    Generuje początkowy stan magazynu jako pandas DataFrame.
    Dobrano 7 przykładowych towarów z branży ogólnospożywczej/magazynowej.
    """
    rng = random.Random(seed)
    towary_lista = ["mleko", "chleb", "masło", "kawa", "herbata", "cukier", "mąka"]
    
    dane = []
    for towar in towary_lista:
        # Losujemy początkową liczbę sztuk od 5 do 30
        liczba = rng.randint(5, 30)
        dane.append({"nazwa": towar, "liczba": liczba})
        
    return pd.DataFrame(dane)

def przyjecie(df, nazwa, n):
    """
    Przyjmuje towar do magazynu. Zwraca nową kopię DataFrame.
    Jeśli towar już istnieje, zwiększa jego ilość.
    Jeśli nie istnieje, dopisuje go jako nowy wiersz.
    """
    if n <= 0:
        raise ValueError("Ilość przyjmowanego towaru musi być większa od zera.")
    
    # Pracujemy na kopii DataFrame
    nowy_df = df.copy()
    nazwa_znormalizowana = nazwa.strip().lower()
    
    # Sprawdzamy, czy towar już jest w magazynie
    maska = nowy_df["nazwa"] == nazwa_znormalizowana
    if maska.any():
        # Bezpieczna modyfikacja wartości bez chain-assignment
        indeks = nowy_df[maska].index[0]
        nowy_df.loc[indeks, "liczba"] += n
    else:
        # Dopisywanie nowego towaru przez pd.concat
        nowy_wiersz = pd.DataFrame([{"nazwa": nazwa_znormalizowana, "liczba": n}])
        nowy_df = pd.concat([nowy_df, nowy_wiersz], ignore_index=True)
        
    return nowy_df

def wydanie(df, nazwa, n):
    """
    Wydaje towar z magazynu. Zwraca nową kopię DataFrame.
    Zgłasza ValueError, gdy towaru nie ma lub jego stan jest niewystarczający.
    """
    if n <= 0:
        raise ValueError("Ilość wydawanego towaru musi być większa od zera.")
        
    nowy_df = df.copy()
    nazwa_znormalizowana = nazwa.strip().lower()
    
    maska = nowy_df["nazwa"] == nazwa_znormalizowana
    if not maska.any():
        raise ValueError(f"Towar '{nazwa_znormalizowana}' nie istnieje w magazynie.")
        
    indeks = nowy_df[maska].index[0]
    aktualny_stan = nowy_df.loc[indeks, "liczba"]
    
    if aktualny_stan < n:
        raise ValueError(f"Niewystarczająca ilość towaru '{nazwa_znormalizowana}' na stanie (dostępne: {aktualny_stan} szt.).")
        
    # Odejmujemy stan
    nowy_df.loc[indeks, "liczba"] -= n
    return nowy_df

def podsumowanie_magazynu(df):
    """
    Dodatkowa funkcja analityczna (wymóg nr 6):
    Zwraca słownik z podstawowymi metrykami magazynowymi:
    - Łączna liczba wszystkich sztuk towarów
    - Liczba unikalnych pozycji asortymentowych
    - Nazwa towaru o największym zapasie
    """
    if df.empty:
        return {"razem_sztuk": 0, "unikalne_pozycje": 0, "najwiekszy_zapas": "Brak"}
        
    razem_sztuk = int(df["liczba"].sum())
    unikalne_pozycje = int(df["nazwa"].nunique())
    
    # Znajdujemy towar o największej liczbie sztuk
    idx_max = df["liczba"].idxmax()
    najwiekszy_zapas = df.loc[idx_max, "nazwa"]
    maks_ilosc = df.loc[idx_max, "liczba"]
    
    return {
        "razem_sztuk": razem_sztuk,
        "unikalne_pozycje": unikalne_pozycje,
        "najwiekszy_zapas": f"{najwiekszy_zapas} ({maks_ilosc} szt.)"
    }
