"""Tests for the character registry and the pose plan (issue 83).

Synthetic registries and plans in a temp folder (Example Co hosts, tiny files); one test also loads the real files in
samples/characters/hosts/ to check they stay valid. No image is drawn here: the pose stills are made on the GPU.
"""

import copy
import json
import sys
import tempfile
import unittest
from pathlib import Path

ROOT = Path(__file__).resolve().parents[1]
sys.path.insert(0, str(ROOT / "src"))

from motion_studio import characters as C  # noqa: E402

POSE_NAMES = ("explain", "point-board", "think", "surprised", "agree-nod", "laugh", "count-fingers", "wave-hello")


def registry_doc() -> dict:
    return {
        "version": 1,
        "characters": {
            "anchor": {"name": "Acme Anchor", "role": "narrator", "source": "anchor.png", "face": [0.3, 0.2, 0.4, 0.3],
                       "style": "anime-2d", "voice": "narrator", "places": ["explainer-inset", "shorts"],
                       "adult": True},
            "sidekick": {"name": "Example Kid", "role": "kid", "source": "sidekick.png",
                         "face": [0.25, 0.2, 0.5, 0.25], "style": "figure-3d", "voice": "", "places": ["shorts"],
                         "adult": False},
        },
    }


def plan_doc() -> dict:
    style = {"model": "m", "ip_adapter": "ipa", "ip_scale": 0.6, "size": [1024, 1024],
             "figure": "chibi, {tags}, {pose}, simple background, {quality}", "quality": "best quality",
             "negative": "nsfw, nude, logo, watermark, text, lowres"}
    return {
        "version": 1,
        "models": {"m": {"repo": "example/model", "revision": "abc123", "license": "Example licence",
                         "url": "https://example.com/model"}},
        "ip_adapters": {"ipa": {"repo": "example/ipa", "revision": "def456", "weights": "w.safetensors", "image_encoder": "enc",
                                "license": "Apache-2.0", "url": "https://example.com/ipa"}},
        "generate": {"steps": 28, "guidance": 6.0},
        "adult_negative": "child, loli, shota, school uniform",
        "kid_negative": "suggestive, makeup",
        "styles": {"anime-2d": dict(style), "figure-3d": dict(style, ip_scale=0.7, size=[896, 1152])},
        "poses": {
            "explain": {"words": "open hand", "intents": ["explain"]},
            "point-board": {"words": "pointing", "intents": ["explain", "list"]},
            "think": {"words": "hand on chin", "intents": ["question", "contrast"]},
            "surprised": {"words": "wide eyes", "intents": ["contrast", "number"]},
            "agree-nod": {"words": "nodding", "intents": ["agree"]},
            "laugh": {"words": "laughing", "intents": ["agree", "greeting"]},
            "count-fingers": {"words": "counting on fingers", "intents": ["number", "list"]},
            "wave-hello": {"words": "waving", "intents": ["greeting", "turn"]},
        },
        "characters": {
            "anchor": {"tags": "1boy, adult man", "negative": "child, loli, shota, school uniform", "seed": 10,
                       "poses": list(POSE_NAMES)},
            "sidekick": {"tags": "1girl, child", "negative": "long hair", "seed": 20, "poses": list(POSE_NAMES),
                         "reference_box": [0.1, 0.0, 0.9, 0.9]},
        },
    }


class Folder:
    """A temp folder with a registry (and its source files) and a pose plan."""

    def __init__(self, reg: dict, plan: dict | None = None, files: dict[str, int] | None = None) -> None:
        self.tmp = tempfile.TemporaryDirectory()
        self.dir = Path(self.tmp.name)
        (self.dir / "characters.json").write_text(json.dumps(reg), encoding="utf-8")
        if plan is not None:
            (self.dir / "poses.json").write_text(json.dumps(plan), encoding="utf-8")
        sizes = files if files is not None else {c["source"]: 64 for c in reg["characters"].values()}
        for name, size in sizes.items():
            (self.dir / name).write_bytes(b"\0" * size)

    def __enter__(self) -> Path:
        return self.dir

    def __exit__(self, *exc) -> None:
        self.tmp.cleanup()


class RegistryTest(unittest.TestCase):
    def test_loads_and_measures_the_face_centre(self):
        with Folder(registry_doc()) as d:
            reg = C.load_registry(d / "characters.json")
        self.assertEqual(list(reg), ["anchor", "sidekick"])
        self.assertEqual(reg["anchor"].face_centre, (0.5, 0.35))
        self.assertEqual(reg["sidekick"].voice, "")
        self.assertFalse(reg["sidekick"].adult)

    def assert_refused(self, doc: dict, words: str, files: dict[str, int] | None = None) -> None:
        with Folder(doc, files=files) as d:
            with self.assertRaises(C.CharacterError) as ctx:
                C.load_registry(d / "characters.json")
        self.assertIn(words, str(ctx.exception))

    def test_refuses_a_face_box_outside_the_image(self):
        doc = registry_doc()
        doc["characters"]["anchor"]["face"] = [0.7, 0.2, 0.4, 0.3]
        self.assert_refused(doc, "not inside the image")

    def test_refuses_an_unknown_role_style_or_place(self):
        for key, value, words in (("role", "villain", "role"), ("style", "oil", "style"),
                                  ("places", ["moon"], "unknown places")):
            doc = registry_doc()
            doc["characters"]["anchor"][key] = value
            self.assert_refused(doc, words)

    def test_a_narrator_needs_a_voice(self):
        doc = registry_doc()
        doc["characters"]["anchor"]["voice"] = ""
        self.assert_refused(doc, "needs a voice")

    def test_the_explainer_inset_needs_a_voice(self):
        doc = registry_doc()
        doc["characters"]["sidekick"]["places"] = ["explainer-inset"]
        self.assert_refused(doc, "needs a voice")

    def test_a_kid_is_not_an_adult(self):
        doc = registry_doc()
        doc["characters"]["sidekick"]["adult"] = True
        self.assert_refused(doc, "not an adult")

    def test_refuses_a_missing_or_large_source(self):
        self.assert_refused(registry_doc(), "no source file", files={"anchor.png": 10})
        self.assert_refused(registry_doc(), "limit", files={"anchor.png": C.MAX_BYTES, "sidekick.png": 10})

    def test_refuses_a_source_path_or_a_bad_id(self):
        doc = registry_doc()
        doc["characters"]["anchor"]["source"] = "../anchor.png"
        self.assert_refused(doc, "file name")
        doc = registry_doc()
        doc["characters"]["Anchor"] = doc["characters"].pop("anchor")
        self.assert_refused(doc, "lower-case")

    def test_the_real_registry_is_valid(self):
        reg = C.load_registry()
        self.assertEqual(set(reg), {"host", "host-casual", "kid-girl", "kid-boy", "kid-boy-b"})
        self.assertEqual(reg["host"].voice, "narrator")
        self.assertIn("explainer-inset", reg["host"].places)
        for c in reg.values():
            self.assertLess(c.path().stat().st_size, C.MAX_BYTES)
            if c.role == "kid":
                self.assertEqual(c.voice, "")


class PosePlanTest(unittest.TestCase):
    def load(self, plan: dict, reg: dict | None = None):
        reg = reg or registry_doc()
        with Folder(reg, plan) as d:
            registry = C.load_registry(d / "characters.json")
            return C.load_poses(d / "poses.json", registry), registry

    def assert_refused(self, plan: dict, words: str) -> None:
        with self.assertRaises(C.CharacterError) as ctx:
            self.load(plan)
        self.assertIn(words, str(ctx.exception))

    def test_expands_one_job_per_pose_with_a_stable_hash(self):
        plan, reg = self.load(plan_doc())
        jobs = C.expand_poses(plan, reg)
        self.assertEqual(len(jobs), 16)
        first = jobs[0]
        self.assertEqual(first.id, "anchor-explain")
        self.assertEqual(first.prompt, "chibi, 1boy, adult man, open hand, simple background, best quality")
        self.assertEqual(first.reference, "anchor.png")
        self.assertEqual(first.ip_adapter["scale"], 0.6)
        self.assertEqual(first.seed, 10)
        self.assertEqual(jobs[1].seed, 11)
        kid = next(j for j in jobs if j.character == "sidekick")
        self.assertEqual((kid.width, kid.height), (896, 1152))
        self.assertIn("suggestive", kid.negative)
        self.assertEqual(kid.ip_adapter["reference_box"], [0.1, 0.0, 0.9, 0.9])
        again = C.expand_poses(plan, reg)
        self.assertEqual([j.params_hash for j in jobs], [j.params_hash for j in again])
        changed = copy.deepcopy(plan)
        changed["characters"]["anchor"]["tags"] += ", glasses"
        hashes = {j.id: j.params_hash for j in C.expand_poses(changed, reg)}
        self.assertNotEqual(hashes["anchor-explain"], first.params_hash)
        self.assertEqual(hashes[kid.id], kid.params_hash)

    def test_a_character_may_use_another_adapter(self):
        plan = plan_doc()
        plan["ip_adapters"]["face"] = dict(plan["ip_adapters"]["ipa"], weights="face.safetensors")
        plan["characters"]["anchor"]["ip_adapter"] = "face"
        plan, reg = self.load(plan)
        jobs = {j.id: j for j in C.expand_poses(plan, reg)}
        self.assertEqual(jobs["anchor-explain"].ip_adapter["weights"], "face.safetensors")
        self.assertEqual(jobs["sidekick-explain"].ip_adapter["weights"], "w.safetensors")
        plan["characters"]["anchor"]["ip_adapter"] = "nope"
        with Folder(registry_doc(), plan) as d:
            with self.assertRaises(C.CharacterError):
                C.load_poses(d / "poses.json", C.load_registry(d / "characters.json"))

    def test_a_character_may_take_its_identity_from_another_source(self):
        plan = plan_doc()
        plan["characters"]["anchor"]["reference"] = "sidekick.png"
        plan, reg = self.load(plan)
        jobs = {j.id: j for j in C.expand_poses(plan, reg)}
        self.assertEqual(jobs["anchor-explain"].reference, "sidekick.png")
        plan["characters"]["anchor"]["reference"] = "elsewhere.png"
        with Folder(registry_doc(), plan) as d:
            with self.assertRaises(C.CharacterError) as ctx:
                C.load_poses(d / "poses.json", C.load_registry(d / "characters.json"))
        self.assertIn("not a source", str(ctx.exception))

    def test_refuses_too_few_poses(self):
        plan = plan_doc()
        plan["characters"]["anchor"]["poses"] = list(POSE_NAMES[:7])
        self.assert_refused(plan, "7 poses")

    def test_refuses_an_unknown_intent(self):
        plan = plan_doc()
        plan["poses"]["laugh"]["intents"] = ["joke"]
        self.assert_refused(plan, "unknown: joke")

    def test_every_intent_has_a_pose(self):
        plan = plan_doc()
        plan["poses"]["wave-hello"]["intents"] = ["explain"]
        plan["poses"]["laugh"]["intents"] = ["agree"]
        self.assert_refused(plan, "no pose for the intents greeting")

    def test_characters_match_the_registry(self):
        plan = plan_doc()
        del plan["characters"]["sidekick"]
        self.assert_refused(plan, "missing sidekick")

    def test_refuses_an_unknown_model_or_adapter(self):
        plan = plan_doc()
        plan["styles"]["anime-2d"]["model"] = "other"
        self.assert_refused(plan, "names the model")
        plan = plan_doc()
        plan["styles"]["anime-2d"]["ip_adapter"] = "other"
        self.assert_refused(plan, "names the IP-Adapter")

    def test_adults_keep_the_adult_only_tags_and_all_keep_the_safe_ones(self):
        plan = plan_doc()
        plan["characters"]["anchor"]["negative"] = "long hair"
        plan, reg = self.load(plan)
        with self.assertRaises(C.CharacterError):
            C.expand_poses(plan, reg)
        plan = plan_doc()
        plan["styles"]["figure-3d"]["negative"] = "lowres"
        plan, reg = self.load(plan)
        with self.assertRaises(C.CharacterError) as ctx:
            C.expand_poses(plan, reg)
        self.assertIn("nsfw", str(ctx.exception))

    def test_the_real_plan_is_valid(self):
        reg = C.load_registry()
        plan = C.load_poses(registry=reg)
        jobs = C.expand_poses(plan, reg)
        per = {cid: [j for j in jobs if j.character == cid] for cid in reg}
        for cid, js in per.items():
            self.assertTrue(8 <= len(js) <= 12, cid)
            self.assertEqual({i for j in js for i in j.intents}, set(C.INTENTS), cid)
            self.assertNotIn("logo", ", ".join(j.prompt for j in js))
        for j in jobs:
            for word in C.SAFE_NEGATIVE:
                self.assertIn(word, j.negative)
            if reg[j.character].adult:
                self.assertIn("child", j.negative)
            else:
                self.assertIn("child", j.prompt)
                self.assertIn("suggestive", j.negative)


class PoseSetTest(unittest.TestCase):
    def write(self, stills, files=None) -> tempfile.TemporaryDirectory:
        tmp = tempfile.TemporaryDirectory()
        d = Path(tmp.name)
        (d / "set.json").write_text(json.dumps({"version": 1, "stills": stills}), encoding="utf-8")
        for name in files if files is not None else [e["file"] for e in stills]:
            (d / name).write_bytes(b"\xff\xd8\xff")
        return tmp

    def test_loads_the_poses_and_pictures(self):
        tmp = self.write([{"pose": "explain", "intents": ["explain"], "file": "a.jpg"},
                          {"pose": "wave-hello", "intents": ["greeting", "turn"], "file": "b.jpg"}])
        with tmp:
            got = C.load_pose_set(tmp.name)
            self.assertEqual([(p, i, f.name) for p, i, f in got],
                             [("explain", ("explain",), "a.jpg"), ("wave-hello", ("greeting", "turn"), "b.jpg")])

    def test_refuses_a_missing_picture_an_unknown_intent_or_a_repeated_pose(self):
        for stills, files, words in (
                ([{"pose": "explain", "intents": ["explain"], "file": "a.jpg"}], [], "no still"),
                ([{"pose": "explain", "intents": ["joke"], "file": "a.jpg"}], None, "known intents"),
                ([{"pose": "explain", "intents": ["explain"], "file": "a.jpg"},
                  {"pose": "explain", "intents": ["explain"], "file": "b.jpg"}], None, "twice")):
            tmp = self.write(stills, files)
            with tmp, self.assertRaises(C.CharacterError) as ctx:
                C.load_pose_set(tmp.name)
            self.assertIn(words, str(ctx.exception))

    def test_a_set_is_named_by_a_character_id(self):
        self.assertEqual(C.pose_set_dir("host"), C.POSE_SETS / "host")
        with self.assertRaises(C.CharacterError):
            C.pose_set_dir("../host")


class PickPoseTest(unittest.TestCase):
    POSES = [("explain", ["explain"]), ("point-board", ["explain", "list"]), ("think", ["question", "contrast"]),
             ("count-fingers", ["number", "list"]), ("wave-hello", ["greeting"])]

    def test_picks_a_pose_that_serves_the_intent(self):
        self.assertEqual(C.pick_pose(self.POSES, "greeting"), "wave-hello")
        self.assertEqual(C.pick_pose(self.POSES, "number"), "count-fingers")
        self.assertEqual(C.pick_pose(self.POSES, "question"), "think")

    def test_poses_take_turns_and_never_follow_themselves(self):
        picks = [C.pick_pose(self.POSES, "list", turn=k) for k in range(4)]
        self.assertEqual(picks, ["point-board", "count-fingers", "point-board", "count-fingers"])
        self.assertEqual(C.pick_pose(self.POSES, "list", previous="point-board"), "count-fingers")
        self.assertEqual(C.pick_pose(self.POSES, "greeting", previous="wave-hello"), "explain")

    def test_an_intent_without_a_pose_falls_back_to_explain(self):
        self.assertEqual(C.pick_pose(self.POSES, "agree"), "explain")
        self.assertEqual(C.pick_pose([("wave-hello", ["greeting"])], "agree"), "wave-hello")

    def test_each_line_gets_the_pose_of_its_intent(self):
        lines = ["Welcome to the lab.", "What does a cache keep?", "It keeps 3 copies.", "First, then, finally.",
                 "The model reads the file.", "That's right."]
        self.assertEqual(C.pick_poses(self.POSES, lines),
                         ["wave-hello", "think", "count-fingers", "point-board", "explain", "point-board"])
        # "That's right." is agree: no pose serves it, so the explain poses do, and explain was the line before

    def test_a_pose_never_follows_itself_across_lines(self):
        picks = C.pick_poses(self.POSES, ["Hello there.", "Hi again.", "Hello once more."])
        self.assertTrue(all(a != b for a, b in zip(picks, picks[1:])), picks)

    def test_the_real_plan_serves_every_cue_intent(self):
        reg = C.load_registry()
        plan = C.load_poses(registry=reg)
        lines = ["Hello and welcome.", "Why does this fail?", "Repeat after me.", "It took 12 seconds.",
                 "But the cache was cold.", "First load, then check.", "Exactly.", "The model reads the file."]
        for cid in reg:
            poses = C.poses_of(plan, cid)
            picks = C.pick_poses(poses, lines)
            for line, pose in zip(lines, picks):
                served = dict(poses)[pose]
                self.assertIn(C.intent(line), served, (cid, line, pose))
            self.assertGreaterEqual(len(set(picks)), 4, cid)

    def test_refuses_an_unknown_intent_or_no_poses(self):
        with self.assertRaises(C.CharacterError):
            C.pick_pose(self.POSES, "joke")
        with self.assertRaises(C.CharacterError):
            C.pick_pose([], "explain")


if __name__ == "__main__":
    unittest.main()
