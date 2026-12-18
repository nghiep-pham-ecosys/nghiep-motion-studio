"""GPU worker of the character pose library (issue 83): runs in the images venv (torch, diffusers, Pillow).

``python -m motion_studio.poses_worker --out DIR [--only CHARACTER] [--candidates N]`` (``just poses``) draws the
stills of ``samples/characters/hosts/poses.json``: each character in each pose on a plain background, its identity
from its clean source image through the IP-Adapter Plus for SDXL. One model is on the GPU at a time, as in
``images_worker`` (8 GB of VRAM, about 10 GB of RAM):

1. the two text encoders encode every prompt, then leave the GPU (``images_worker.encode``);
2. the IP-Adapter's image encoder (CLIP ViT-H) encodes the reference crop of each character, then leaves;
3. the UNet and the VAE (``images_worker.Painter``) with the IP-Adapter weights draw every still.

Stills go to DIR as PNG with ``poses.json`` (prompt, seed, model and adapter revisions, sha256 of each) and one
contact sheet per character. ``--candidates N`` draws seeds seed, seed+1000, ... into ``candidates/`` to choose one
by eye (the chosen one goes under ``seeds`` in the plan). Nothing here is imported by the tests: torch and diffusers
exist only in the images venv.
"""

from __future__ import annotations

import argparse
import json
import sys
import time
from pathlib import Path
from typing import Any

from .characters import POSE_SETS, POSES, REGISTRY, SET_MANIFEST, PoseJob, expand_poses, load_poses, load_registry
from .images import HOME
from .images_worker import Painter, encode, free, log, model_dir, sha256

MANIFEST = "poses.json"


def still_entry(j: PoseJob, path: Path, seed: int, plan: dict[str, Any]) -> dict[str, Any]:
    model = plan["models"][j.model]
    ada = plan["ip_adapters"][j.ip_adapter["name"]]
    return {"id": j.id, "character": j.character, "pose": j.pose, "intents": list(j.intents), "file": j.file(),
            "seed": seed, "prompt": j.prompt, "negative": j.negative, "width": j.width, "height": j.height,
            "reference": j.reference, "ip_adapter": j.ip_adapter, "model": f"{model['repo']}@{model['revision'][:12]}",
            "adapter": f"{ada['repo']}@{ada['revision'][:12]}", "params_hash": j.params_hash,
            "sha256": sha256(path)}


def write_manifest(path: Path, entries: dict[str, Any]) -> None:
    doc = {"version": 1, "about": "Pose stills of the character hosts, drawn by motion-studio poses_worker from "
           "samples/characters/hosts/poses.json; made with AI on a local GPU.",
           "stills": sorted(entries.values(), key=lambda e: e["id"])}
    path.write_text(json.dumps(doc, indent=2, ensure_ascii=False) + "\n", encoding="utf-8")


def export_set(out: Path, entries: dict[str, Any], character: str, dest: Path, long_side: int = 1024) -> Path:
    """The chosen stills of one character as JPEG (white background, under 2 MB each) and set.json, for the
    narrated explainer's inset (``Narrator: NAME | @ID``)."""
    from PIL import Image

    mine = sorted((e for e in entries.values() if e["character"] == character), key=lambda e: e["id"])
    if not mine:
        raise SystemExit(f"FAIL no stills of {character} in {out}")
    dest.mkdir(parents=True, exist_ok=True)
    stills = []
    for e in mine:
        im = Image.open(out / e["file"]).convert("RGB")
        im.thumbnail((long_side, long_side), Image.LANCZOS)
        name = f"{e['id']}.jpg"
        im.save(dest / name, format="JPEG", quality=88, optimize=True)
        stills.append({"pose": e["pose"], "intents": e["intents"], "file": name, "seed": e["seed"],
                       "sha256": sha256(dest / name)})
    doc = {"version": 1, "character": character,
           "about": "Chosen pose stills (made with AI on a local GPU from the owner's own character); see "
                    "samples/characters/hosts/poses.json for the prompts and seeds.", "stills": stills}
    (dest / SET_MANIFEST).write_text(json.dumps(doc, indent=2, ensure_ascii=False) + "\n", encoding="utf-8")
    return dest


def adapter_dir(ada: dict[str, Any]) -> Path:
    from huggingface_hub import snapshot_download

    return Path(snapshot_download(ada["repo"], revision=ada["revision"],
                                  allow_patterns=[ada["weights"], f"{ada['image_encoder']}/config.json",
                                                  f"{ada['image_encoder']}/model.safetensors"]))


def reference(path: Path, box: list[float]):
    """The reference crop of a character, padded to a square with its border colour (CLIP crops the centre)."""
    import numpy as np
    from PIL import Image

    im = Image.open(path).convert("RGB")
    w, h = im.size
    crop = im.crop((int(box[0] * w), int(box[1] * h), int(box[2] * w), int(box[3] * h)))
    a = np.asarray(crop)
    edge = np.concatenate([a[0], a[-1], a[:, 0], a[:, -1]])
    side = max(crop.size)
    square = Image.new("RGB", (side, side), tuple(int(v) for v in np.median(edge, axis=0)))
    square.paste(crop, ((side - crop.width) // 2, (side - crop.height) // 2))
    return square


def image_embeds(folder: Path, encoder: str, refs: dict[str, Any]) -> dict[str, Any]:
    """Per character: the penultimate hidden states of its reference and of a blank image (the negative), on the
    CPU, stacked as (negative, positive) the way the SDXL pipeline takes precomputed IP-Adapter embeddings."""
    import torch
    from transformers import CLIPImageProcessor, CLIPVisionModelWithProjection

    enc = CLIPVisionModelWithProjection.from_pretrained(folder, subfolder=encoder, dtype=torch.float16,
                                                        low_cpu_mem_usage=True).to("cuda")
    proc = CLIPImageProcessor()
    out = {}
    for name, img in refs.items():
        px = proc(img, return_tensors="pt").pixel_values.to("cuda", torch.float16)
        with torch.no_grad():
            pos = enc(px, output_hidden_states=True).hidden_states[-2]
            neg = enc(torch.zeros_like(px), output_hidden_states=True).hidden_states[-2]
        out[name] = torch.stack([neg, pos]).to("cpu")  # (2, 1, 257, 1280)
    del enc
    free()
    return out


def draw(painter: Painter, job: PoseJob, embeds, ip, gen: dict[str, Any], seed: int):
    import torch

    g = torch.Generator("cuda").manual_seed(seed)
    painter.t2i.set_ip_adapter_scale(float(job.ip_adapter["scale"]))
    with torch.no_grad():
        lat = painter.t2i(**painter._embeds(embeds), ip_adapter_image_embeds=[ip.to("cuda", torch.float16)],
                          width=job.width, height=job.height, num_inference_steps=int(gen["steps"]),
                          guidance_scale=float(gen["guidance"]), generator=g, output_type="latent").images
    return painter.decode(lat)


def save(image, path: Path) -> None:
    path.parent.mkdir(parents=True, exist_ok=True)
    tmp = path.with_name(f".{path.name}.tmp")
    image.save(tmp, format="PNG")
    tmp.replace(path)


def sheet(out: Path, character: str, files: list[tuple[str, str, Path]], dest: Path) -> Path:
    """One JPEG of a character's stills (or candidates), labelled with the pose and its intents."""
    from PIL import Image, ImageDraw, ImageFont

    try:
        font = ImageFont.truetype("DejaVuSans.ttf", 18)
    except OSError:
        font = ImageFont.load_default()
    tw, th, pad, label = 300, 340, 10, 44
    cols = min(5, max(1, len(files)))
    rows = -(-len(files) // cols)
    im = Image.new("RGB", (cols * (tw + pad) + pad, 40 + rows * (th + label + pad)), (248, 250, 252))
    d = ImageDraw.Draw(im)
    d.text((pad, 10), f"{character}: pose stills (made with AI on a local GPU; identity from the owner's own image)",
           fill=(15, 23, 42), font=font)
    for k, (title, sub, path) in enumerate(files):
        r, c = divmod(k, cols)
        x, y = pad + c * (tw + pad), 40 + r * (th + label + pad)
        if path.is_file():
            t = Image.open(path).convert("RGB")
            t.thumbnail((tw, th))
            im.paste(t, (x + (tw - t.width) // 2, y + (th - t.height) // 2))
        d.text((x, y + th + 2), title, fill=(15, 23, 42), font=font)
        d.text((x, y + th + 22), sub, fill=(71, 85, 105), font=font)
    dest.parent.mkdir(parents=True, exist_ok=True)
    im.save(dest, format="JPEG", quality=85, optimize=True)
    return dest


def main(argv: list[str] | None = None) -> int:
    """Draw under the heavy-job guard: the GPU opt-in and the GPU lock (guard.py); ``--export`` draws nothing."""
    from .guard import GPU, GuardError, hold, refusal, require_gpu

    argv = sys.argv[1:] if argv is None else list(argv)
    if any(a == "--export" or a.startswith("--export=") for a in argv) or "-h" in argv or "--help" in argv:
        return _run(argv)
    try:
        require_gpu("the pose worker")
        with hold(GPU, "poses_worker " + " ".join(argv)):
            return _run(argv)
    except GuardError as exc:
        return refusal(exc)


def _run(argv: list[str]) -> int:
    ap = argparse.ArgumentParser(prog="poses_worker")
    ap.add_argument("--out", default=str(HOME / "poses"))
    ap.add_argument("--plan", default=str(POSES))
    ap.add_argument("--registry", default=str(REGISTRY))
    ap.add_argument("--only", action="append", default=[], help="draw only these characters (repeatable)")
    ap.add_argument("--pose", action="append", default=[], help="draw only these poses (repeatable)")
    ap.add_argument("--candidates", type=int, default=0, help="draw this many seeds per still into candidates/")
    ap.add_argument("--force", action="store_true", help="redraw stills that already exist")
    ap.add_argument("--export", nargs="?", const=str(POSE_SETS), default=None,
                    help="write the stills of the --only characters as a pose set (JPEG + set.json) into this folder "
                         "(default samples/characters/hosts/poses); no drawing")
    args = ap.parse_args(argv)

    registry = load_registry(args.registry)
    plan = load_poses(args.plan, registry)
    jobs = [j for j in expand_poses(plan, registry)
            if (not args.only or j.character in args.only) and (not args.pose or j.pose in args.pose)]
    wanted = list(dict.fromkeys(j.character for j in jobs))
    out = Path(args.out).expanduser()
    out.mkdir(parents=True, exist_ok=True)
    manifest_path = out / MANIFEST
    old = json.loads(manifest_path.read_text(encoding="utf-8")) if manifest_path.is_file() else {}
    entries = {e["id"]: e for e in old.get("stills", [])}
    if args.export:
        for name in args.only or sorted({e["character"] for e in entries.values()}):
            log(f"pose set: {export_set(out, entries, name, Path(args.export) / name)}")
        return 0
    if not args.candidates:
        jobs = [j for j in jobs if args.force or entries.get(j.id, {}).get("params_hash") != j.params_hash
                or not (out / j.file()).is_file()]
    if not args.candidates:  # a candidate with the chosen seed is the still: no need to draw it again
        adopted = []
        for j in jobs:
            cand = out / "candidates" / f"{j.id}-s{j.seed}.png"
            if cand.is_file():
                path = out / j.file()
                path.write_bytes(cand.read_bytes())
                entries[j.id] = still_entry(j, path, j.seed, plan)
                adopted.append(j.id)
        if adopted:
            write_manifest(manifest_path, entries)
            log(f"{len(adopted)} still(s) taken from candidates/")
        jobs = [j for j in jobs if j.id not in adopted]
    log(f"{len(jobs)} still(s) to draw into {out}")

    import torch

    if jobs and not torch.cuda.is_available():
        print("FAIL no CUDA GPU: the pose stills are drawn on the local GPU only", file=sys.stderr)
        return 1
    t0 = time.time()
    folder_of = Path(args.registry).parent
    for model_key in dict.fromkeys(j.model for j in jobs):
        batch = [j for j in jobs if j.model == model_key]
        model = plan["models"][model_key]
        folder, variant = model_dir(model)
        log(f"model {model['repo']} at {model['revision'][:12]} ({len(batch)} still(s))")
        embeds = encode(folder, variant, batch)
        log(f"prompts encoded ({time.time() - t0:.0f} s)")
        for ada_key in dict.fromkeys(j.ip_adapter["name"] for j in batch):
            ada = plan["ip_adapters"][ada_key]
            afolder = adapter_dir(ada)
            sub = [j for j in batch if j.ip_adapter["name"] == ada_key]
            refs = {j.character: reference(folder_of / j.reference, j.ip_adapter["reference_box"]) for j in sub}
            for name, img in refs.items():
                img.save(out / f"reference-{name}.png")
            ips = image_embeds(afolder, ada["image_encoder"], refs)
            log(f"references encoded ({len(ips)}, {time.time() - t0:.0f} s)")
            painter = Painter(folder, variant)
            weights = Path(ada["weights"])
            painter.t2i.load_ip_adapter(str(afolder), subfolder=str(weights.parent), weight_name=weights.name,
                                        image_encoder_folder=None)
            log(f"IP-Adapter loaded ({torch.cuda.memory_allocated() / 2**30:.2f} GiB on the GPU)")
            for j in sub:
                t = time.time()
                seeds = [j.seed + 1000 * k for k in range(args.candidates)] if args.candidates else [j.seed]
                for seed in seeds:
                    image = draw(painter, j, embeds[j.id], ips[j.character], plan["generate"], seed)
                    if args.candidates:
                        save(image, out / "candidates" / f"{j.id}-s{seed}.png")
                        continue
                    path = out / j.file()
                    save(image, path)
                    entries[j.id] = still_entry(j, path, seed, plan)
                    write_manifest(manifest_path, entries)
                log(f"{j.id} seed {j.seed}{f' x{args.candidates}' if args.candidates else ''}: {time.time() - t:.1f} s")
            del painter
            free()
    for name in wanted:
        mine = [j for j in jobs if j.character == name]
        if args.candidates:
            files = [(f"{j.pose} s{j.seed + 1000 * k}", ", ".join(j.intents),
                      out / "candidates" / f"{j.id}-s{j.seed + 1000 * k}.png")
                     for j in mine for k in range(args.candidates)]
            dest = out / f"candidates-{name}.jpg"
        else:
            files = [(f"{e['pose']} s{e['seed']}", ", ".join(e["intents"]), out / e["file"])
                     for e in sorted(entries.values(), key=lambda e: e["id"]) if e["character"] == name]
            dest = out / f"sheet-{name}.jpg"
        log(f"contact sheet: {sheet(out, name, files, dest)}")
    log(f"done in {time.time() - t0:.0f} s")
    return 0


if __name__ == "__main__":
    sys.exit(main())
