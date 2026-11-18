"""Freeze implemented fields/metrics/plot columns into the existing registry."""
from pathlib import Path
import sys
import uuid

sys.path.insert(0,str(Path(__file__).resolve().parents[2]))
from tools.auv_evidence import core,stages
from tools.auv_evidence.ledger import FORMULAS
from tools.auv_evidence.metrics import safety_metrics
from tools.auv_evidence.safety import fixture
from tools.auv_evidence.semantic_tables import register_contract as register_semantic_contract


def main():
    core.offline_guard()
    path=core.CONFIG/'registry.yaml'
    data=core.registry()
    for e in data['experiments']:
        eid=e['id']
        e['common_fields']=list(core.COMMON)
        e['field_contract']=stages.CONTRACTS.get(eid,{})
        e['metric_definition']=FORMULAS.get(eid,'BLOCKED_CODE; preserve experiment plan, no fabricated numeric definition')
        metrics={}
        if eid=='AE-S3-02':
            rows,events=fixture()
            metrics,_=safety_metrics(rows,events)
            e['field_contract']={'sample_age_ms':'ms; synthetic exact clock mapping','receive_age_ms':'ms; local monotonic age',
                                 'autonomy_allowed':'bool; observed pure-core result','command_percent':'percent',
                                 'feedback_value':'null without independent measurement','feedback_kind':'explicit enum'}
        elif eid in stages.CONTRACTS:
            rows,_,config=stages.fixtures(eid)
            _,metrics=stages.analyze(eid,rows,config)
        e['metric_ids']=[f'{eid}-{k}' for k in metrics]
        if eid=='AE-S4-03':
            from tools.auv_evidence.spatial_reference import register_contract
            register_contract(e)
        if eid=='AE-S0-02':
            from tools.auv_evidence.protocol_table import register_contract
            register_contract(e)
        register_semantic_contract(e)
        e['implementation_scope']='OFFLINE_RECIPE' if metrics else 'BLOCKED_CODE'
        for a in e['assets']:
            if a['kind']=='F':
                recipe=stages.RECIPES.get(a['id'])
                a['recipe_columns']=[recipe[0],[list(series) for series in recipe[1]]] if recipe else None
                if eid=='AE-S3-02':
                    a['recipe_columns']=['t_ns','sample_age_ms','receive_age_ms','autonomy_allowed','command_percent','feedback_value']
    data['contract_revision']='1.8.3'
    if data==core.read_json(path):
        print('registry contracts already frozen')
        return
    archive=core.CONFIG/'history'/f'registry-{core.digest(path)}.json'
    if not archive.exists():
        core.write_json(archive,core.read_json(path))
    temp=path.with_name(path.name+f'.{uuid.uuid4().hex}.ae-tmp')
    core.write_json(temp,data)
    temp.replace(path)
    print(f'frozen {len(data["experiments"])} experiments; original assets preserved')


if __name__=='__main__':
    main()
