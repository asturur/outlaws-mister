"""Test the local converters and validate the inputs to TFE on MiSTer."""
from pathlib import Path
import re
import zlib
import struct
from media import soundtrack
from story import lines
import tempfile
import unittest

from prepare import lab, prepare

ROOT = Path(__file__).resolve().parents[1]


class ArchiveTests(unittest.TestCase):
    def test_lab(self):
        blob = (struct.pack("<4sIIIIIII", b"LABN", 65536, 1, 2, 0, 34, 3, 0)
                + b"x\0abc")
        self.assertEqual(bytes(lab(blob)["X"]), b"abc")
        for bad in (blob[:-1], blob.replace(b"x\0", b"xy"),
                    blob[:20] + bytes(4) + blob[24:]):
            with self.assertRaises(ValueError):
                lab(bad)

    def test_wrong_disc(self):
        empty = struct.pack("<4sIII", b"LABN", 65536, 0, 0)
        with tempfile.TemporaryDirectory() as tmp:
            with self.assertRaisesRegex(ValueError, "CD 2"):
                prepare(lambda name: empty, Path(tmp))


    def test_iact(self):
        def chunk(name, body):
            return name + struct.pack('>I', len(body)) + body + bytes(len(body) % 2)
        samples = bytes([0x12, 0x7f, 0xff, 0x80, 0x12, 0x34, 0x80, 0xab, 0xcd])+bytes(2044)
        packet = struct.pack('>H', len(samples))+samples
        prefix = bytes([8, 0, 46, 0])+bytes(14)
        clip = chunk(b'ANIM', b''.join(chunk(b'FRME', chunk(b'IACT', prefix+piece))
                                     for piece in (packet[:100], packet[100:])))
        pcm = soundtrack(clip)
        self.assertEqual(len(pcm), 4096)
        self.assertEqual(struct.unpack_from('<hhHH', pcm), (254, -4, 0x1234, 0xabcd))


DATA = ROOT/'game-data'


@unittest.skipUnless((DATA/'story/OUTLAWS.RCS').exists(), 'Prepare the two discs for campaign checks')
class CampaignTests(unittest.TestCase):
    def test_hud_cards(self):
        for name, count in (("INTHEART.NWX", 3), ("NUMBERS.NWX", 20), ("IJPISTOL.NWX", 12)):
            data = (DATA/name).read_bytes()
            self.assertEqual(data[:4], b"WAXF", name)
            offset, = struct.unpack_from("<I", data, 24)
            tag, frames = struct.unpack_from("<4sI", data, offset)
            self.assertEqual(tag, b"FRMT", name)
            self.assertGreaterEqual(frames, count, name)

    def test_hud_resources(self):
        panel = (DATA/"INTERFAC.NWX").read_bytes()
        self.assertEqual(struct.unpack_from("<II", panel, 52), (640, 43))
        font = (DATA/"INFO.LAF").read_bytes()
        count, size, height, baseline = struct.unpack_from("<4I", font)
        self.assertEqual(count, 256)
        self.assertLessEqual(baseline, height)
        self.assertEqual(len(font), 32 + 18*count + size)
        for i in range(count):
            offset, width, rows = struct.unpack_from("<I4xII", font, 544 + 16*i)
            self.assertLessEqual(offset + width*rows, size)
        self.assertIn(b"MAX_COUNT", (DATA/"IOIL.ITM").read_bytes())
        for sound in ("CASHOPEN.WAV", "LIGHT.WAV"):
            self.assertTrue((DATA/sound).is_file(), sound)
        for file, count in (("BULLETHL.NWX", 1), ("SMOKE.NWX", 6)):
            data = (DATA/file).read_bytes()
            offset, = struct.unpack_from("<I", data, 24)
            self.assertEqual(struct.unpack_from("<I", data, offset+4)[0], count)
        for sound in ("DOOR1", "DOOR2", "DOOR3", "DOOR4", "DOOR5", "DOORCLS"):
            self.assertTrue((DATA/"story"/(sound+".WAV")).is_file(), sound)
        for name in ("IBRSSKEY", "IIRONKEY", "ILANTERN", "IOIL", "IBPLATE", "IDOCBAG", "ISCOPE"):
            data = (DATA/(name+".NWX")).read_bytes()
            offset, = struct.unpack_from("<I", data, 24)
            self.assertEqual(struct.unpack_from("<I", data, offset+4)[0], 4)

    def test_pickup_labels(self):
        for folder in DATA.glob("story/*/LOOT.TXT"):
            items = {f[0] for f in lines(folder.read_bytes())}
            labels = dict(lines((folder.parent/"PICKUPS.TXT").read_bytes()))
            self.assertTrue(labels.keys() <= items)
            if folder.parent.name == "HIDEOUT":
                self.assertEqual(labels["GBRSSKEY"], "301")

    def test_routes(self):
        route = [f[1] for f in lines((DATA/'story/OUTLAWS.RCS').read_bytes()) if f[0] == 'LEVEL:']
        self.assertEqual(route, 'HIDEOUT TOWN TRAIN CANYON MILL SIMMS MINER CLIFF RANCH'.split())
        total = 0
        for name in route:
            folder = DATA/'story'/name
            inf = (folder/'WORLD.INF').read_bytes()
            total += sum(f[0]=='CLASS:' for f in lines(inf))
            sectors = {f[1] for f in lines((folder/'WORLD.LVT').read_bytes()) if f[0]=='NAME' and len(f)>1}
            for row in lines(inf):
                if row[0]=='ITEM:':
                    self.assertIn(row[3], sectors, name)
            actors = list(lines((folder/'ACTORS.TXT').read_bytes()))
            self.assertTrue(any(f[1]=='BOSS' for f in actors))
            for row in actors:
                self.assertEqual(len(row), 8)
                path = (DATA if row[2].endswith('.3DO') else folder)/row[2]
                self.assertTrue(path.is_file(), path)
            self.assertIn(b'CD_TRACK', (folder/'WORLD.MSC').read_bytes().upper())
        self.assertEqual(total, 742)

    def test_objective_connectivity(self):
        # A necessary condition only. This graph ignores vertical clearance,
        # locks, mover timing and the player's collision radius.
        for level in DATA.glob('story/*/WORLD.LVT'):
            folder = level.parent
            actors = {r[0]:r for r in lines((folder/'ACTORS.TXT').read_bytes())}
            sectors = {}
            links = []
            for row in lines(level.read_bytes()):
                if row[0]=='SECTOR':
                    sectors[row[1]] = len(links)
                    links.append([])
                elif row[0]=='VADJOIN' and int(row[1])>=0:
                    links[-1].append(int(row[1]))
                elif row[0]=='WALL:' and not int(row[31]) & 0x800:
                    links[-1].extend(int(row[i]) for i in (23,27) if int(row[i])>=0)
            objects = [r for r in lines((folder/'OBJECTS.OBT').read_bytes())
                       if r[0]=='NAME:' and r[5] in sectors]
            spawn = next(r for r in objects if r[1]=='PLAYER')
            pending = [sectors[spawn[5]]]
            reached = set(pending)
            for room in pending:
                for adjacent in links[room]:
                    if adjacent not in reached:
                        reached.add(adjacent)
                        pending.append(adjacent)
            for mask in (0x10000000, 0x20000000, 0x80000000):
                bosses = 0
                for obj in objects:
                    if obj[1] not in actors or not int(obj[20]) & mask:
                        continue
                    profile = actors[obj[1]]
                    boss = profile[1]=='BOSS'
                    if boss or 100<=int(profile[4])<=112:
                        self.assertIn(sectors[obj[5]], reached, (folder.name,obj[1],mask))
                        bosses += int(boss)
                self.assertGreater(bosses, 0, (folder.name,mask))

    def test_combat_profiles(self):
        keys = set()
        for combat in DATA.glob('story/*/COMBAT.TXT'):
            folder = combat.parent
            drops = {r[0]: r for r in lines((folder/'LOOT.TXT').read_bytes())}
            for row in lines(combat.read_bytes()):
                self.assertEqual(len(row), 8)
                for sound in row[5:]:
                    if sound != '-':
                        self.assertTrue((DATA/'story'/sound).is_file(), sound)
                if row[1] == '-':
                    continue
                loot = drops[row[1]]
                self.assertIn(len(loot), (8, 10, 12))
                art = (DATA if loot[2].endswith('.3DO') else folder)/loot[2]
                self.assertTrue(art.is_file(), art)
                if 100 <= int(loot[4]) <= 102:
                    keys.add(int(loot[4]))
        self.assertEqual(keys, {100, 101, 102})

    def test_animations(self):
        programs = 0
        for manifest in DATA.glob('story/*/ANIM.TXT'):
            rows = list(lines(manifest.read_bytes()))
            starts = [i for i, row in enumerate(rows) if row[0] == 'ANIM']
            programs += len(starts)
            for start, end in zip(starts, starts[1:]+[len(rows)]):
                code = rows[start+1:end]
                self.assertEqual(code[0][0], 'RATE')
                self.assertTrue(any(op[0]=='FRAME' for op in code))
                for op in code:
                    if op[0] == 'FRAME':
                        self.assertTrue((manifest.parent/op[1]).is_file())
                    if op[0] == 'SOUND' and op[1] != '-':
                        self.assertTrue((DATA/'story'/op[1]).is_file())
                    if op[0] == 'GOTO':
                        self.assertIn(int(op[1]), range(len(code)))
        self.assertEqual(programs, 20)

    def test_water(self):
        pairs = 0
        for level in DATA.glob('story/*/WORLD.LVT'):
            rooms = []
            for row in lines(level.read_bytes()):
                if row[0] == 'SECTOR':
                    rooms.append({})
                if not rooms:
                    continue
                if row[0] in ('VADJOIN', 'FLAGS'):
                    rooms[-1][row[0]] = int(row[1])
                if row[0] in ('FLOOR','CEILING') and row[1] == 'Y':
                    rooms[-1][row[0]] = float(row[2])
            for i, room in enumerate(rooms):
                other = room['VADJOIN']
                if other < 0 or room['FLAGS'] & 128:
                    continue
                self.assertEqual(rooms[other]['VADJOIN'], i)
                self.assertTrue(rooms[other]['FLAGS'] & 128)
                self.assertEqual(room['FLOOR'], rooms[other]['CEILING'])
                pairs += 1
        self.assertEqual(pairs, 125)

    def test_events(self):
        hideout = DATA/'story/HIDEOUT'
        text = (hideout/'WORLD.INF').read_text(encoding='latin1').upper()
        self.assertRegex(text, r'NAME:\s+AWINTRIG\s+NUM:\s+#31815')
        self.assertIn('GBRSSKEY PICKUP GBRSSKEY.NWX 2 101', (hideout/'ACTORS.TXT').read_text())
        self.assertRegex((DATA/'story/TRAIN/WORLD.INF').read_text(encoding='latin1'), r'MESSAGE:\s+END_LEVEL')

    @unittest.skipUnless((DATA/'media/IN_SHB.olv').exists(), 'Media is optional')
    def test_local_media(self):
        media = DATA/'media'
        self.assertEqual(len(list(media.glob('*.olv'))), 11)
        for movie in media.glob('*.olv'):
            with movie.open('rb') as src:
                tag, frames, rate = struct.unpack('<4sII', src.read(12))
                self.assertEqual((tag, rate), (b'OLV1', 12))
                for i in range(frames):
                    count, = struct.unpack('<I', src.read(4))
                    if i in (0, frames//2, frames-1):
                        self.assertEqual(len(zlib.decompress(src.read(count))), 640*480+1024)
                    else:
                        src.seek(count, 1)
                self.assertEqual(src.tell(), movie.stat().st_size)
                duration = movie.with_suffix('.pcm').stat().st_size/192000
                self.assertLess(abs(duration-frames/rate), 2, movie.name)
        for msc in DATA.glob('story/*/WORLD.MSC'):
            for r in lines(msc.read_bytes()):
                if r[0]=='CD_TRACK':
                    self.assertTrue((media/f'{r[1]}_{r[2]}.pcm').is_file())


if __name__ == '__main__':
    unittest.main()
