"""Append IDs without renaming or removing previously registered assets."""
import json
from pathlib import Path
import uuid

from . import core


def extend(eid,aspect,*,kind='F',apply=False,recipe=None):
    if not aspect.strip() or kind not in 'FTPV':
        raise ValueError('aspect and valid asset kind required')
    if recipe not in {None,'safety_age'}:
        raise ValueError('unknown recipe; register a planned aspect without inventing a plot')
    if recipe=='safety_age' and (eid!='AE-S3-02' or kind!='F'):
        raise ValueError('safety_age recipe belongs to AE-S3-02 figures only')
    data=core.registry()
    e=next(e for e in data['experiments'] if e['id']==eid)
    number=max([int(a['id'][-2:]) for a in e['assets'] if a['kind']==kind]or[0])+1
    asset={'id':f'{eid}-{kind}{number:02d}','kind':kind,'title':aspect,'recipe':recipe,'status':'PLANNED'}
    proposal={'experiment_id':eid,'asset':asset,'dry_run':not apply,'existing_ids_preserved':True}
    if not apply:
        return proposal
    path=core.CONFIG/'registry.yaml'
    lock=path.with_suffix('.lock')
    with lock.open('x') as stream:
        stream.write('registry extension in progress\n')
    try:
        # Fail rather than silently merge concurrent edits against stale input.
        original=core.read_json(path)
        if original!=data:
            raise ValueError('registry changed; retry proposal from current state')
        archive=core.CONFIG/'history'/f'registry-{core.digest(path)}.json'
        if not archive.exists():
            core.write_json(archive,original)
        e['assets'].append(asset)
        temporary=path.with_name(path.name+f'.{uuid.uuid4().hex}.ae-tmp')
        core.write_json(temporary,data)
        temporary.replace(path)
    finally:
        lock.unlink()
    proposal['registry_path']=str(path)
    return proposal
