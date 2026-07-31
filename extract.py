import requests

#function for extracting the data

def fetch_month_games(username, year, month, headers):
    url = f"https://api.chess.com/pub/player/{username}/games/{year}/{month}"
    data = requests.get(url, headers=headers).json()
    return data["games"]


# example test
# below returns a list of games, access one game at a time by indexing into this
# in below example used 0 to get the first game and all its data

# print(fetch_month_games("immiiii6", "2026", "03",headers={"User-Agent": "Mozilla/5.0"})[2])