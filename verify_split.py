from industrial.config import settings
from industrial.data import load_data
from industrial.features import TARGET
from industrial.split import split

cfg = settings()
frame = load_data(cfg)
seen_ids = set()

for name, part in zip(("Train", "Validation", "Test"), split(frame, cfg), strict=True):
    ids = set(part["UDI"])
    counts = part[TARGET].value_counts()

    assert len(ids) == len(part), f"{name} contains duplicate UDI values"
    assert seen_ids.isdisjoint(ids), f"{name} overlaps an earlier partition"
    assert set(counts.index) == {0, 1}, f"{name} must contain both labels"

    seen_ids.update(ids)
    print(
        f"{name:10} UDI {min(ids)}-{max(ids)} | "
        f"rows={len(part):,} | no failure={counts[0]:,} | failure={counts[1]:,}"
    )

assert seen_ids == set(frame["UDI"]), "The split does not cover every source row"
print("PASS: All rows covered, no overlap, both labels in each partition.")