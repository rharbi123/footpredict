import requests
import os
from dotenv import load_dotenv
import mysql.connector
from datetime import datetime

# Charger les variables d'environnement
load_dotenv()

API_KEY = os.getenv('API_FOOTBALL_KEY')
DB_HOST = os.getenv('DB_HOST')
DB_PORT = int(os.getenv('DB_PORT'))
DB_USER = os.getenv('DB_USER')
DB_PASSWORD = os.getenv('DB_PASSWORD')
DB_NAME = os.getenv('DB_NAME')


def get_upcoming_matches():
    """Récupère les prochains matchs de La Liga via football-data.org"""

    url = "https://api.football-data.org/v4/competitions/PD/matches"

    headers = {
        'X-Auth-Token': API_KEY
    }

    params = {
        'status': 'SCHEDULED'
    }

    try:
        print("🔍 Test API KEY :", API_KEY)

        response = requests.get(url, headers=headers, params=params)
        data = response.json()

        print(f"Statut API : {response.status_code}")

        if response.status_code != 200:
            print("❌ Erreur API :", data)
            return []

        matches = []
        for match in data.get('matches', [])[:10]:
            date_iso = match['utcDate']
            date_mysql = datetime.strptime(date_iso, "%Y-%m-%dT%H:%M:%SZ")

            matches.append({
                'fixture_id': match['id'],
                'date': date_mysql,
                'home_team': match['homeTeam']['name'],
                'away_team': match['awayTeam']['name'],
                'home_crest': match['homeTeam']['crest'],
                'away_crest': match['awayTeam']['crest'],
                'status': match['status']
            })

        print(f"✅ {len(matches)} matchs trouvés")
        return matches

    except Exception as e:
        print(f"❌ Erreur API : {e}")
        return []


def save_fixtures_to_db(matches):
    """Sauvegarde les matchs dans MySQL"""

    try:
        conn = mysql.connector.connect(
            host=DB_HOST,
            port=DB_PORT,
            user=DB_USER,
            password=DB_PASSWORD,
            database=DB_NAME
        )
        cursor = conn.cursor()

        cursor.execute("""
            CREATE TABLE IF NOT EXISTS fixtures (
                fixture_id INT PRIMARY KEY,
                date DATETIME,
                home_team VARCHAR(100),
                away_team VARCHAR(100),
                home_crest VARCHAR(255),
                away_crest VARCHAR(255),
                status VARCHAR(20)
            )
        """)

        cursor.execute("DELETE FROM fixtures")

        for match in matches:
            cursor.execute("""
                INSERT INTO fixtures (fixture_id, date, home_team, away_team, home_crest, away_crest, status)
                VALUES (%s, %s, %s, %s, %s, %s, %s)
            """, (
                match['fixture_id'],
                match['date'],
                match['home_team'],
                match['away_team'],
                match['home_crest'],
                match['away_crest'],
                match['status']
            ))

        conn.commit()
        print(f"✅ {len(matches)} matchs sauvegardés dans MySQL")

        cursor.close()
        conn.close()

    except Exception as e:
        print(f"❌ Erreur MySQL : {e}")


if __name__ == "__main__":
    print("🔄 Récupération des matchs La Liga...")

    matches = get_upcoming_matches()

    if matches:
        print("\n📅 Matchs :")
        for m in matches:
            print(f"  - {m['home_team']} vs {m['away_team']} ({m['date']})")

        print("\n💾 Sauvegarde...")
        save_fixtures_to_db(matches)
    else:
        print("❌ Aucun match récupéré")