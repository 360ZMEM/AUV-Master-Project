"""Provenance and immutable-reuse checks for the supplementary G003 audit."""
import json

import pytest

from tools.auv_evidence import audit_freshness_chain as audit,core,freshness_chain as f


@pytest.fixture
def scope(tmp_path,monkeypatch):
    monkeypatch.setattr(core,'data_root',lambda:tmp_path)
    # This test isolates artifact lifecycle; the actual CLI archives full tooling.
    monkeypatch.setattr(core,'snapshot',lambda:{'source_hashes':{}})
    return audit.create(['frozen_magnetic'])


def test_complete_original_sources_and_analysis_binding(scope):
    raw=audit.verify_raw(scope)
    for name in f.SOURCE_FILES:
        assert core.digest(scope/'original_sources'/name)==core.digest(core.ROOT/name)
    derived=audit.analyze(scope)
    assert audit.verified_analysis(scope)==derived
    assert core.read_json(derived/'observations.json')[0]['recorded_observations']==321
    assert core.read_json(derived/'analysis_manifest.json')['raw_manifest_sha256']==core.digest(scope/'raw_manifest.json')
    assert all(name in raw['files'] for name in ['scope.json','raw/frozen_magnetic.jsonl'])


@pytest.mark.parametrize('relative',[
    'raw/frozen_magnetic.jsonl','raw/frozen_magnetic.contract.json','scope.json','raw_manifest.json',
    'original_sources/'+f.LEGACY])
def test_frozen_input_tampering_is_rejected(scope,relative):
    path=scope/relative
    path.write_bytes(path.read_bytes()+b'\n')
    with pytest.raises(ValueError,match='changed'):audit.verify_raw(scope)


def test_extra_raw_file_cannot_silently_expand_denominator(scope):
    (scope/'raw/unplanned.jsonl').write_text('{}\n',encoding='utf-8')
    with pytest.raises(ValueError,match='inventory changed'):audit.verify_raw(scope)


def test_derived_tampering_rejected_before_plot_or_report(scope):
    derived=audit.analyze(scope)
    (derived/'observations.json').write_text('[]',encoding='utf-8')
    with pytest.raises(ValueError,match='sealed'):audit.report(scope)


def test_reuse_never_regenerates_raw_or_analysis(scope,monkeypatch):
    import sys
    derived=audit.analyze(scope)
    before={str(p.relative_to(scope)):core.digest(p) for folder in ('raw','derived') for p in (scope/folder).rglob('*') if p.is_file()}
    def forbidden(*args,**kwargs):raise AssertionError('reuse cannot rerun fixture or analysis')
    monkeypatch.setattr(f,'fixture',forbidden);monkeypatch.setattr(audit,'analyze',forbidden)
    def fake_plot(directory):
        out=core.revision(directory,'figures')
        core.write_json(out/'figure_manifest.json',{'figures':[{'render_check':{'text_outside_canvas':[]}}]})
        return out
    monkeypatch.setattr(audit,'plot',fake_plot)
    monkeypatch.setattr(audit,'report',lambda directory:core.revision(directory,'reports'))
    monkeypatch.setattr(core,'offline_guard',lambda:None)
    monkeypatch.setattr(sys,'argv',['audit_freshness_chain.py','--reuse',str(scope)])
    assert audit.main()==0
    assert audit.verified_analysis(scope)==derived
    assert before=={name:core.digest(scope/name) for name in before}


def test_unknown_condition_rejected_without_creating_evidence(tmp_path,monkeypatch):
    import sys
    monkeypatch.setattr(core,'data_root',lambda:tmp_path)
    monkeypatch.setattr(core,'offline_guard',lambda:None)
    monkeypatch.setattr(sys,'argv',['audit_freshness_chain.py','--scenario','invented'])
    with pytest.raises(SystemExit) as exc:audit.main()
    assert exc.value.code==2 and not list(tmp_path.iterdir())
