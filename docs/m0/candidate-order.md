# Frozen candidate order (written 2026-12-29 before any guide was opened)

Pool: hugovk top-pypi-packages, 30-day downloads, last_update 2026-12-01, saved at evals/datasets/raw/top-pypi-30d.json (top 15000).
Category assignment is by what the library is for, not by its guide. Within a category the order is pool rank. Rank in brackets.

## 1_ai_llm
1. openai (96)
2. mcp (110)
3. huggingface-hub (118)
4. tiktoken (152)
5. tokenizers (156)
6. anthropic (166)
7. google-genai (203)
8. onnxruntime (211)
9. langchain-core (214)
10. langchain (216)

## 2_data
1. numpy (18)
2. pandas (40)
3. sqlalchemy (85)
4. pyarrow (89)
5. openpyxl (101)
6. networkx (122)
7. pypdf (162)
8. xlsxwriter (182)
9. narwhals (205)
10. python-docx (235)

## 3_web_http
1. requests (8)
2. httpx (31)
3. starlette (39)
4. jinja2 (42)
5. uvicorn (43)
6. aiohttp (62)
7. fastapi (63)
8. websockets (64)
9. lxml (82)
10. beautifulsoup4 (112)
11. flask (186)

## 4_dev_cli
1. pydantic (16)
2. click (19)
3. pytest (24)
4. python-dotenv (34)
5. rich (55)
6. tqdm (73)
7. ruff (80)
8. tenacity (87)
9. typer (115)
10. tabulate (154)

## 5_sci_ml
1. pillow (41)
2. scipy (86)
3. fonttools (130)
4. scikit-learn (158)
5. joblib (167)
6. matplotlib (170)
7. sympy (193)

Not candidates (no standalone quickstart or only a transitive dependency): certifi, idna, urllib3, six, typing-extensions, packaging, setuptools, pip, wheel, and similar plumbing. Cloud SDKs (boto3, botocore, google-cloud-*, azure-*) are skipped: they need a cloud account.
