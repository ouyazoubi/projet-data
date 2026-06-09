import requests
import pandas as pd

def fetch_stores():
    """
    Récupère la liste des magasins depuis l'API CheapShark pour mapper les storeID avec de vrais noms.
    """
    url = "https://www.cheapshark.com/api/1.0/stores"
    try:
        response = requests.get(url)
        if response.status_code == 200:
            stores_data = response.json()
            return {store['storeID']: store['storeName'] for store in stores_data}
    except Exception as e:
        print(f"Erreur lors de la récupération des magasins : {e}")
    return {}

def get_game_deals(title: str, stores_mapping: dict):
    """
    Interroge l'API, extrait les données, les nettoie et applique les transformations.
    """
    if not title.strip():
        return pd.DataFrame()
        
    url = f"https://www.cheapshark.com/api/1.0/deals?title={title}&exact=0"
    try:
        response = requests.get(url)
        if response.status_code != 200:
            return None
            
        data = response.json()
        if not data:
            return pd.DataFrame()
            
        # Étape 2 : Extraction vers un DataFrame Pandas
        df = pd.DataFrame(data)
        
        columns_to_keep = ['title', 'storeID', 'salePrice', 'normalPrice', 'savings', 'dealRating', 'metacriticScore']
        columns_to_keep = [col for col in columns_to_keep if col in df.columns]
        df = df[columns_to_keep]
        
        # Étape 3 : Nettoyage et conversion des types de données (String -> Float)
        df['salePrice'] = pd.to_numeric(df['salePrice'], errors='coerce')
        df['normalPrice'] = pd.to_numeric(df['normalPrice'], errors='coerce')
        df['savings'] = pd.to_numeric(df['savings'], errors='coerce').round(1)
        df['dealRating'] = pd.to_numeric(df['dealRating'], errors='coerce')
        
        if 'metacriticScore' in df.columns:
            df['metacriticScore'] = pd.to_numeric(df['metacriticScore'], errors='coerce').fillna(0).astype(int)
            
        # Transformation enrichie : Remplacement de l'ID par le nom du magasin
        if stores_mapping:
            df['Store'] = df['storeID'].map(stores_mapping).fillna(f"Magasin {df['storeID']}")
        else:
            df['Store'] = df['storeID']
            
        # Renommage des colonnes pour l'affichage
        df = df.rename(columns={
            'title': 'Nom du Jeu',
            'salePrice': 'Prix Promo ($)',
            'normalPrice': 'Prix Normal ($)',
            'savings': 'Réduction (%)',
            'dealRating': 'Note du Deal',
            'metacriticScore': 'Score Metacritic'
        })
        
        final_cols = ['Nom du Jeu', 'Store', 'Prix Promo ($)', 'Prix Normal ($)', 'Réduction (%)', 'Note du Deal', 'Score Metacritic']
        final_cols = [col for col in final_cols if col in df.columns]
        
        return df[final_cols].sort_values(by='Prix Promo ($)').reset_index(drop=True)
        
    except Exception as e:
        print(f"Erreur lors du traitement du pipeline : {e}")
        return None