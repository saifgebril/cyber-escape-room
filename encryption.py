import base64
import numpy as np 

def caesar_cipher_decrypt(text, shift=3): 
    decrypted_text = ""
    for char in text:
        if char.isalpha():
            offset = 65 if char.isupper() else 97
            decrypted_text += chr((ord(char) - offset - shift) % 26 + offset)
        else:
            decrypted_text += char
    return decrypted_text

def playfair_decrypt(text, key='playfair'):
    def create_square(k): 
        k = k.upper().replace("J", "I") + "ABCDEFGHIKLMNOPQRSTUVWXYZ"
        square_list = []
        for char_val in k:
            if char_val not in square_list and char_val in "ABCDEFGHIKLMNOPQRSTUVWXYZ":
                square_list.append(char_val)
        return square_list

    square = create_square(key)
    text = text.replace(" ", "").upper() 
    decrypted_text = ""

    processed_text = "" 
    i = 0
    while i < len(text):
        a = text[i]
        if i + 1 < len(text):
            b = text[i+1]
            if a == b: 
                processed_text += a + 'X'
                i += 1
            else:
                processed_text += a + b
                i += 2
        else: 
            processed_text += a + 'X'
            i += 1

    if len(processed_text) % 2 != 0: 
        processed_text += 'X'

    text_pairs = [processed_text[j:j+2] for j in range(0, len(processed_text), 2)]

    for pair in text_pairs: 
        a, b = pair[0], pair[1]
        if a not in square or b not in square: 
            decrypted_text += "??"
            continue

        row_a, col_a = divmod(square.index(a), 5) 
        row_b, col_b = divmod(square.index(b), 5)

        
        if row_a == row_b: 
            decrypted_text += square[row_a*5 + (col_a-1)%5]
            decrypted_text += square[row_b*5 + (col_b-1)%5]
        elif col_a == col_b: 
            decrypted_text += square[((row_a-1)%5)*5 + col_a]
            decrypted_text += square[((row_b-1)%5)*5 + col_b]
        else: 
            decrypted_text += square[row_a*5 + col_b]
            decrypted_text += square[row_b*5 + col_a]
    return decrypted_text


def hill_decrypt(text, key_matrix_param=None): 
    if key_matrix_param is None: 
        key_matrix_val = np.array([[6, 24, 1], [13, 16, 10], [20, 17, 15]])
    else:
        key_matrix_val = key_matrix_param

    def mod_inv_matrix(matrix, modulus): 
        det = int(np.round(np.linalg.det(matrix)))
        det_inv = pow(det, -1, modulus) 
        adj_matrix = np.round(det * np.linalg.inv(matrix)).astype(int) 
        inv_matrix = (det_inv * adj_matrix) % modulus
        return inv_matrix

    modulus = 26
    try:
        inv_key = mod_inv_matrix(key_matrix_val, modulus) 
    except np.linalg.LinAlgError: 
        return "ERROR: Key matrix not invertible for Hill Cipher."
    except ValueError: 
        return "ERROR: Determinant has no modular inverse for Hill Cipher."

    text = text.upper().replace(" ", "") 
    text = ''.join([char for char in text if char.isalpha()])
    nums = [ord(char) - 65 for char in text] 

    block_size = key_matrix_val.shape[0] 
    while len(nums) % block_size != 0: 
        nums.append(23) 

    decrypted_nums = []
    for i in range(0, len(nums), block_size):
        vector = np.array(nums[i:i+block_size])
        decrypted_vector = np.dot(inv_key, vector) % modulus 
        decrypted_nums.extend(decrypted_vector.astype(int))

    decrypted_text = ''.join([chr(num + 65) for num in decrypted_nums]) 
    return decrypted_text

def vigenere_decrypt(text, key='ciphers'):
    decrypted_text = ""
    key_repeated = (key.upper() * ((len(text) // len(key)) + 1))[:len(text)] 
    text_upper = text.upper()

    key_idx = 0
    for i, char_code in enumerate(text_upper): 
        original_char = text[i]
        if original_char.isalpha(): 
            offset = 65
            key_char_val = key_repeated[key_idx]
            key_offset = ord(key_char_val) - offset
            dec_char_ord = (ord(char_code) - offset - key_offset) % 26 
            decrypted_char = chr(dec_char_ord + offset)
            key_idx +=1

            if text[i].islower(): 
                decrypted_text += decrypted_char.lower()
            else:
                decrypted_text += decrypted_char
        else: 
            decrypted_text += original_char
    return decrypted_text

def base64_rot13_decrypt(text): 
    try:
        decoded_bytes = base64.b64decode(text) 
        decoded_str = decoded_bytes.decode('utf-8') 
        return decoded_str.translate(str.maketrans( 
            'ABCDEFGHIJKLMNOPQRSTUVWXYZabcdefghijklmnopqrstuvwxyz',
            'NOPQRSTUVWXYZABCDEFGHIJKLMnopqrstuvwxyzabcdefghijklm'))
    except Exception:
        return "ERROR: Invalid Base64 or ROT13 input."

levels = { 
    "1": {
        "name": "Warden's Note (Caesar Lock)",
        "encrypted": "RSHQ WKH ERA",
        "answer": "OPEN THE BOX",
        "key": 3,
        "story": "🗝️ A hastily scribbled note from the Warden. It seems to be protected by a simple shift lock (key: 3). What urgent message does it contain?",
        "congrats": "🔓 LOCK BYPASSED! The note reveals a critical directive. The first step to freedom!"
    },
    "2": {
        "name": "Escapee's Grid (Playfair Lock)",
        "encrypted": "MOQRLFAE",
        "answer": "NEXTCLUE",
        "key": "ESCAPE",
        "story": "📜 You find a tattered schematic left by a previous escapee. It's encoded using letter pairs on a grid, keyed with the word 'ESCAPE'. What's the next step on their map?",
        "congrats": "🔑 GRID DECODED! The schematic points towards another clue. You're following the breadcrumbs!"
    },
    "3": {
        "name": "Mainframe Key (Hill Lock)",
        "encrypted": "JUX",
        "answer": "MAP",
        "key_matrix": [[6, 24, 1], [13, 16, 10], [20, 17, 15]],
        "story": "⚙️ A 3-letter activation code for a section of the mainframe, protected by a complex matrix lock. The key matrix is [[6, 24, 1], [13, 16, 10], [20, 17, 15]]. Decrypting it might reveal a vital navigation tool.",
        "congrats": "💡 SYSTEM ACCESSED! The code reveals a 'MAP' of the facility's restricted sectors!"
    },
    "4": {
        "name": "Containment Override (Vigenère Lock)",
        "encrypted": "GLDHGBRT CK TJV",
        "answer": "UNLOCK THE SAFE",
        "key": "MYSTERY",
        "story": "🛡️ The primary containment door has a multi-stage Vigenère lock, keyed with the word 'MYSTERY'. Cracking it is essential to reach the outer layers.",
        "congrats": "🚪 DOOR UNLOCKED! The Vigenère mechanism yields. The safe behind it is now accessible!"
    },
    "5": {
        "name": "The Final Protocol (Base64 + ROT13 Lock)",
        "encrypted": "U1ZBTlkgRVZRUVlS",
        "answer": "FINAL RIDDLE",
        "story": "🚨 The facility's AI broadcasts a final challenge, doubly encoded (first Base64, then ROT13). This is the last barrier between you and potential freedom. What does it demand?",
        "congrats": "🎉 PROTOCOL BYPASSED! The AI's final message is clear. Only one last riddle stands in your way!"
    }
}