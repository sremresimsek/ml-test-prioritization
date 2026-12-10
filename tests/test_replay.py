import pandas as pd
import pytest
from pandas.testing import assert_frame_equal
from src.predict import prioritize_tests
from src.replay import parse_history, parse_candidates, split_replay, evaluate_replay, synthetic_history, read_public_abb


def test_both_csv_separators():
    raw = synthetic_history()
    for sep in (',',';'):
        assert_frame_equal(parse_history(raw.to_csv(index=False, sep=sep).encode()), parse_history(raw.to_csv(index=False).encode()))


def test_replay_no_label_leakage():
    raw = synthetic_history()
    past, candidates, labels = split_replay(raw, 282)
    assert past.Cycle.max() == 281
    assert 'Verdict' not in candidates
    changed = raw.copy(); changed.loc[changed.Cycle == 282, 'Verdict'] ^= 1
    p2,c2,l2 = split_replay(changed, 282)
    assert_frame_equal(past,p2); assert_frame_equal(candidates,c2)
    a = prioritize_tests(past,candidates,'Historical Failure Rate')
    b = prioritize_tests(p2,c2,'Historical Failure Rate')
    assert_frame_equal(a,b)
    assert not labels.equals(l2)


def test_replay_first_execution():
    raw = synthetic_history()
    raw = pd.concat([raw, pd.DataFrame({'Id':[13],'Name':[10],'Cycle':[282],'Verdict':[0]})])
    past,candidates,labels = split_replay(raw,282)
    assert len(candidates)==4 and labels.loc[labels.Name==10,'Verdict'].item()==1


def test_replay_evaluation_and_no_failures():
    past,candidates,labels=split_replay(synthetic_history(),282)
    ranked=prioritize_tests(past,candidates,'Historical Failure Rate')
    metrics,observed=evaluate_replay(ranked,labels)
    assert metrics == {'cutoff':1,'failures':1,'detected':1,'recall':1.0,'first_failure':1}
    assert 'Verdict' not in ranked and 'Verdict' in observed
    empty=labels.assign(Verdict=0)
    assert evaluate_replay(ranked,empty)[0]['recall'] is None
    with pytest.raises(ValueError): evaluate_replay(ranked,labels.iloc[:-1])


def test_custom_candidates_reject_outcomes():
    past,_,_=split_replay(synthetic_history(),282)
    with pytest.raises(ValueError): parse_candidates(b'Name,Cycle,Verdict\n10,282,1\n',past)


def test_invalid_abb_source(tmp_path):
    path=tmp_path/'bad.csv'; synthetic_history().to_csv(path,index=False)
    with pytest.raises(ValueError, match='expected source counts'): read_public_abb(path)
