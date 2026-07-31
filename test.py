# just testing functions here




import requests
import chess.pgn
import io
import math

def fetch_month_games(username, year, month, headers):
    url = f"https://api.chess.com/pub/player/{username}/games/{year}/{month}"
    data = requests.get(url, headers=headers).json()
    return data["games"]

def player_result(game, username):
    if game["white"]["username"] == username:
        return game["white"]["result"]
    elif game["black"]["username"] == username:
        return game["black"]["result"]
    else:
        return "player of interest not played this game/not found"

username = "immiiii6"
year = "2026"
month = "03"
headers = {"User-Agent": "Mozilla/5.0"}

game = fetch_month_games(username, year, month, headers)[0]

# seems to be returning right result - success!
# print(player_result(fetch_month_games(username, year, month, headers)[0], username))
# print(player_result(fetch_month_games(username, year, month, headers)[1], username))
# print(player_result(fetch_month_games(username, year, month, headers)[2], username))
# print(player_result(fetch_month_games(username, year, month, headers)[3], username))
# print(player_result(fetch_month_games(username, year, month, headers)[4], username))




def total_moves(game):
    pgn_string = game["pgn"]
    pgn_io = io.StringIO(pgn_string)
    game = chess.pgn.read_game(pgn_io)
    board = game.board()
    move_counter = 0 
    # this will count all moves played, divide by 2 to get
    # the move count (one move for white and black on each turn)
    # but the last move may just be played by black/white, so using ceil to get
    # the right count
    for move in game.mainline_moves():
        move_counter += 1
    return math.ceil(move_counter/2)

# seems to be returning right result - success!
# print(total_moves(fetch_month_games(username, year, month, headers)[0]))
# print(total_moves(fetch_month_games(username, year, month, headers)[1]))
# print(total_moves(fetch_month_games(username, year, month, headers)[2]))
# print(total_moves(fetch_month_games(username, year, month, headers)[3]))
# print(total_moves(fetch_month_games(username, year, month, headers)[4]))


def endgame_reached(game):
    pgn_string = game["pgn"]
    pgn_io = io.StringIO(pgn_string)
    game = chess.pgn.read_game(pgn_io)
    board = game.board()
    
    move_counter = 0
    for move in game.mainline_moves():
        board.push(move)
        move_counter += 1

        #piece_map creates a dictionary with the keys being 
        # numbers between 0 and 63(for each square on the board)
        # and the values being another dictionary, which then has 
        # the piece type, color etc. as its values
        # so can interate through all the values in the piece_map dict
        # and then for each one, we add 1 if the type is queen
        # if this is 0 then we know there are no queens on the board
        piece_map = board.piece_map()
        num_queens = sum(1 for p in piece_map.values() if p.piece_type == chess.QUEEN)

        if num_queens == 0: 
            return [True, math.ceil(move_counter/2), move_counter]
    return [False, 0, 0]


# seems to be returning right result - success!
# print(endgame_reached(fetch_month_games(username, year, month, headers)[0]))
# print(endgame_reached(fetch_month_games(username, year, month, headers)[1]))
# print(endgame_reached(fetch_month_games(username, year, month, headers)[2]))
# print(endgame_reached(fetch_month_games(username, year, month, headers)[3]))
# print(endgame_reached(fetch_month_games(username, year, month, headers)[4]))


def endgame_reached_eval(game):
    engine_location = "C:/Users/isule/Documents/Code/Python/Training/stockfish/stockfish-windows-x86-64-avx2.exe"
  
    endgame_info = endgame_reached(game)
    if endgame_info[0] == False:
        return None
    else:
        move_endgame_reached = endgame_info[2]
        pgn_string = game["pgn"]
        pgn_io = io.StringIO(pgn_string)
        game = chess.pgn.read_game(pgn_io)
        board = game.board()
        move_counter = 0 
        for move in game.mainline_moves():
            board.push(move)
            move_counter += 1
            if move_counter == move_endgame_reached:
                #evaluate position
                engine = chess.engine.SimpleEngine.popen_uci(engine_location)
                score = engine.analyse(board, chess.engine.Limit(time=0.1))["score"]

                #getting the score eval from white's point of view

                if score.is_mate():
                    return score.white().mate()  # mate in N (negative for black winning)
                else:
                    return score.white().score()  # centipawns (negative for black winning)
              
              
# seems to be returning right result - success!
# print(endgame_reached_eval(fetch_month_games(username, year, month, headers)[0]))
# print(endgame_reached_eval(fetch_month_games(username, year, month, headers)[1]))
# print(endgame_reached_eval(fetch_month_games(username, year, month, headers)[2]))
# print(endgame_reached_eval(fetch_month_games(username, year, month, headers)[3]))
# print(endgame_reached_eval(fetch_month_games(username, year, month, headers)[4]))