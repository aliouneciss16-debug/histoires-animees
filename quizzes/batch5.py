import json
BASE = {"micro": True, "hook_len": 0, "outro_len": 3.2, "think": 5.0, "reveal": 1.8, "brand": "QUICK QUIZ", "hook": ["", ""], "hook_emoji": "🧠", "scores": [], "outro_say": "Comment your answer, and subscribe for a new quiz every day!"}
def intro(q): return 2.1 if len(q) <= 30 else 3.3 if len(q) <= 55 else 4.1
def math(rows, items, ans, ans_text):
    return dict(kind="emoji", level="HARD", q="What is the missing number?", lines=rows, ly=440, lstep=108, tsize=84, oy=840, items=items, answer=ans, answer_text=ans_text)
def seq(nums, items, ans):
    return dict(kind="emoji", level="HARD", q="Which number comes next?", lines=[nums + ["?"]], ly=560, tsize=100, oy=840, items=items, answer=ans, answer_text=items[ans])
def one(q, emo, items, ans, **kw):
    return dict(kind="emoji", level="HARD", q=q, emoji=emo, items=items, answer=ans, answer_text=items[ans], **kw)
R = [
 ("n01", "Emoji Math 🍎 Hard Level #Shorts", "emoji math", math([["🍎","+","🍎","+","🍎","=","30"],["🍎","+","🍌","+","🍌","=","18"],["🍌","+","🍇","+","🍇","=","14"],["🍇","+","🍎","+","🍌","=","?"]], ["17","19","21","23"], 1, "19")),
 ("n02", "Emoji Math 🔥 Only Geniuses Solve It #Shorts", "emoji math", math([["🔥","+","🔥","=","10"],["🔥","+","💧","+","💧","=","13"],["💧","+","💨","+","💨","=","16"],["🔥","+","💧","+","💨","=","?"]], ["13","14","15","16"], 2, "15")),
 ("n03", "Emoji Math 🐱 Can You Solve It? #Shorts", "emoji math", math([["🐱","+","🐱","=","16"],["🐱","+","🐶","+","🐶","=","26"],["🐶","+","🐭","+","🐭","=","21"],["🐱","+","🐶","+","🐭","=","?"]], ["21","22","23","24"], 2, "23")),
 ("n04", "Emoji Math ⭐ Brain Test #Shorts", "emoji math", math([["⭐","+","⭐","+","⭐","=","15"],["⭐","+","🌙","+","🌙","=","11"],["🌙","+","☀️","+","☀️","=","15"],["⭐","+","🌙","+","☀️","=","?"]], ["12","13","14","15"], 2, "14")),
 ("n05", "Next Number? 🔢 Square Trap #Shorts", "number sequence", seq(["1","4","9","16"], ["20","24","25","36"], 2)),
 ("n06", "Next Number? 🔢 Hard Pattern #Shorts", "number sequence", seq(["2","6","12","20"], ["28","30","32","34"], 1)),
 ("n07", "Next Number? 🔢 Famous Sequence #Shorts", "number sequence", seq(["1","1","2","3","5","8"], ["11","12","13","15"], 2)),
 ("n08", "Next Number? 🔢 Only 1% Get It #Shorts", "number sequence", seq(["3","6","11","18"], ["25","26","27","29"], 2)),
 ("n09", "Hard Riddle 🧩 Gets Wetter As It Dries #Shorts", "riddles", one("What gets wetter the more it dries?", ["🤔"], ["A towel","Ice","Salt","Paper"], 0, ey=660, esz=140)),
 ("n10", "Hard Riddle 🗺️ Cities But No Houses #Shorts", "riddles", one("I have cities but no houses, and water but no fish. What am I?", ["🤔"], ["A dream","A map","A painting","A computer"], 1, ey=660, esz=140)),
 ("n11", "Hard Riddle 🌑 The More You Have #Shorts", "riddles", one("The more of me there is, the less you see. What am I?", ["🤔"], ["Light","Darkness","Fear","Water"], 1, ey=660, esz=140)),
 ("n12", "Guess the Movie by Emoji 🧊 Hard #Shorts", "movie emoji", one("Which movie is this?", ["🧊","🦣"], ["Frozen","Ice Age","Madagascar","Shrek"], 1)),
 ("n13", "Guess the Movie by Emoji 🚢 Hard #Shorts", "movie emoji", one("Which movie is this?", ["🚢","🧊","❤️"], ["Titanic","Poseidon","Avatar","Frozen"], 0)),
 ("n14", "Guess the Flag 🇧🇷 Hard Level #Shorts", "flags", one("Which country is this?", ["🇧🇷"], ["Portugal","Mexico","Brazil","Bolivia"], 2)),
]
meta = {}
for k, title, tag, rd in R:
    s = dict(BASE, intro=intro(rd["q"]), rounds=[rd]); json.dump(s, open(f"{k}.json", "w"), ensure_ascii=False)
    meta[k] = {"title": title, "description": "One hard question, 5 seconds. Comment your answer (A, B, C or D)! Subscribe for a new quiz every day. #Shorts #Quiz #BrainGames", "tags": [tag, "quiz", "brain game", "shorts", "hard quiz", "trivia", "challenge"]}
json.dump(meta, open("meta5.json", "w"), ensure_ascii=False, indent=1)
print(len(R))
