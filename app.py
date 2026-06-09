import streamlit as st
import pandas as pd
from pipeline import fetch_stores, get_game_deals

st.set_page_config(
    page_title="GameDeal Analytics",
    layout="wide",
    initial_sidebar_state="expanded"
)

@st.cache_data(ttl=86400)
def load_stores_directory():
    return fetch_stores()

stores_mapping = load_stores_directory()
st.sidebar.header("Configuration & Filtres")
st.sidebar.markdown("Ajustez les paramètres pour affiner votre recherche.")

max_price = st.sidebar.slider("Prix maximum ($)", 0.0, 100.0, 60.0, step=1.0)
min_discount = st.sidebar.slider("Réduction minimale (%)", 0, 100, 0, step=5)
min_meta = st.sidebar.slider("Score Metacritic minimal", 0, 100, 0, step=5)

st.title("🎮 GameDeal Analytics")
st.markdown("### L'outil d'aide à la décision pour les gamers et analystes.")

game_title = st.text_input("Entrez le nom d'un jeu vidéo :", placeholder="Ex: Batman, Cyberpunk, Witcher...")

if game_title:
    with st.spinner(f"Exécution du pipeline de données pour '{game_title}'..."):
        df_cleaned = get_game_deals(game_title, stores_mapping)
        
        if df_cleaned is None:
            st.error("Erreur de communication avec l'API CheapShark.")
        elif df_cleaned.empty:
            st.warning(f"⚠️ Aucun résultat trouvé pour '{game_title}'.")
        else:
            df_filtered = df_cleaned[
                (df_cleaned['Prix Promo ($)'] <= max_price) &
                (df_cleaned['Réduction (%)'] >= min_discount) &
                (df_cleaned['Score Metacritic'] >= min_meta)
            ]
            
            if df_filtered.empty:
                st.info("Aucune offre ne correspond aux filtres de votre barre latérale.")
            else:
                best_deal = df_filtered.iloc[0]
                max_savings = df_filtered['Réduction (%)'].max()
                avg_promo = df_filtered['Prix Promo ($)'].mean()
                
                col1, col2, col3 = st.columns(3)
                with col1:
                    st.metric(label="Meilleur Prix", value=f"{best_deal['Prix Promo ($)']:.2f} $", delta=f"Chez {best_deal['Store']}")
                with col2:
                    st.metric(label="Réduction Max", value=f"{max_savings}%", delta="Économie max")
                with col3:
                    st.metric(label="Prix Moyen", value=f"{avg_promo:.2f} $", delta=f"Sur {len(df_filtered)} offres")
                
                st.markdown("---")
                
                st.dataframe(
                    df_filtered.style.format({
                        'Prix Promo ($)': '{:.2f} $',
                        'Prix Normal ($)': '{:.2f} $',
                        'Réduction (%)': '{:.1f} %',
                        'Note du Deal': '{:.1f}'
                    }),
                    use_container_width=True,
                    hide_index=True
                )
                
                csv_data = df_filtered.to_csv(index=False).encode('utf-8')
                st.download_button(
                    label="Exporter ces données en CSV",
                    data=csv_data,
                    file_name=f"gamedeal_{game_title.lower().replace(' ', '_')}.csv",
                    mime="text/csv",
                )