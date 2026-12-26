"""Prepare the two-disc story order, geometry and textures for local play."""
import re
from contextlib import contextmanager


@contextmanager
def source(path, reader):
    if path.is_dir():
        files = {f.name.upper(): f for f in path.iterdir()}
        yield lambda key: files[key].read_bytes()
    else:
        with path.open('rb') as image:
            yield reader(image)


def lines(blob):
    for line in bytes(blob).decode('cp1252', errors='replace').upper().splitlines():
        fields = line.partition('#')[0].split()
        if fields:
            yield fields


def campaign(read1, read2, out, lab, save):
    system = lab(read2('OUTLAWS.LAB'))
    textures = lab(read2('OLTEX.LAB'))
    levels = {1: lab(read1('OLGEO.LAB')), 2: lab(read2('OLGEO.LAB'))}
    story = [(f[1], int(f[2])) for f in lines(system['OUTLAWS.RCS']) if f[0] == 'LEVEL:']
    if len(story) != 9 or len(set(k for k, _ in story)) != 9:
        raise ValueError('Expected the nine original story levels')
    for name, disc in story:
        if not re.fullmatch('[A-Z0-9_]{1,16}', name):
            raise ValueError('Bad level name')
        geo = levels[disc]
        lvt = geo[name+'.LVT']
        selected = {'WORLD.LVT': lvt, 'OBJECTS.OBT': geo[name+'.OBT']}
        aliases = {'GWTRAI~1.PCX': 'GWTRAIN1.PCX', 'GWTRAI~2.PCX': 'GWTRAIN2.PCX',
                   'LOG2.PCX': 'GW_LOG2.PCX', 'GCGRAN~2.PCX': 'GCBGRAN.PCX'}
        count = 0
        for fields in lines(lvt):
            if fields[0] in ('PALETTE:', 'CMAP:'):
                key = fields[1]+'.PCX'
                if not re.fullmatch(r'[A-Z0-9_-]+\.PCX', key):
                    raise ValueError('Bad palette')
                selected[key] = system[key]
            if fields[0] != 'TEXTURE:':
                continue
            key = aliases.get(fields[1], fields[1])
            if key.endswith('.ATX'):
                key = next((x[1] for x in lines(textures[key]) if len(x)>1 and x[0]=='TEXTURE'), '')
                if not key:
                    raise ValueError(f'Missing animation frame in {name}')
            if key not in textures:
                print(f'{name} uses DEFAULT.PCX for {key}')
                key = 'DEFAULT.PCX'
            selected[f'T{count}.PCX'] = textures[key]
            count += 1
        save(selected, out / name)
        print(f'{name} from disc {disc}, {count} textures')
    save({'OUTLAWS.RCS': system['OUTLAWS.RCS']}, out)
