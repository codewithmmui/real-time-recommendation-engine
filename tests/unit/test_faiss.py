import subprocess
import sys


def test_faiss_round_trip(tmp_path) -> None:
    code = f"""from pathlib import Path
import numpy as np
from recommendation.retrieval.faiss_index import FaissItemIndex
p=Path({str(tmp_path)!r})/'items.faiss'
x=FaissItemIndex(2); x.build(np.array([[1,0],[0,1]],dtype='float32'),['a','b']); x.save(p)
assert FaissItemIndex.load(p).search(np.array([1,0]),1)[0][0]=='a'
"""
    subprocess.run([sys.executable, "-c", code], check=True)
