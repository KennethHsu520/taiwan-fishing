import urllib.request
from pathlib import Path

HERE = Path(__file__).parent / 'pq'
HERE.mkdir(exist_ok=True)
FB = 'https://huggingface.co/datasets/cboettig/fishbase/resolve/main/data/'
for name, url in {
    'species.parquet': FB + 'fb/v25.04/parquet/species.parquet',
    'morphdat.parquet': FB + 'fb/v25.04/parquet/morphdat.parquet',
    'slb_species.parquet': FB + 'slb/v25.04/parquet/species.parquet',
    'lite.onnx': 'https://huggingface.co/onnx-community/BiRefNet_lite-ONNX/resolve/main/onnx/model.onnx',
}.items():
    if not (HERE / name).exists():
        urllib.request.urlretrieve(url, HERE / name)
    print(name, (HERE / name).stat().st_size)
