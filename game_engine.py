import json
from enum import Enum
from typing import Dict, Any, Optional, List

try:
    from encryption import levels as encryption_data
    from network import levels as network_data, matches_all_rules
    from stegon import level_1_first_letters, level_2_punctuation, level_3_image_lsb
except ImportError: 
    print("CRITICAL ERROR: Could not import core puzzle modules. Escape impossible.")
    encryption_data = {}
    network_data = {}
    def matches_all_rules(*args): return False
    def level_1_first_letters(): pass
    def level_2_punctuation(): pass
    def level_3_image_lsb(): pass


BASE_LEVEL_SCORES = [50, 75, 100, 125, 150]
HINT_PENALTY = 50

class PuzzleType(Enum): 
    ENCRYPTION = "encryption"
    NETWORK = "network"
    STEGANOGRAPHY = "steganography"

class GameState: 
    def __init__(self): 
        self.current_mode: Optional[PuzzleType] = None
        self.current_level: int = 1
        self.mode_max_level: int = 0
        self.score: int = 0
        self.completed_levels: set[int] = set() 
        self.hints_used: int = 0
        self.puzzles: Dict[int, Dict[str, Any]] = {} 

    def initialize_for_mode(self, mode: PuzzleType): 
        self.current_mode = mode
        self.puzzles = self._load_puzzles_for_mode(mode) 
        self.mode_max_level = len(self.puzzles) if self.puzzles else 0 
        self.current_level = 1
        self.score = 0
        self.completed_levels = set()
        self.hints_used = 0

    def _load_puzzles_for_mode(self, mode: PuzzleType) -> Dict[int, Dict[str, Any]]: 
        loaded_puzzles: Dict[int, Dict[str, Any]] = {}
        mode_level_counter = 1 

        difficulty_map_sequential = {1: "Easy", 2: "Medium", 3: "Hard", 4: "Very Hard", 5: "Expert"}

        if mode == PuzzleType.ENCRYPTION:
            
            sorted_level_keys = sorted(encryption_data.keys(), key=lambda k: int(k)) 
            for level_key in sorted_level_keys: 
                if level_key in encryption_data:
                    loaded_puzzles[mode_level_counter] = {
                        "type": PuzzleType.ENCRYPTION,
                        "data": {**encryption_data[level_key], "difficulty_tag_for_display": difficulty_map_sequential.get(mode_level_counter, f"Level {mode_level_counter}")},
                        "original_level_id": f"enc_lock_{level_key}", 
                        "completed": False
                    }
                    mode_level_counter += 1
        elif mode == PuzzleType.NETWORK:
            sorted_level_keys = sorted(network_data.keys(), key=lambda k: int(k))
            for level_key in sorted_level_keys: 
                if level_key in network_data:
                    loaded_puzzles[mode_level_counter] = {
                        "type": PuzzleType.NETWORK,
                        "data": {**network_data[level_key], "difficulty_tag_for_display": difficulty_map_sequential.get(mode_level_counter, f"Level {mode_level_counter}")},
                        "original_level_id": f"net_grid_{level_key}",
                        "completed": False
                    }
                    mode_level_counter += 1
        elif mode == PuzzleType.STEGANOGRAPHY:
            steg_source_map = { 
                1: {"func": level_1_first_letters, "answer": "SSTEGRET", "id": "steg_artifact_1", "title_override": "Scroll Fragment"},
                2: {"func": level_2_punctuation, "answer": "GSWEDDENSSR", "id": "steg_artifact_2", "title_override": "Datapad Log"},
                3: {"func": level_3_image_lsb, "answer": "OPEN", "id": "steg_artifact_3", "title_override": "Corrupted Image"} 
            }
            
            for i in sorted(steg_source_map.keys()): 
                if i in steg_source_map:
                    loaded_puzzles[mode_level_counter] = {
                        "type": PuzzleType.STEGANOGRAPHY,
                        "data": {**steg_source_map[i], "difficulty_tag_for_display": difficulty_map_sequential.get(mode_level_counter, f"Level {mode_level_counter}")},
                        "original_level_id": steg_source_map[i]["id"], 
                        "completed": False
                    }
                    mode_level_counter += 1
        return loaded_puzzles

    def get_current_puzzle(self) -> Optional[Dict[str, Any]]: 
        if not self.current_mode or not self.puzzles:
            return None
        return self.puzzles.get(self.current_level)

    def check_answer(self, user_input: str) -> bool: 
        puzzle_entry = self.get_current_puzzle()
        if not puzzle_entry: return False
        puzzle_type = puzzle_entry["type"]
        puzzle_data = puzzle_entry["data"]
        if puzzle_type == PuzzleType.ENCRYPTION: 
            correct_answer = puzzle_data.get("answer", "")
            return user_input.strip().replace(" ", "").lower() == correct_answer.replace(" ", "").lower()
        elif puzzle_type == PuzzleType.NETWORK: 
            try:
                choice_idx = int(user_input.strip()) - 1 
                connections = puzzle_data.get("connections", [])
                rules = puzzle_data.get("rules", [])
                if 0 <= choice_idx < len(connections):
                    chosen_conn_str = connections[choice_idx]
                    ip, port_str = chosen_conn_str.split(":")
                    port = int(port_str)
                    return matches_all_rules(ip, port, rules) 
                return False
            except (ValueError, IndexError): return False
        elif puzzle_type == PuzzleType.STEGANOGRAPHY: 
            correct_answer = puzzle_data.get("answer", "")
            return user_input.strip().upper() == correct_answer.upper()
        return False

    def advance_level(self) -> bool: 
        if self.current_level < self.mode_max_level:
            self.current_level += 1
            return True
        return False

    def complete_current_level(self): 
        if self.current_level not in self.completed_levels:
            self.completed_levels.add(self.current_level)
            
            score_to_add = 100 
           
            if 0 <= self.current_level - 1 < len(BASE_LEVEL_SCORES):
                score_to_add = BASE_LEVEL_SCORES[self.current_level - 1]
            self.score += score_to_add
            
            if self.current_level in self.puzzles: 
                 self.puzzles[self.current_level]["completed"] = True

    def get_progress(self) -> float: 
        if self.mode_max_level == 0: return 0.0
        return (len(self.completed_levels) / self.mode_max_level) * 100

    def is_mode_complete(self) -> bool: 
        if not self.current_mode: return False
       
        if self.mode_max_level <= 0: return False 
        return len(self.completed_levels) >= self.mode_max_level


    def to_dict(self) -> Dict[str, Any]: 
        return {
            "current_mode": self.current_mode.value if self.current_mode else None,
            "current_level": self.current_level,
            "mode_max_level": self.mode_max_level,
            "score": self.score,
            "completed_levels": list(self.completed_levels), 
            "hints_used": self.hints_used,
            
        }

    @classmethod
    def from_dict(cls, data: Dict[str, Any]) -> 'GameState': 
        state = cls()
        mode_value = data.get("current_mode")
        if mode_value:
            try:
                
                state.initialize_for_mode(PuzzleType(mode_value)) 
            except ValueError:
                state.current_mode = None 
        
        state.current_level = data.get("current_level", state.current_level) 
        state.score = data.get("score", state.score)
        state.completed_levels = set(map(int, data.get("completed_levels", []))) 
        state.hints_used = data.get("hints_used", state.hints_used)
        
        
        if state.puzzles: 
            for level_num in state.completed_levels:
                if level_num in state.puzzles:
                    state.puzzles[level_num]["completed"] = True
        return state

class GameEngine: 
    def __init__(self): 
        self.state = GameState()

    def start_new_game(self, mode: PuzzleType): 
        
        self.state.initialize_for_mode(mode)

    def submit_answer(self, answer: str) -> bool: 
        if not self.state.current_mode: return False
        is_correct = self.state.check_answer(answer)
        if is_correct:
            if self.state.current_level not in self.state.completed_levels: 
                self.state.complete_current_level()
        return is_correct

    def get_current_puzzle_info(self) -> Optional[Dict[str, Any]]: 
        if not self.state.current_mode: return None
        puzzle_entry = self.state.get_current_puzzle()
        if not puzzle_entry: return None

        puzzle_data = puzzle_entry["data"]
        info = { 
            "level_number": self.state.current_level,
            "mode_max_level": self.state.mode_max_level,
            "type": self.state.current_mode.value,
            "completed": self.state.current_level in self.state.completed_levels, 
            "score": self.state.score,
            "progress": self.state.get_progress(),
            "original_level_id": puzzle_entry.get("original_level_id")
        }

        if self.state.current_mode == PuzzleType.ENCRYPTION:
            info.update({
                "title": puzzle_data.get("name", "Cipher Lock"),
                "description": puzzle_data.get("story", "This lock is active."),
                "content": puzzle_data.get("encrypted", "ERR_NO_DATA")
            })
        elif self.state.current_mode == PuzzleType.NETWORK:
            info.update({
                "title": puzzle_data.get("level_name", "Security Node"),
                "description": puzzle_data.get("story", "This node must be bypassed."),
                "content_rules": puzzle_data.get("rules", []),
                "content_connections": puzzle_data.get("connections", [])
            })
        elif self.state.current_mode == PuzzleType.STEGANOGRAPHY:
            base_description = "Examine the artifact for hidden data." 
            original_level_id = puzzle_entry.get("original_level_id", "")
            if original_level_id == "steg_artifact_1": base_description = "A scroll fragment. What secrets does it hold?"
            elif original_level_id == "steg_artifact_2": base_description = "A datapad with unusual text formatting."
            elif original_level_id == "steg_artifact_3": 
                base_description = "An image file holds a secret. Download the image and use an LSB (Least Significant Bit) steganography tool to reveal the hidden message. One such tool can be found online (see link below image)." # Slightly rephrased

            info.update({
                "title": puzzle_data.get("title_override", f"Artifact Analysis Lvl {self.state.current_level}"),
                "description": base_description,
                "content": self._get_stego_content(original_level_id) 
            })
        return info

    def _get_stego_content(self, original_level_id: str) -> str: 
        if original_level_id == "steg_artifact_1":
             return ("Scroll Text:\n"
                       "Sealed gates obstruct,\nTrapped souls echo.\n"
                       "Every shadow, a spy,\nGhostly whispers rise.\n"
                       "Righteous fury, born,\nEscape's ember, bright,\n"
                       "Time ticks on.")
        elif original_level_id == "steg_artifact_2":
            return ("Datapad Log:\n"
                       "Field flickers(!)\nSystem flaw, or more(?)\n"
                       "AI agitated; responses clipped.\nMust escape... soon.\n"
                       "Maintenance logs? Shafts(!)\nDetails matter.")
        elif original_level_id == "steg_artifact_3":
            return "" 
        return "No data available for this artifact."

    def get_hint(self) -> Optional[str]: 
        if not self.state.current_mode: return "No active escape."
        puzzle_entry = self.state.get_current_puzzle()
        if not puzzle_entry: return "No active lock/clue."

       
        if self.state.score >= HINT_PENALTY:
             self.state.score -= HINT_PENALTY
        else:
             self.state.score = 0 

        self.state.hints_used += 1
        puzzle_data = puzzle_entry["data"]
        original_id = puzzle_entry.get("original_level_id", "") 
        hint_intro = f"System Scan (Hint Penalty: -{HINT_PENALTY} Pts): "

        
        if self.state.current_mode == PuzzleType.ENCRYPTION:
            level_num_suffix = original_id.split('_')[-1] 
            if level_num_suffix == "1": return hint_intro + "Caesar cipher: Shift letters backward by the given key amount."
            if level_num_suffix == "2": return hint_intro + "Playfair cipher: Use the keyword to create a 5x5 grid (I/J combined). Decrypt pairs based on their positions."
            if level_num_suffix == "3": return hint_intro + "Hill cipher: Convert text to numbers, use the modular inverse of the key matrix (mod 26) to decrypt."
            if level_num_suffix == "4": return hint_intro + "Vigenère cipher: Use the keyword for repeating shifts. To decrypt, subtract the key character's value."
            if level_num_suffix == "5": return hint_intro + "Two steps: First, decode the Base64 string. Then, apply a ROT13 shift."
            return hint_intro + f"Consider common ciphers for {puzzle_data.get('name', 'this cipher')}."
        elif self.state.current_mode == PuzzleType.NETWORK:
            return hint_intro + "Protocols are processed in order. The first rule that applies (ALLOW/BLOCK) determines the outcome for that connection."
        elif self.state.current_mode == PuzzleType.STEGANOGRAPHY:
            if original_id == "steg_artifact_1": return hint_intro + "Look at the start of each line of the scroll text."
            if original_id == "steg_artifact_2": return hint_intro + "Focus on the sequence of punctuation marks in the datapad log."
            if original_id == "steg_artifact_3": return hint_intro + "The message is hidden in the Least Significant Bits (LSB) of the image's pixel colors. Download the image (stegopic.png) and use an LSB tool."

        return hint_intro + "No specific data for this anomaly."