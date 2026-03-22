TEAMS_MAPPING = {
    "Athletic Club":                "Ath Bilbao",
    "FC Barcelona":                 "Barcelona",
    "RCD Espanyol de Barcelona":    "Espanol",
    "Sevilla FC":                   "Sevilla",
    "RC Celta de Vigo":             "Celta",
    "Real Madrid CF":               "Real Madrid",
    "CA Osasuna":                   "Osasuna",
    "Villarreal CF":                "Villarreal",
    "Real Betis Balompié":          "Betis",
    "Rayo Vallecano de Madrid":     "Vallecano",
    "RCD Mallorca":                 "Mallorca",
    "Getafe CF":                    "Getafe",
    "Valencia CF":                  "Valencia",
    "Deportivo Alavés":             "Alaves",
    "Club Atlético de Madrid":      "Ath Madrid",
    "Girona FC":                    "Girona",
    "Real Sociedad de Fútbol":      "Sociedad",
    "Elche CF":                     "Elche",
    "Levante UD":                   "Levante",
    "Real Oviedo":                  None,  # pas dans le CSV
}

def convert_team_name(api_name):
    """Convertit un nom d'équipe API vers le nom du CSV."""
    return TEAMS_MAPPING.get(api_name, None)