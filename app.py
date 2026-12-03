import sys
from flask import Flask, render_template, request, redirect, url_for, session, flash
try:
    from game_engine import GameEngine, PuzzleType, GameState, BASE_LEVEL_SCORES
except ImportError as e:
    print(f"CRITICAL ERROR: Failed to import required modules: {e}")
    
    BASE_LEVEL_SCORES = [50, 75, 100, 125, 150] 
    sys.exit(1)
import time
import os

app = Flask(__name__)
app.secret_key = os.environ.get("SECRET_KEY") or os.urandom(24)


def get_engine_from_session() -> GameEngine: 
    engine = GameEngine()
    if 'game_state' in session:
        engine.state = GameState.from_dict(session['game_state'])
    return engine

def save_engine_to_session(engine: GameEngine): 
    session['game_state'] = engine.state.to_dict()
    session.modified = True

def get_levels_data_for_mode(mode_name_str: str) -> list: 
    levels_list = []
    temp_engine = GameEngine()
    difficulty_order = {"Easy": 1, "Medium": 2, "Hard": 3, "Very Hard": 4, "Expert": 5}

    try:
        mode_enum = PuzzleType(mode_name_str)
        temp_engine.start_new_game(mode_enum) 

        temp_level_data = []
        
        if not temp_engine.state.puzzles: 
             temp_engine.state.initialize_for_mode(mode_enum)


        for level_num, puzzle_entry_wrapper in temp_engine.state.puzzles.items():
            puzzle_data = puzzle_entry_wrapper.get("data", {})
            difficulty_name = puzzle_data.get("difficulty_tag_for_display", f"Level {level_num}")
            temp_level_data.append({
                "id": level_num, 
                "display_name": difficulty_name,
                "difficulty_tag": difficulty_name, 
                "sort_key": difficulty_order.get(difficulty_name.split(" ")[0], 99) 
            })
        
        
        temp_level_data.sort(key=lambda x: x["id"]) 
        levels_list = temp_level_data 

    except ValueError:
        pass 
    except Exception as e:
        print(f"Error in get_levels_data_for_mode for {mode_name_str}: {e}") 
    return levels_list



@app.route('/')
def welcome_page(): 
    session.clear()
    return render_template('WelcomePage.html')

@app.route('/puzzle-menu')
def puzzle_menu_page(): 
    return render_template('puzzle-menu.html')

@app.route('/puzzle/<string:mode_name_str>')
def puzzle_type_page(mode_name_str: str): 
    engine = get_engine_from_session()
    mode_display_names = {
        "encryption": "Cipher Locks",
        "steganography": "Hidden Clues",
        "network": "Security Grid"
    }
    mode_display_name = mode_display_names.get(mode_name_str, "Unknown System")
    fully_completed_modes_list = session.get('fully_completed_modes', [])


    try:
        current_mode_enum = PuzzleType(mode_name_str)
    except ValueError:
        flash(f"Unknown system: '{mode_name_str}'.", "error"); return redirect(url_for('puzzle_menu_page'))

    start_level_str = request.args.get('start_level')
    active_puzzle_info = None

    if start_level_str: 
        if engine.state.current_mode != current_mode_enum or not engine.state.puzzles or not engine.state.mode_max_level:
            engine.start_new_game(current_mode_enum)
            session['mode_start_time'] = time.time()
            
        

        if not engine.state.puzzles or not engine.state.mode_max_level: 
            engine.state.initialize_for_mode(current_mode_enum) 


        try:
            level_to_start = int(start_level_str)
            
            highest_playable_level = 1
            
            if engine.state.current_mode == current_mode_enum and mode_name_str not in fully_completed_modes_list:
                 highest_playable_level = len(engine.state.completed_levels) + 1
            elif mode_name_str in fully_completed_modes_list: 
                 highest_playable_level = engine.state.mode_max_level if engine.state.mode_max_level > 0 else 99 


            if not (1 <= level_to_start <= engine.state.mode_max_level and level_to_start <= highest_playable_level):
                flash(f"Lock {level_to_start} is currently inaccessible. Complete previous locks first or ensure the entire grid is not bypassed.", "warning")

                engine.state.current_mode = current_mode_enum 
                active_puzzle_info = None 
            else: 
                engine.state.current_level = level_to_start
                active_puzzle_info = engine.get_current_puzzle_info()
                if not active_puzzle_info:
                     flash(f"Error loading data for lock {level_to_start}. Try again.", "warning")
                     engine.state.current_mode = current_mode_enum 
                     active_puzzle_info = None
        except ValueError:
            flash("Invalid lock identifier.", "error")
            engine.state.current_mode = current_mode_enum
            active_puzzle_info = None
        
        save_engine_to_session(engine)

    elif engine.state.current_mode == current_mode_enum and engine.state.get_current_puzzle():
        if engine.state.is_mode_complete():
            save_engine_to_session(engine) 
            return redirect(url_for('end_game_page'))
        active_puzzle_info = engine.get_current_puzzle_info()
    else: 
        if engine.state.current_mode != current_mode_enum:
            engine.start_new_game(current_mode_enum) 
            session['mode_start_time'] = time.time() 
            save_engine_to_session(engine)


    template_name = f"{mode_name_str}.html"

    if active_puzzle_info:
        
        return render_template(template_name,
                               mode_display_name=mode_display_name,
                               current_mode_name=mode_name_str,
                               puzzle=active_puzzle_info,
                               game_state=engine.state.to_dict(),
                               fully_completed_modes=fully_completed_modes_list)
    else: 
        levels_data = get_levels_data_for_mode(mode_name_str)
        current_game_state_for_template = engine.state.to_dict()
        if engine.state.current_mode != current_mode_enum:
            temp_engine_for_display = GameEngine()
            temp_engine_for_display.start_new_game(current_mode_enum)
            current_game_state_for_template = temp_engine_for_display.state.to_dict()


        return render_template(template_name,
                               mode_display_name=mode_display_name,
                               current_mode_name=mode_name_str,
                               levels_data=levels_data,
                               puzzle=None,
                               game_state=current_game_state_for_template,
                               fully_completed_modes=fully_completed_modes_list)


@app.route('/submit_answer/<string:mode_name_str>', methods=['POST'])
def submit_answer_page(mode_name_str: str): 
    engine = get_engine_from_session()
    if not engine.state.current_mode or engine.state.current_mode.value != mode_name_str:
        flash("Data corrupted or mode mismatch. Restart sequence.", "error"); return redirect(url_for('puzzle_type_page', mode_name_str=mode_name_str))

    user_answer = request.form.get('answer') if engine.state.current_mode != PuzzleType.NETWORK else request.form.get('network_choice')
    if user_answer is None:
        flash("No input detected.", "warning"); return redirect(url_for('puzzle_type_page', mode_name_str=mode_name_str, start_level=engine.state.current_level))

    if engine.submit_answer(user_answer):
        flash("ACCESS GRANTED: Security Layer Bypassed.", "success")
        
        if engine.state.is_mode_complete():
            save_engine_to_session(engine)
            return redirect(url_for('end_game_page'))
        engine.state.advance_level()
    else:
        flash("ACCESS DENIED: Incorrect Sequence. Lockdown Protocols Holding.", "danger")

    save_engine_to_session(engine)
    return redirect(url_for('puzzle_type_page', mode_name_str=mode_name_str, start_level=engine.state.current_level))


@app.route('/hint/<string:mode_name_str>')
def hint_page(mode_name_str: str): 
    engine = get_engine_from_session()
    if not engine.state.current_mode or engine.state.current_mode.value != mode_name_str:
        flash("System Error. Cannot get hint due to mode mismatch.", "error"); 
        redirect_url = url_for('puzzle_menu_page')
        if engine.state.current_mode:
            redirect_url = url_for('puzzle_type_page', mode_name_str=engine.state.current_mode.value)
        elif mode_name_str: 
             redirect_url = url_for('puzzle_type_page', mode_name_str=mode_name_str)
        return redirect(redirect_url)


    hint_text = engine.get_hint()
    flash(f"{hint_text}", "info")
    save_engine_to_session(engine)
    return redirect(url_for('puzzle_type_page', mode_name_str=mode_name_str, start_level=engine.state.current_level))


@app.route('/force-end-game')
def force_end_game_page(): 
    engine = get_engine_from_session()
    if not engine.state.current_mode:
        flash("No active escape to abort.", "warning")
        return redirect(url_for('puzzle_menu_page'))

    mode_name_display = engine.state.current_mode.value.capitalize()
    current_score = engine.state.score
    hints_used = engine.state.hints_used
    mode_max_level = engine.state.mode_max_level
    if mode_max_level == 0: 
        temp_engine = GameEngine()
        try:
            temp_engine.start_new_game(engine.state.current_mode) 
            mode_max_level = temp_engine.state.mode_max_level
        except (ValueError, KeyError): mode_max_level = 3 

    start_time = session.get('mode_start_time', time.time())
    time_taken_seconds = time.time() - start_time
    minutes, seconds = divmod(int(max(0, time_taken_seconds)), 60)
    time_taken_str = f"{minutes}m {seconds}s (Aborted)"
    
    max_score_possible_for_mode = sum(BASE_LEVEL_SCORES[:mode_max_level]) if mode_max_level > 0 else sum(BASE_LEVEL_SCORES[:3])


    session.pop('game_state', None)
    session.pop('mode_start_time', None)
    

    return render_template('End.html',
                           mode_name=mode_name_display,
                           final_score=current_score,
                           hints_used=hints_used,
                           time_taken_str=time_taken_str,
                           puzzle={"mode_max_level": mode_max_level}, 
                           max_score_possible=max_score_possible_for_mode,
                           time_bonus_penalty=0) 


@app.route('/end-game')
def end_game_page(): 
    engine = get_engine_from_session()
    if not engine.state.current_mode or not engine.state.is_mode_complete():
         if engine.state.current_mode:
             flash("Status unclear or mode not complete. Return to routes.", "warning")
             return redirect(url_for('puzzle_type_page', mode_name_str=engine.state.current_mode.value))
         else:
            flash("No escape completed.", "warning"); return redirect(url_for('puzzle_menu_page'))

    start_time = session.get('mode_start_time', time.time())
    time_taken_seconds = time.time() - start_time
    minutes, seconds = divmod(int(max(0, time_taken_seconds)), 60)
    time_taken_str = f"{minutes}m {seconds}s"

    final_score_before_time_adj = engine.state.score 
    time_bonus_penalty = 0
    if time_taken_seconds <= 10 * 60:  
        time_bonus_penalty = 200
    elif time_taken_seconds > 20 * 60: 
        time_bonus_penalty = -100
    
    
    final_score_after_time_adj = final_score_before_time_adj + time_bonus_penalty

    mode_name_value = engine.state.current_mode.value
    mode_name_display = mode_name_value.capitalize()
    hints_used = engine.state.hints_used
    mode_max_level = engine.state.mode_max_level
    
    max_score_possible_for_mode = sum(BASE_LEVEL_SCORES[:mode_max_level]) if mode_max_level > 0 else sum(BASE_LEVEL_SCORES[:3])

    
    fully_completed_modes_list = session.get('fully_completed_modes', [])
    if mode_name_value not in fully_completed_modes_list:
        fully_completed_modes_list.append(mode_name_value)
    session['fully_completed_modes'] = fully_completed_modes_list
    
    session.pop('game_state', None) 
    session.pop('mode_start_time', None)

    return render_template('End.html',
                           mode_name=mode_name_display,
                           final_score=final_score_after_time_adj,
                           hints_used=hints_used,
                           time_taken_str=time_taken_str,
                           puzzle={"mode_max_level": mode_max_level}, 
                           max_score_possible=max_score_possible_for_mode,
                           time_bonus_penalty=time_bonus_penalty)

if __name__ == '__main__':
    app.run(
        debug=os.environ.get('FLASK_DEBUG', '0').lower() in ('1', 'true', 'yes'),
        host=os.environ.get('HOST', '127.0.0.1'),
        port=int(os.environ.get('PORT', 5000)),
    )