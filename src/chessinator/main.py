import extract
import transform
import load
import chess.pgn
import duckdb

# create single instance of engine to re-use throughout
# avoids killing and restarting it which can cause issues 
# when trying to process a batch of games
engine = chess.engine.SimpleEngine.popen_uci("C:/Users/isule/Documents/Code/Python/Training/stockfish/stockfish-windows-x86-64-avx2.exe")
engine.configure({"Threads": 1, "Hash": 128})

#userinfo and month you want to use for collection of data
username = "immiiii6"
year = "2026"
month = "03"
# header used to ensure json is returned and not html (funky quirk from requests)
headers = {"User-Agent": "Mozilla/5.0"}


# extracts games from the month of interest for the user of interest
games = extract.fetch_month_games(username, year, month, headers)

#transforms games data into list of dictionaries with metrics, to get game data
# game_table_dict = transform.extract_fact_game(games,username, engine)
# transforms games data, but this one is a dict for every move, to get move data
move_table_dict = transform.extract_fact_moves(games,username, engine)

# loads data into duckdb database
con = duckdb.connect(r"C:\Users\isule\Documents\Code\Python\Training\de\duckdb_chess\chess.db")
# load.load_df_to_duckdb(game_table_dict, "fact_games", con)
load.load_df_to_duckdb(move_table_dict, "fact_moves", con)

con.close()


