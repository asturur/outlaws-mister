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
    objects = {1: lab(read1("OLOBJ.LAB")), 2: lab(read2("OLOBJ.LAB"))}
    levels = {1: lab(read1('OLGEO.LAB')), 2: lab(read2('OLGEO.LAB'))}
    story = [(f[1], int(f[2])) for f in lines(system['OUTLAWS.RCS']) if f[0] == 'LEVEL:']
    if len(story) != 9 or len(set(k for k, _ in story)) != 9:
        raise ValueError('Expected the nine original story levels')
    sounds = lab(read2('OLSFX.LAB'))
    resources = {'LOCAL.MSG': system['LOCAL.MSG'], 'OUTLAWS.RCS': system['OUTLAWS.RCS']}
    for name, disc in story:
        if not re.fullmatch('[A-Z0-9_]{1,16}', name):
            raise ValueError('Bad level name')
        geo = levels[disc]
        lvt = geo[name+'.LVT']
        selected = {'WORLD.LVT': lvt, 'OBJECTS.OBT': geo[name+'.OBT']}
        for ext in ('INF', 'ITM', 'MSC'):
            selected['WORLD.'+ext] = geo[name+'.'+ext]
        for fields in lines(selected['WORLD.INF']):
            if fields[0] == 'SOUND:' and len(fields) == 3:
                wav = fields[2].replace('.WAV.WAV', '.WAV')
                if re.fullmatch(r'[A-Z0-9_-]+\.WAV', wav) and wav in sounds:
                    resources[wav] = sounds[wav]
        actors(objects[disc], selected['OBJECTS.OBT'], selected, sounds, resources)
        aliases = {'GWTRAI~1.PCX': 'GWTRAIN1.PCX', 'GWTRAI~2.PCX': 'GWTRAIN2.PCX',
                   'LOG2.PCX': 'GW_LOG2.PCX', 'GCGRAN~2.PCX': 'GCBGRAN.PCX'}
        count = 0
        programs = []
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
                script = list(lines(textures[key]))
                key = ''
                programs.append(f'ANIM {count}')
                for row in script:
                    op = row[0]
                    if op in ('ATX','INST'):
                        continue
                    if op == 'TEXTURE':
                        if not key:
                            key = row[1]
                        frame = f'A{count}_{len(programs)}.PCX'
                        selected[frame] = textures[row[1]]
                        programs.append(f'FRAME {frame}')
                    elif op == 'START_SOUND':
                        wav = row[-1]+'.WAV'
                        if re.fullmatch(r'[A-Z0-9_-]+\.WAV', wav) and wav in sounds:
                            resources[wav] = sounds[wav]
                        else:
                            wav = '-'
                        programs.append('SOUND '+wav)
                    elif op in ('RATE','GOTO'):
                        programs.append(f'{op} {int(row[-1])}')
                    elif op == 'STOP':
                        programs.append('STOP')
                    else:
                        raise ValueError(f'Unexpected ATX instruction {op}')
                if not key:
                    raise ValueError(f'Missing animation frame in {name}')
            if key not in textures:
                print(f'{name} uses DEFAULT.PCX for {key}')
                key = 'DEFAULT.PCX'
            selected[f'T{count}.PCX'] = textures[key]
            count += 1
        selected['ANIM.TXT'] = ('\n'.join(programs)+'\n').encode('ascii')
        save(selected, out / name)
        print(f'{name} from disc {disc}, {count} textures')
    save(resources, out)


def actors(archive, placements, selected, sounds, resources):
    """Join OBT types to their ITM-defined sprite, pickup and USE_ID."""
    def fields(key):
        return {f[-2]: f[-1] for f in lines(archive.get(key+'.ITM', b'')) if len(f) in (2, 3)}

    def sound(spec, field):
        name = spec.get(field, '-')
        if name in sounds and re.fullmatch(r'[A-Z0-9_-]+\.WAV', name):
            resources[name] = sounds[name]
            return name
        return '-'

    definitions, loot, profiles, pickup_messages = [], [], [], []
    names = {f[1] for f in lines(placements) if f[0] == 'NAME:'}
    drops = {fields(name).get('DROP_ITEM', '') for name in names}
    for name in sorted(names | {f[:-4] for f in drops if f.endswith('.ITM')}):
        if not re.fullmatch('[A-Z0-9_]{1,16}', name):
            continue
        spec = fields(name)
        anim = spec.get('ANIM', '')
        if not re.fullmatch(r'[A-Z0-9_]+\.(NWX|3DO)', anim) or anim not in archive:
            continue
        func = spec.get('FUNC', '')
        if anim.endswith('.3DO') and name not in ('GDYNAM','GKNIFE'):
            continue
        if func == 'BGY_NEW':
            kind = 'GUNMAN'
        elif func in ('INV_GROUNDOBJECT', 'INV_INSTANTGROUNDOBJECT', 'INV_GSHERIFFSTAR','SHOT_PROJECTILEDISPATCH'):
            kind = 'PICKUP'
        elif func in ('SLIM_NEW','SANCHEZ_NEW','BLOODEYE_NEW','FARMER_NEW','BUCKSHOT_NEW',
                      'SIMMS_NEW','DRDEATH_NEW','MARY_NEW','TWOFEATHERS_NEW','BOB_NEW'):
            kind = 'BOSS'
        elif func in ('NULL', 'INV_OBJECT', 'CHICKEN_NEW', 'CIVILIAN_NEW'):
            kind = 'SCENERY'
        else:
            continue
        pickup = spec.get('PICKUP', spec.get('PICKUP1', '-'))
        use = fields(pickup).get('USE_ID', '0')
        data = (name, kind, anim, spec.get('HEALTH','2'), use, pickup,
                spec.get('COUNT', spec.get('COUNT1','1')), spec.get('HEALTH_B','0'))
        if name in names:
            definitions.append(' '.join(data))
        if kind == 'PICKUP':
            message = spec.get('PICKUP_MSG', spec.get('PICKUP_MSG1', ''))
            if message.isdecimal():
                pickup_messages.append(f'{name} {message}')
            extras = []
            for slot in ('1', '2'):
                if 'PICKUP' in spec and 'PICKUP'+slot in spec:
                    extras.extend((spec['PICKUP'+slot], spec.get('COUNT'+slot, '1')))
            loot.append(' '.join((*data, *extras)))
        if kind in ('GUNMAN', 'BOSS'):
            drop = spec.get('DROP_ITEM', '')
            profiles.append(' '.join((name, drop[:-4] if drop.endswith('.ITM') else '-',
                                      spec.get('AGGRESSIVENESS','2'), spec.get('SHOOT_TIMER_TIME','0'),
                                      spec.get('DAMAGE','2'), sound(spec,'SHOOT_SOUND'),
                                      sound(spec,'HIT_SOUND'), sound(spec,'DIE_SOUND'))))
        if anim.endswith('.NWX'):
            selected[anim] = archive[anim]
    selected['PICKUPS.TXT'] = ('\n'.join(pickup_messages)+'\n').encode('ascii')
    selected['LOOT.TXT'] = ('\n'.join(loot)+'\n').encode('ascii')
    selected['COMBAT.TXT'] = ('\n'.join(profiles)+'\n').encode('ascii')
    selected['ACTORS.TXT'] = ('\n'.join(definitions)+'\n').encode('ascii')
