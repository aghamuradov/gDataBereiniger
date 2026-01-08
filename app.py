import streamlit as st
import pandas as pd
import io

# Konfiguration der Seite
st.set_page_config(page_title="Data Cleaner", page_icon="🧹", layout="wide")

st.title("🧹 Data Cleaner & Analyzer")
st.markdown("""
Lade deine CSV- oder Excel-Datei hoch, um sie zu analysieren und zu bereinigen.
""")

# Funktion zum Laden der Daten
@st.cache_data
def load_data(file):
    try:
        if file.name.endswith('.csv'):
            return pd.read_csv(file)
        elif file.name.endswith('.xlsx'):
            return pd.read_excel(file)
    except Exception as e:
        st.error(f"Fehler beim Laden der Datei: {e}")
        return None

# Datei-Upload
uploaded_file = st.file_uploader("Datei hochladen (CSV oder Excel)", type=['csv', 'xlsx'])

if uploaded_file is not None:
    # Daten laden
    df = load_data(uploaded_file)
    
    if df is not None:
        st.subheader("📊 Daten-Übersicht")
        col1, col2, col3 = st.columns(3)
        col1.metric("Zeilen", df.shape[0])
        col2.metric("Spalten", df.shape[1])
        col3.metric("Fehlende Werte", df.isna().sum().sum())

        with st.expander("Rohdaten anzeigen", expanded=True):
            st.dataframe(df.head(100))

        with st.expander("Statistische Analyse"):
            st.write(df.describe())
            
        st.divider()

        # --- Datenbereinigung ---
        st.subheader("🛠️ Datenbereinigung")
        
        # Kopie für Bearbeitung
        df_cleaned = df.copy()

        # 1. Spalten auswählen
        st.write("**1. Spalten auswählen**")
        all_columns = df.columns.tolist()
        selected_columns = st.multiselect("Wähle Spalten, die behalten werden sollen", all_columns, default=all_columns)
        
        if selected_columns:
            df_cleaned = df_cleaned[selected_columns]
        else:
            st.warning("Bitte mindestens eine Spalte auswählen.")

        # 2. Duplikate
        st.write("**2. Duplikate**")
        if st.checkbox("Duplikate entfernen"):
            initial_rows = len(df_cleaned)
            df_cleaned = df_cleaned.drop_duplicates()
            removed_rows = initial_rows - len(df_cleaned)
            st.success(f"{removed_rows} Duplikate entfernt.")

        # 3. Fehlende Werte
        st.write("**3. Fehlende Werte (NaNs) behandeln**")
        nan_option = st.radio(
            "Wie sollen fehlende Werte behandelt werden?",
            ("Keine Änderung", "Zeilen löschen", "Mit 0 auffüllen", "Mit Mittelwert auffüllen (nur numerisch)")
        )

        if nan_option == "Zeilen löschen":
            df_cleaned = df_cleaned.dropna()
            st.info("Zeilen mit fehlenden Werten wurden entfernt.")
        elif nan_option == "Mit 0 auffüllen":
            df_cleaned = df_cleaned.fillna(0)
            st.info("Fehlende Werte wurden mit 0 aufgefüllt.")
        elif nan_option == "Mit Mittelwert auffüllen (nur numerisch)":
            numeric_cols = df_cleaned.select_dtypes(include=['number']).columns
            df_cleaned[numeric_cols] = df_cleaned[numeric_cols].fillna(df_cleaned[numeric_cols].mean())
            st.info("Numerische fehlende Werte wurden mit dem Mittelwert aufgefüllt.")

        # --- Ergebnis & Download ---
        st.divider()
        st.subheader("📥 Ergebnis & Download")
        
        st.write("Vorschau der bereinigten Daten:")
        st.dataframe(df_cleaned.head())
        st.write(f"Finale Größe: {df_cleaned.shape[0]} Zeilen, {df_cleaned.shape[1]} Spalten")

        col_d1, col_d2 = st.columns(2)
        
        # CSV Download
        csv = df_cleaned.to_csv(index=False).encode('utf-8')
        col_d1.download_button(
            label="Als CSV herunterladen",
            data=csv,
            file_name=f"cleaned_{uploaded_file.name.split('.')[0]}.csv",
            mime="text/csv",
        )

        # Excel Download
        buffer = io.BytesIO()
        with pd.ExcelWriter(buffer, engine='openpyxl') as writer:
            df_cleaned.to_excel(writer, index=False, sheet_name='Sheet1')
        
        col_d2.download_button(
            label="Als Excel herunterladen",
            data=buffer.getvalue(),
            file_name=f"cleaned_{uploaded_file.name.split('.')[0]}.xlsx",
            mime="application/vnd.openxmlformats-officedocument.spreadsheetml.sheet",
        )
