"""Extract local Gallery and optional campaign assets from the user’s discs."""
import argparse
from story import campaign, source
import os
from pathlib import Path
import re
import struct
import tempfile


def require(condition, message):
    if not condition:
        raise ValueError(message)


def cd_files(image):
    # Raw Mode 1 track, ISO volume starts at LBA 0. No access to audio tracks.
    limit = os.fstat(image.fileno()).st_size // 2352

    def extent(lba, length):
        require(0 <= lba and lba + (length + 2047) // 2048 <= limit,
                "Invalid ISO extent")
        image.seek(2352 * lba)
        result = bytearray()
        for _ in range((length + 2047) // 2048):
            sector = image.read(2352)
            require(len(sector) == 2352 and sector[15] == 1, "Expected MODE1/2352")
            result.extend(sector[16:2064])
        return result[:length]

    def directory(start, length):
        require(0 < length <= 2**20, "Invalid ISO directory size")
        data = extent(start, length)
        pos = 0
        files = {}
        while pos < length:
            n = data[pos]
            if not n:
                pos += 2048 - pos % 2048
                continue
            entry = data[pos:pos+n]
            require(len(entry) == n and n >= 34 and 33 + entry[32] <= n, "Bad ISO record")
            name = entry[33:33+entry[32]].decode("ascii").split(";")[0].upper()
            files[name] = struct.unpack_from("<I4xI", entry, 2)
            pos += n
        return files

    pvd = extent(16, 2048)
    require(pvd[:7] == b"\x01CD001\x01" and pvd[128:130] == b"\x00\x08",
            "Expected an ISO 9660 data track with 2048-byte blocks")
    limit = min(limit, struct.unpack_from("<I", pvd, 80)[0])
    root = directory(*struct.unpack_from("<I4xI", pvd, 158))
    entries = directory(*root["OUTLAWS"])

    def read(name):
        start, length = entries[name]
        require(length <= (128 if name.endswith(".SAN") else 64) * 1024**2, "Unexpected archive size")
        return extent(start, length)

    return read


def lab(data):
    magic, version, count, size = struct.unpack_from("<4sIII", data)
    names = 16 + 16 * count
    end = names + size
    require(magic == b"LABN" and version == 65536 and end <= len(data), "Bad LAB header")
    entries = {}
    for i in range(count):
        name, start, length = struct.unpack_from("<III", data, 16 + 16*i)
        require(name < size and end <= start <= start + length <= len(data), "Bad LAB entry")
        offset = names + name
        key = data[offset:data.index(0, offset, end)].decode("cp1252").upper()
        entries.setdefault(key, memoryview(data)[start:start+length])
    return entries


def prepare(read, out):
    geo = lab(read("OLGEO.LAB"))
    require("GALLERY.LVB" in geo, "Gallery is on CD 2. Check your OLGEO.LAB.")
    selected = {k: geo[k] for k in ("GALLERY.LVB", "GALLERY.OBB")}
    # Resolve palette and texture names from the companion text file. Never
    # interpret the editor's LEVELNAME as a path or write arbitrary entries.
    text = bytes(geo["GALLERY.LVT"]).decode("cp1252").upper()
    for archive, directive in [("OUTLAWS.LAB", "PALETTE|CMAP"), ("OLTEX.LAB", "TEXTURE")]:
        resources = lab(read(archive))
        for key in re.findall(r"(?m)^[ \t]*(?:" + directive + r"):\s*(\S+)", text):
            if not key.endswith(".PCX"):
                key += ".PCX"
            require(re.fullmatch(r"[A-Z0-9_~-]+\.PCX", key), "Unexpected Gallery reference")
            selected[key] = resources[key]
    require(len(selected) == 24, "Expected the original CD 2 Gallery data")
    selected["GALLERY.INF"] = geo["GALLERY.INF"]
    objects = lab(read("OLOBJ.LAB"))
    weapons = lab(read("OLWEAP.LAB"))
    for name in ("CIDJAMES.ITM", "PLAYER.ITM", "INTHEART.NWX", "INTNERGY.NWX", "NUMBERS.NWX",
                 "BULLETHL.NWX", "SMOKE.NWX", "IOIL.ITM"):
        selected[name] = objects[name]
    for icon in ("INTERFAC", "IBADGE", "IDOCBAG", "IELIXER", "ISCOPE", "IIRONKEY", "IBRSSKEY",
                 "ISTEEKEY", "ISQRKEYA", "ISQRKEYB", "ISQRKEYC", "ISQRKEYD", "ISQRKEYE", "IRKEY",
                 "IINK", "ISHOVEL", "ICROWBAR", "IGEAR1", "IDOC", "ICHICK", "IBPLATE", "IOIL", "ILANTERN"):
        selected[icon + ".NWX"] = objects[icon + ".NWX"]
    system = lab(read("OUTLAWS.LAB"))
    for name in ("AIR.PHY", "INFO.LAF", "HBADGE.NWX", "OLWON.PCX"):
        selected[name] = system[name]
    for name in ("IPISTOL.ITM", "IJPISTOL.NWX", "IRIFLE.ITM", "IJRIFLE.NWX", "ISGUN.ITM", "IJSHTGUN.NWX"):
        selected[name] = weapons[name]
    for actor in ["HORSEND", "MAX", "POODLE", "SQUIRREL"] + [f"BGY{i}" for i in range(1, 10)]:
        for ext in (".ITM", ".NWX"):
            selected[actor + ext] = objects[actor + ext]
    for weapon in ("IFIST", "IKNIFE", "IDYNAM", "IGATGUN", "IDBSGUN", "ISAWGUN", "PDYNAM"):
        selected[weapon + ".ITM"] = weapons[weapon + ".ITM"]
    for pose in ("IJFIST", "IJKNIFE", "IJDYNAM", "IGATGUN", "IJDBSGUN", "IJSAWGUN"):
        selected[pose + ".NWX"] = weapons[pose + ".NWX"]
    for shape in ("GDYNAM.3DO", "GKNIFE.3DO"):
        selected[shape] = objects[shape]
    sounds = lab(read("OLSFX.LAB"))
    for name in ("PISTOL", "PRELOAD", "PISTOUT", "JAJUMP", "LANDLITE", "UNLOCK", "COOL2", "HVYSTOP",
                 "SINGLE", "RIFLE", "SRELOAD", "RRELOAD", "JADIE", "RICOCHET", "DOUBLE", "SAWED", "GATLSHOT", "JAB",
                 "THROW", "EXPLODE", "CONNECT", "CASHOPEN", "LIGHT"):
        selected[name + ".WAV"] = sounds[name + ".WAV"]
    save(selected, out)
    print(f"Gallery: {len(selected)} local resources in {out}")


def save(selected, out):
    out.mkdir(parents=True, exist_ok=True)
    for name, blob in selected.items():
        dest = out / name
        if dest.exists():
            require(dest.read_bytes() == blob, f"Refusing to overwrite different file {dest}")
    for name, blob in selected.items():
        dest = out / name
        if not dest.exists():
            with tempfile.NamedTemporaryFile(dir=out, delete=False) as tmp:
                tmp.write(blob)
            os.replace(tmp.name, dest)


if __name__ == "__main__":
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("source", type=Path, help="OUTLAWS_2.BIN or directory with CD 2 LAB files")
    parser.add_argument("--out", type=Path, default=Path("game-data"))
    parser.add_argument("--disc1", type=Path, help="Also prepare the story from both discs")
    args = parser.parse_args()
    try:
        with source(args.source, cd_files) as read2:
            prepare(read2, args.out)
            if args.disc1:
                with source(args.disc1, cd_files) as read1:
                    campaign(read1, read2, args.out / "story", lab, save)
    except (ValueError, KeyError, OSError, struct.error) as error:
        parser.exit(1, f"Cannot prepare Outlaws: {error}\n")
