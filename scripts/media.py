"""Convert the user's local Outlaws SAN and CD-DA tracks for TFE on MiSTer."""
import argparse
import array
import os
from pathlib import Path
import re
import struct
import subprocess
import sys
import tempfile
import zlib

from prepare import cd_files
from story import lines


def chunks(blob, start=0):
    while start+8 <= len(blob):
        tag, n = struct.unpack_from('>4sI', blob, start)
        start += 8
        if start+n > len(blob):
            raise ValueError(f'Truncated {tag!r} block')
        yield tag, memoryview(blob)[start:start+n]
        start += n
        if start % 2 and start < len(blob) and blob[start] == 0:
            start += 1


def soundtrack(data):
    # IACT spans video frames. One packet has 1024 stereo sample pairs
    # followed by optional padding. 0x80 escapes a big-endian literal.
    audio = bytearray()
    for kind, frame in chunks(data, 8):
        if kind != b'FRME':
            continue
        for tag, payload in chunks(frame):
            if tag == b'IACT' and bytes(payload[:4]) == b'\x08\0.\0':
                audio.extend(payload[18:])
    result = array.array('H')
    i = 0
    while i+3 <= len(audio):
        end = i+2+int.from_bytes(audio[i:i+2], 'big')
        if end > len(audio):
            raise ValueError('Incomplete IACT packet')
        shifts = (audio[i+2] >> 4, audio[i+2] & 15)
        i += 3
        for channel in range(2048):
            value = audio[i]
            i += 1
            if value == 128:
                value = audio[i]*256 + audio[i+1]
                i += 2
            else:
                value = (value if value < 128 else value-256) << shifts[channel & 1]
            result.append(value & 65535)
        if i > end:
            raise ValueError('Short IACT packet')
        i = end
    if sys.byteorder == 'big':
        result.byteswap()
    return result.tobytes()


def resample(raw, rate, dest):
    subprocess.run(['ffmpeg', '-loglevel', 'error', '-f', 's16le', '-ar', str(rate), '-ac', '2',
                    '-i', '-', '-ar', '48000', '-f', 's16le', '-y', str(dest)], input=raw, check=True)


def movie(data, out, stem):
    if data[:4] != b'ANIM' or data[8:12] != b'AHDR':
        raise ValueError('Invalid SMUSH movie')
    frames = int.from_bytes(data[18:20], 'little')
    rate = int.from_bytes(data[790:794], 'little')
    with tempfile.TemporaryDirectory(dir=out) as tmp:
        tmp = Path(tmp)
        src = tmp/'source.san'
        src.write_bytes(data)
        audio = soundtrack(data)
        if audio:
            resample(audio, 22050, tmp/'sound.pcm')
        cmd = ['ffmpeg', '-loglevel', 'error', '-i', str(src), '-map', '0:v:0', '-pix_fmt', 'pal8',
               '-c:v', 'rawvideo', '-f', 'rawvideo', '-']
        with subprocess.Popen(cmd, stdout=subprocess.PIPE) as decoder, (tmp/'frames').open('wb') as f:
            f.write(struct.pack('<4sII', b'OLV1', frames, rate))
            count = 0
            while frame := decoder.stdout.read(640*480+1024):
                if len(frame) != 640*480+1024:
                    raise ValueError(f'Short frame in {stem}')
                compressed = zlib.compress(frame, 1)
                f.write(struct.pack('<I', len(compressed)))
                f.write(compressed)
                count += 1
            if decoder.wait() or count != frames:
                raise ValueError(f'{stem} decoded {count} of {frames} frames')
        if audio:
            os.replace(tmp/'sound.pcm', out/(stem+'.pcm'))
        os.replace(tmp/'frames', out/(stem+'.olv'))
        print(stem, frames, 'frames, audio seconds', round(len(audio)/88200, 2), flush=True)


def tracks(image, out, disc):
    cue = image.with_suffix('.CUE')
    if not cue.exists():
        cue = image.with_suffix('.cue')
    starts = {}
    ends = {}
    for line in cue.read_text().splitlines():
        parts = line.split()
        if not parts:
            continue
        if parts[0] == 'TRACK':
            track = int(parts[1])
        if parts[0] == 'INDEX' and track >= 2:
            m, s, f = map(int, parts[2].split(':'))
            offset = ((60*m+s)*75+f)*2352
            if parts[1] == '00':
                ends[track-1] = offset
            if parts[1] == '01':
                starts[track] = offset
    with image.open('rb') as src:
        for track, offset in starts.items():
            dest = out/f'OUTLAWS_{disc}_{track}.pcm'
            end = ends.get(track, starts.get(track+1, image.stat().st_size))
            if not offset < end <= image.stat().st_size:
                raise ValueError('Bad CD track boundary')
            src.seek(offset)
            with tempfile.TemporaryDirectory(dir=out) as temp:
                converted = Path(temp)/'track'
                resample(src.read(end-offset), 44100, converted)
                os.replace(converted, dest)
            print(dest.name, flush=True)


if __name__ == '__main__':
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument('disc1', type=Path)
    parser.add_argument('disc2', type=Path)
    parser.add_argument('--out', type=Path, default=Path('game-data'))
    parser.add_argument('--only', help='Convert one movie by stem, or MUSIC')
    args = parser.parse_args()
    out = args.out/'media'
    out.mkdir(parents=True, exist_ok=True)
    story = list(lines((args.out/'story/OUTLAWS.RCS').read_bytes()))
    for disc, image in enumerate((args.disc1, args.disc2), 1):
        if not args.only or args.only == 'MUSIC':
            tracks(image, out, disc)
        movies = [r[1] for r in story if r[0] in ('MOVIE:', 'CREDITS:') and int(r[2]) == disc]
        if disc == 2:
            movies.append('RAM.SAN')
        with image.open('rb') as source:
            read = cd_files(source)
            for name in movies:
                if not re.fullmatch(r'[A-Z0-9_]+\.SAN', name):
                    raise ValueError('Bad movie name')
                if not args.only or args.only == name[:-4]:
                    movie(read(name), out, name[:-4])
