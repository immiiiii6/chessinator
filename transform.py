import chess.pgn
import io
import math


#function to determine if player of interest (myself for this
#project won the game, to populate results
def player_result(game, username):
    if game["white"]["username"] == username:
        return game["white"]["result"]
    elif game["black"]["username"] == username:
        return game["black"]["result"]
    else:
        return "player of interest not played this game/not found"
    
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

# function to determine if both queens went off the board at 
# some point in the game, this is what I'm using to define endgame
# to keep it simple,also returns the move where this happened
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

#helper function to determine if player of interest is playing as black or white
def player_color(game, username):
        if game["white"]["username"] == username:
            return "WHITE"
        elif game["black"]["username"] == username:
            return "BLACK"
        else:
            return "ERROR"
        
#handle missing accuracies - accuracy only shows for games
# where you've used the game review feature on the site, but only free
# for one use per day (unless you have premium)

def handle_accuracy(game, player_colour):
    try:
        return game["accuracies"][player_colour]
    except:
        return None

# evalution of position when endgame reached
def endgame_reached_eval(game, engine):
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
                score = engine.analyse(board, chess.engine.Limit(time=0.1))["score"]

                #getting the score eval from white's point of view

                if score.is_mate():
                    return score.white().mate()  # mate in N (negative for black winning)
                else:
                    return score.white().score()  # centipawns (negative for black winning)
              


# given an input of all the games,
def extract_fact_game(games, username, engine):
    rows = []
    counter = 0
    for game in games:
        row = {
            "game_id": game["url"],
            "white_player":game["white"]["username"] ,
            "white_rating": game["white"]["rating"],
            "white_accuracy": handle_accuracy(game, "white"),
            "black_player": game["black"]["username"],
            "black_rating":game["black"]["rating"] ,
            "black_accuracy": handle_accuracy(game, "black"),
            "result": player_result(game, username),
            "total_moves": total_moves(game),
            "time_control": game["time_class"],
            "opening_eco": game["eco"],
            "endgame_reached": endgame_reached(game)[0],
            "move_endgame_reached": endgame_reached(game)[1],
            "move_endgame_reached_eval": endgame_reached_eval(game, engine), 
        }
        rows.append(row)
        counter +=1
        print(f"{counter} games added to dictionary")
    return rows 

def move_classification(eval_before, eval_after, game, username, move_colour):
    player_colour = player_color(game, username)

    if move_colour.lower() == "white":
        eval_change = eval_before - eval_after
    else:
        eval_change = eval_after - eval_before

    eval_change = abs(eval_change)
    #definitions for move classification (grabbed from conpilot)
    # Category  eval_change  Meaning
    # Best	        0	     Engine’s top choice
    # Excellent	    ≤ 20	 Very strong move
    # Good	        ≤ 50	Solid move
    # Inaccuracy	50–100	Slight mistake
    # Mistake	    100–300	Clear mistake
    # Blunder	    > 300	Losing move

    if eval_change == 0:
        category = "Best Move"
    elif 0 < eval_change <= 20:
        category = "Excellent Move"
    elif 20 < eval_change <= 50:
        category = "Good Move"
    elif 50 < eval_change <= 100:
        category = "Inaccuracy"
    elif 100 < eval_change <= 300:
        category = "Clear Mistake"
    elif eval_change > 300:
        category = "Blunder"
    else:
        category = "Error"

    if player_colour.lower() == move_colour.lower():
        return f"Player {category}"
    else:
        return f"Opponent {category}"
    
# helper function to determine if a move is during the endgame
def is_endgame_move(move_count, game):
    # move number where endgame was reached (this one increments for
    #each move made by both white AND black)
    # but only if care about this if an endgame was reached
    endgame_info = endgame_reached(game)
    if endgame_info[0] == False:
        return False
    else:
        if move_count > endgame_info[2]:
            return True
        else:
            return False
# function to get the evaluation of the best move from stockfish rather than
# move that was actually played
def best_move_evaluation(board, engine):
    # get best move
    info = engine.analyse(board, chess.engine.Limit(depth=15))
    best_move = info["pv"][0]
    # push the move onto the board
    board.push(best_move)
    # evaluation after pushing best move
    score = engine.analyse(board, chess.engine.Limit(time=0.1))["score"]
    if score.is_mate():
        mate = score.white().mate()  # mate in N (negative for black winning)
        cp = 100000 - abs(mate)
        if mate > 0:
            eval = cp
        else:
            eval = cp * -1
    else:
        eval = score.white().score()  # centipawns (negative for black winning)
    # undo the move that was made on the board
    board.pop()
    return eval

# function to calculate the accuracy of a move

def extract_fact_moves(games, username, engine):
    rows = []
    counter = 0
    game_counter = 0
    for game in games:
        game_counter += 1
        if game_counter > 2:
            break
        pgn_string = game["pgn"]
        pgn_io = io.StringIO(pgn_string)
        game_parsed = chess.pgn.read_game(pgn_io)
        board = game_parsed.board()
        move_counter = 0
        for move in game_parsed.mainline_moves():
            move_number = board.fullmove_number
            if board.turn == chess.WHITE:
                move_colour = "white"
            else:
                move_colour = "black"
            
            # evaluate best move from stockfish (for calculating accuracy later)
            best_move_eval = best_move_evaluation(board, engine)

            #evaluate position before move has been made
            score_before = engine.analyse(board, chess.engine.Limit(time=0.1))["score"]
            if score_before.is_mate():
                mate = score_before.white().mate()  # mate in N (negative for black winning)
                cp = 100000 - abs(mate)
                if mate > 0:
                    eval_before = cp
                else:
                    eval_before = cp * -1
            else:
                eval_before = score_before.white().score()  # centipawns (negative for black winning)

            board.push(move)
            move_counter += 1

            # evaluate position after move has been made
            score_after = engine.analyse(board, chess.engine.Limit(time=0.1))["score"]
     
            if score_after.is_mate():
                mate = score_after.white().mate() # mate in N (negative for black winning)
                cp = 100000 - abs(mate)
                if mate > 0:
                    eval_after = cp
                else:
                    eval_after = cp * -1
            else:
                eval_after = score_after.white().score()  # centipawns (negative for black winning)
            row = {
                "game_id": game["url"],
                "move_number": move_number, # increments only after black's move
                "move_colour": move_colour,
                "eval_before": eval_before,
                "eval_after": eval_after,
                "eval_bestmove": best_move_eval,
                "eval_change": abs(eval_after - eval_before),
                "move_classification": move_classification(eval_before, eval_after, game, username, move_colour) ,
                "is_endgame_move": is_endgame_move(move_counter, game),
                "is_opening_move": True if move_counter <= 12 else False,
                "is_middlegame_move": True if move_counter > 12 and not is_endgame_move(move_counter, game) else False,
            }
            rows.append(row)
            counter +=1
            print(f"{counter} moves added to dictionary, we're on game {game_counter}")
    engine.quit()
    return rows 