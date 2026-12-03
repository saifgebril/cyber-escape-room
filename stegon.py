import os
from PIL import Image

def level_1_first_letters(): 
    """
    📜 Secret Mission: First Letters
    Late at night, you receive a mysterious email from an unknown agent.
    Attached is a plain text file — but the agent left a hidden message within.
    You recall your training: sometimes, secrets hide in plain sight...
    Your task is to uncover the secret word hidden in the text below.
    (Hint: Look at the first letter of each line.)
    """
    pass

def level_2_punctuation(): 
    """
    📜 Secret Mission: Punctuation Code
    You've been assigned another mission — decoding a secret message hidden within the punctuation marks.
    The agent has left a seemingly normal sentence with hidden clues. Focus on the punctuation!
    (Hint: Each punctuation mark might represent a letter.)
    """
    pass

DEFAULT_IMAGE_PATH = os.path.join(os.path.dirname(os.path.abspath(__file__)), "static", "images", "stegopic.png")

def level_3_image_lsb(image_path=DEFAULT_IMAGE_PATH):
    """
    📜 Secret Mission: Hidden in Pixels
    The agent has hidden a secret message within an image. You must uncover the hidden text.
    Analyze the image carefully to find the concealed information.
    (Hint: Messages are often hidden in the dark.)
    """
    try:
        img = Image.open(image_path).convert("RGB")
    except FileNotFoundError:
        return "IMAGE_NOT_FOUND"
    except OSError:
        return "EXTRACTION_ERROR"

    # Read the least significant bit of each R, G, B value in pixel order,
    # pack the bits MSB-first into bytes and stop at the first null byte.
    message = bytearray()
    current = 0
    bit_count = 0
    for channel in img.tobytes():
        current = (current << 1) | (channel & 1)
        bit_count += 1
        if bit_count == 8:
            if current == 0:
                return message.decode("ascii", errors="replace")
            message.append(current)
            current = 0
            bit_count = 0
    return message.decode("ascii", errors="replace")

if __name__ == "__main__": 
    print("Steganography Module Descriptions:")
    print("\nLevel 1:")
    print(level_1_first_letters.__doc__)
    print("\nLevel 2:")
    print(level_2_punctuation.__doc__)
    print("\nLevel 3:")
    print(level_3_image_lsb.__doc__)