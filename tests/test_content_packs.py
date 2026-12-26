"""Content pack validation and game-state privacy. Run: python tests/test_content_packs.py"""
import copy
import json
from pathlib import Path
import sys
import time
import unittest

sys.path.insert(0,str(Path(__file__).resolve().parents[1]/"src"))
from partygrid import content_packs as packs
from partygrid.games import quiz_drawing as quiz


def room(mode,pack="general",payload=None,n=4):
    r={"mode":mode,"phase":"playing","data":{},"started":time.monotonic(),
       "game_config":{mode:{"pack":pack}},
       "players":{str(i):{"id":str(i),"name":"Player "+str(i),"score":0} for i in range(n)}}
    if payload is not None:r["content_packs"]={mode:payload}
    return r


def snapshot(r,viewer):
    return quiz.public(r,{"id":viewer},copy.deepcopy(r["data"]))


def raw_trivia():
    return {"name":"Friends Quiz","questions":[{"question":f"Question unique {i}","options":["Red","Green","Blue","Yellow"],"correct":"Blue","explanation":f"Secret explanation {i}"} for i in range(8)]}


class ContentTests(unittest.TestCase):
    def test_every_builtin_passes_strict_validator(self):
        for mode in packs.MODE_IDS:
            for id in packs.PACK_IDS[:-1]:
                r=room(mode,id)
                if mode=="trivia":
                    raw={"questions":packs.get_questions(r)}
                elif mode in ("relay","draw"):
                    raw={"words":packs.get_words(r,mode)}
                else:raw=packs.mystery_pack(r)
                normalized=packs.validate_custom_pack(mode,raw)
                self.assertEqual(normalized["id"],"custom")
                self.assertGreaterEqual(packs.pack_summary(r,mode)["count"],8)
        self.assertIn("Tech",[x["name"] for x in packs.pack_catalog()["trivia"]])
        serialized=json.dumps(packs.pack_catalog())
        self.assertNotIn("questions",serialized)
        self.assertNotIn("correct",serialized)
        self.assertNotIn("word",serialized)

    def test_custom_validation_happy_path_and_copy(self):
        raw=raw_trivia()
        c=packs.validate_custom_pack("trivia",json.dumps(raw))
        self.assertEqual(c["questions"][0][2],2)
        self.assertEqual(c["mode"],"trivia")
        r=room("trivia","custom",c)
        q=packs.get_questions(r)
        q[0][1][0]="Mutated"
        self.assertEqual(packs.get_questions(r)[0][1][0],"Red")
        self.assertEqual(packs.pack_summary(r,"trivia"),{"id":"custom","name":"Friends Quiz","count":8})
        m=packs.validate_custom_pack("mystery",{"name":"Custom Manor","title":"Art Club","brief":"Find the misplaced display sign.","clues":[f"Clue object {i}" for i in range(12)]})
        self.assertEqual(len(packs.mystery_pack(room("mystery","custom",m))["clues"]),12)

    def test_reject_invalid_payloads(self):
        for bad in ("invalid-json",json.dumps([]),b"x"*65537,{"name":"No words"}, {"words":["item"]*8}):
            with self.assertRaises(ValueError):packs.validate_custom_pack("relay",bad)
        for value in ("<script>alert(1)</script>","Bad\u0000title","H\u202eidden"):
            r=raw_trivia();r["name"]=value
            with self.assertRaises(ValueError):packs.validate_custom_pack("trivia",r)
        for correct in (True,-1,4,1.5,"missing option",[1]):
            r=raw_trivia();r["questions"][0]["correct"]=correct
            with self.assertRaises(ValueError):packs.validate_custom_pack("trivia",r)
        r=raw_trivia();r["questions"][0]["options"]=["A","a","C","D"]
        with self.assertRaises(ValueError):packs.validate_custom_pack("trivia",r)
        r=raw_trivia();r["questions"][1]["question"]=r["questions"][0]["question"]
        with self.assertRaises(ValueError):packs.validate_custom_pack("trivia",r)
        with self.assertRaises(ValueError):packs.validate_custom_pack("mystery",{"brief":"Hi","clues":["x"]})
        with self.assertRaises(ValueError):packs.validate_custom_pack("race",{})
        # Invalid custom contents cannot make start crash; selection falls back.
        self.assertEqual(packs.pack_summary(room("trivia","custom",{"questions":[]}),"trivia")["id"],"general")

    def test_trivia_secret_keys_and_reveal(self):
        private=raw_trivia()
        r=room("trivia","custom",packs.validate_custom_pack("trivia",private))
        quiz.start(r)
        self.assertEqual(r["data"]["pack_name"],"Friends Quiz")
        self.assertEqual(r["data"]["trivia_total"],8)
        for viewer in ("0","1","display"):
            s=snapshot(r,viewer)
            self.assertNotIn("deck",s)
            self.assertNotIn("correct",s)
            self.assertNotIn("explanation",s)
            self.assertNotIn("Secret explanation",json.dumps(s))
            self.assertEqual(s["pack_id"],"custom")
        # Public answer masks choices until reveal; scoring remains deferred.
        quiz.action(r,r["players"]["0"],{"choice":r["data"]["correct"]},r["started"]+1)
        self.assertEqual(snapshot(r,"1")["answered"],{"0":True})
        self.assertEqual(r["players"]["0"]["score"],0)
        quiz.trivia_reveal(r,r["started"]+9)
        s=snapshot(r,"display")
        self.assertIn("correct",s)
        self.assertIn("Secret explanation",s["explanation"])
        self.assertNotIn("deck",s)

    def test_relay_private_custom_words_unicode_guess(self):
        words=["कमल","किताब","तारा","नदी","मोर","पहाड़","दीपक","चाय"]
        c=packs.validate_custom_pack("relay",{"name":"Hindi Sketches","words":words})
        r=room("relay","custom",c,n=2);quiz.start(r)
        d=r["data"];artist=d["drawer"];other=next(i for i in r["players"] if i!=artist)
        self.assertIn(snapshot(r,artist)["word"],words)
        for viewer in (other,"display"):
            s=snapshot(r,viewer)
            self.assertEqual(s["word"],"")
            self.assertNotIn("words",s)
        # Empty normalization must not be accepted; correct Unicode word works.
        quiz.action(r,r["players"][other],{"guess":"---"},r["started"]+1)
        self.assertEqual(d["guessed"],[])
        quiz.action(r,r["players"][other],{"guess":d["word"]},r["started"]+2)
        self.assertEqual(d["stage"],"reveal")
        self.assertGreater(r["players"][other]["score"],0)
        self.assertEqual(snapshot(r,"display")["word"],d["word"])
        self.assertEqual(packs.normalize_word(" Hot-air BALLOON! "),packs.normalize_word("hot air balloon"))

    def test_theme_labels_are_public_not_answer_key(self):
        r=room("mystery","anime")
        d=packs.mystery_pack(r)
        self.assertEqual(d["title"],"Mystery Sky Academy")
        self.assertEqual(len(d["clues"]),12)
        self.assertNotIn("answer",d)
        self.assertEqual(packs.pack_summary(r,"mystery")["count"],12)
        # All pack metadata excludes future playable values.
        self.assertEqual(set(packs.pack_summary(r,"mystery")),{"id","name","count"})

if __name__=="__main__":unittest.main()
