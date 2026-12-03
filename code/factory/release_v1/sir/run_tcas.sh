set -e
cd /w
export MULL_CFG=/w/scripts/mull_all.yml
python3 scripts/sir_tcas_pipeline.py build /src out/tcas_xie
python3 scripts/sir_tcas_pipeline.py list /src out/tcas_xie
python3 scripts/sir_tcas_pipeline.py cov /src out/tcas_xie
python3 scripts/sir_tcas_pipeline.py clean /src out/tcas_xie
python3 scripts/sir_tcas_pipeline.py kill /src out/tcas_xie
