from etl.generate import generate

def test_reproducible():
    assert generate(5,42)==generate(5,42)

def test_relationships():
    t=generate(20)
    assert len(t['patients'])==len(t['plans'])==20
    assert len(t['fractions'])==sum(c[3] for c in t['courses'])
    assert all(list(w[1:])==sorted(w[1:]) for w in t['workflow'])
    assert all(0<=q[1]<=100 for q in t['patient_qa'])
