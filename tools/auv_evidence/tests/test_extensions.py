import json
import pytest
from tools.auv_evidence import core
from tools.auv_evidence.extensions import extend


def test_ot19_add_f03_and_unknown_aspect_preserves_history(tmp_path,monkeypatch):
    original=core.registry()
    core.write_json(tmp_path/'registry.yaml',original)
    monkeypatch.setattr(core,'CONFIG',tmp_path)
    before=core.digest(tmp_path/'registry.yaml')
    proposal=extend('AE-S3-02','源采样与接收年龄对照',recipe='safety_age')
    assert proposal['asset']['id']=='AE-S3-02-F03'
    assert core.digest(tmp_path/'registry.yaml')==before
    result=extend('AE-S3-02','源采样与接收年龄对照',recipe='safety_age',apply=True)
    assert result['asset']['id']=='AE-S3-02-F03'
    result=extend('AE-S3-02','未知新测点，仅登记',apply=True)
    assert result['asset']['id']=='AE-S3-02-F04'
    updated=core.registry()
    previous=next(e for e in original['experiments'] if e['id']=='AE-S3-02')['assets']
    current=next(e for e in updated['experiments'] if e['id']=='AE-S3-02')['assets']
    assert current[:len(previous)]==previous
    assert len(list((tmp_path/'history').glob('*.json')))==2
    assert current[-1]['recipe'] is None
