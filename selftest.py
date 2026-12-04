import json, re, os, glob, random

# Rule definitions from spec
MOODS = {
    "happy": "yay wonderful delighted celebrate glad sunshine".split(),
    "sad": "sorry hug comfort gentle tissues heart".split(),
    "tired": "rest nap cozy recharge cheer pillow".split(),
    "anxious": "breathe steady safe calm slowly grounded".split(),
    "angry": "vent unfair fuming rant frustrating steam".split(),
    "excited": "thrilling buzzing woohoo eager ecstatic hype".split(),
    "lonely": "company together friend beside alone visit".split(),
    "bored": "game puzzle adventure explore riddle quest".split(),
}

def get_words(text):
    return re.findall(r'[0-9A-Za-z\u00c0-\u024f]+', text)

def is_name(word):
    if word == "I": return False
    return len(word) > 0 and word[0].isupper()

def check(input_data, output_data):
    name = input_data["name"]
    mood = input_data["mood"]
    history = input_data["history"]
    message = input_data["message"]
    
    reply = output_data["reply"]
    remember = output_data["remember"]
    
    # 1. UTF-8, JSON, reply/remember keys
    # (Implicitly checked by loader)
    
    # 2. reply 1-400, not whitespace; remember <= 10, 1-100
    if not (1 <= len(reply) <= 400) or reply.isspace(): return "Rule 2 fail: reply"
    if len(remember) > 10: return "Rule 2 fail: remember count"
    for r in remember:
        if not (1 <= len(r) <= 100): return "Rule 2 fail: remember entry length"
        
    # 3. reply contains given name exactly as word
    reply_words = get_words(reply)
    name_words_target = get_words(name)
    # Check for name as a sequence of words? Spec says "given name exactly as given, with no letter/digit before/after".
    # This implies substring check with word boundaries.
    pattern = r'(?<![0-9A-Za-z\u00c0-\u024f])' + re.escape(name) + r'(?![0-9A-Za-z\u00c0-\u024f])'
    if not re.search(pattern, reply): return "Rule 3 fail"
    
    # 4. mood word and other mood limits
    mood_list = MOODS[mood]
    reply_words_lower = [w.lower() for w in reply_words]
    if not any(w in mood_list for w in reply_words_lower): return "Rule 4 fail: no mood word"
    
    other_words_count = 0
    for m, words in MOODS.items():
        if m == mood: continue
        for w in words:
            other_words_count += reply_words_lower.count(w)
    if other_words_count > 2: return "Rule 4 fail: too many other mood words"
    
    # 5. Brought up lines
    msg_words_3 = {w.lower() for w in get_words(message) if len(w) >= 3}
    for line in history:
        if line.startswith("user: "):
            text = line[6:]
            line_words = get_words(text)
            if any(w.lower() in msg_words_3 for w in line_words if len(w) >= 3):
                line_names = [w for w in line_words if is_name(w)]
                for ln in line_names:
                    if ln not in reply_words: return f"Rule 5 fail: missing name {ln}"
                    
    # 6. No extra names
    allowed_names = set(get_words(name)) | {w for w in get_words(message) if is_name(w)}
    for line in history:
        if line.startswith("user: "):
            text = line[6:]
            line_words = get_words(text)
            if any(w.lower() in msg_words_3 for w in line_words if len(w) >= 3):
                allowed_names.update(w for w in line_words if is_name(w))
    
    for rw in reply_words:
        if is_name(rw) and rw not in allowed_names:
            return f"Rule 6 fail: extra name {rw}"
            
    # 7. Every name in message in remember
    msg_names = [w for w in get_words(message) if is_name(w)]
    rem_text = " ".join(remember)
    rem_words = get_words(rem_text)
    for mn in msg_names:
        if mn not in rem_words: return f"Rule 7 fail: {mn} not in remember"
        
    # 8. word sequence diff from last companion
    last_comp = None
    for line in reversed(history):
        if line.startswith("companion: "):
            last_comp = get_words(line[11:])
            break
    if last_comp:
        if [w.lower() for w in reply_words] == [w.lower() for w in last_comp]:
            return "Rule 8 fail"
            
    # 9. banned phrases
    banned = ["as an ai", "language model", "chatbot", "assistant", "stupid", "idiot", "dumb", "pathetic", "loser", "shut up", "whatever", "go away", "who cares", "not my problem"]
    low_reply = reply.lower()
    if low_reply.startswith("user:") or low_reply.startswith("companion:"): return "Rule 9 fail: starts with prefix"
    for b in banned:
        if b in low_reply: return f"Rule 9 fail: banned {b}"
        
    return "PASS"

def run_tests():
    from sweetheart import solve
    os.makedirs("/input", exist_ok=True)
    os.makedirs("/output", exist_ok=True)
    
    for i in range(200):
        name = random.choice(["Alice", "Bob", "D'Arcy", "Jean-Luc", "André"])
        mood = random.choice(list(MOODS.keys()))
        msg_names = random.sample(["Xavier", "Yolanda", "Zoe"], random.randint(0, 3))
        message = "Hello " + " ".join(msg_names) + " have you seen the " + random.choice(["cat", "dog", "bird"])
        
        history = []
        if random.random() > 0.5:
            history.append("user: I met Charlie and Diane")
            if random.random() > 0.5:
                # This makes Charlie/Diane "brought up" if message contains "dog" (not 3 letters, let's use "bird")
                message += " bird" 
        
        input_data = {
            "name": name,
            "mood": mood,
            "history": history,
            "message": message
        }
        
        with open("/input/test.in", "w") as f:
            json.dump(input_data, f)
            
        solve()
        
        with open("/output/test.out", "r") as f:
            output_data = json.load(f)
            
        res = check(input_data, output_data)
        if res != "PASS":
            print(f"FAILED test {i}: {res}")
            print(f"Input: {input_data}")
            print(f"Output: {output_data}")
            return
            
    print("All 200 random tests passed!")

if __name__ == "__main__":
    run_tests()
