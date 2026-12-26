# Custom content packs
In the host lobby, choose Game Rules, then Trivia, Draw, Pictionary Relay or Mystery Manor. Select General, Tech, Desi/Hinglish, Anime-inspired or upload private JSON; apply rules. User-provided packs stay in that room and are not shared with opponents as answer lists.

Trivia schema: `{"name":"My quiz","questions":[{"question":"Question text","options":["A","B","C","D"],"correct":0,"explanation":"Optional explanation"}, ...]}` with 8–64 distinct questions, exactly four distinct choices, and zero-based correct indexes.

Drawing/Relay sample:
```json
{"name":"Technology","words":["keyboard","mouse","monitor","robot","camera","speaker","router","printer"]}
```
8–64 distinct prompts. Mystery format: `{"name":"Cafe","title":"Cafe Mystery","brief":"Find the misplaced special recipe.","clues":["menu","cup","receipt", ...]}` with 12–24 distinct flavor clues. Flavor labels do not identify the secret role. Maximum pack size 64 KiB. No HTML, embedded scripts or control characters.
