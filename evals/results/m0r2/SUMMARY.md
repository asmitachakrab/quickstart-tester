# M0 B0 results (mechanical; labelling is separate)

| guide | status a1/a2 | steps | install | reproduced | single | other |
|---|---|---|---|---|---|---|
| accelerate | ok/ok | 12 | install_page | 8 | 0 | 0 |
| agent-client-protocol | ok/ok | 5 | guide | 3 | 0 | 0 |
| aiofiles | ok/ok | 9 | guide | 7 | 0 | 0 |
| black | ok/ok | 4 | DEVIATION_no_install_command_found | 3 | 0 | 0 |
| claude-agent-sdk | ok/ok | 17 | guide | 0 | 0 | 0 |
| datasets | ok/ok | 50 | guide | 18 | 0 | 1 |
| duckdb | ok/ok | 19 | install_page | 5 | 0 | 0 |
| fastmcp | ok/ok | 9 | install_page | 1 | 0 | 0 |
| gunicorn | ok/ok | 11 | guide | 1 | 0 | 0 |
| markdown | ok/ok | 2 | guide | 1 | 0 | 0 |
| numba | ok/ok | 5 | guide | 2 | 0 | 0 |
| plotly | ok/ok | 12 | guide | 7 | 0 | 0 |
| python-pptx | ok/ok | 8 | install_page | 2 | 0 | 0 |
| safetensors | ok/ok | 4 | guide | 3 | 0 | 0 |
| shapely | ok/ok | 18 | guide | 0 | 0 | 1 |
| sqlglot | ok/ok | 34 | guide | 15 | 0 | 0 |
| sqlparse | ok/ok | 16 | guide | 2 | 0 | 2 |
| structlog | ok/ok | 21 | guide | 0 | 0 | 5 |
| tornado | ok/ok | 2 | guide | 0 | 0 | 0 |
| xlrd | ok/ok | 3 | guide | 2 | 0 | 0 |

## Candidate failures

- **accelerate** `g0#1` reproduced (fail/fail): `g0#1|fail|subprocess.CalledProcessError: Command '['<path>', 'path_to_script.py', '--args_for_the_script']' returned non-zero exit status N.` first line: `['accelerate launch path_to_script.py --args_for_the_script']`
- **accelerate** `g0#2` reproduced (fail/fail): `g0#2|SyntaxError|invalid syntax (<guide>, line N)` first line: `['+ from accelerate import Accelerator']`
- **accelerate** `g0#5` reproduced (fail/fail): `g0#5|NameError|name 'model' is not defined` first line: `['model, optimizer, train_dataloader, lr_scheduler = accelerator.prepare(']`
- **accelerate** `g0#6` reproduced (fail/fail): `g0#6|NameError|name 'loss' is not defined` first line: `['accelerator.backward(loss)']`
- **accelerate** `g0#7` reproduced (fail/fail): `g0#7|NameError|name 'validation_dataloader' is not defined` first line: `['validation_dataloader = accelerator.prepare(validation_dataloader)']`
- **accelerate** `g0#8` reproduced (fail/fail): `g0#8|NameError|name 'validation_dataloader' is not defined` first line: `['for inputs, targets in validation_dataloader:']`
- **accelerate** `g0#9` reproduced (fail/fail): `g0#9|ModuleNotFoundError|No module named 'transformers'` first line: `['from accelerate import init_empty_weights']`
- **accelerate** `g0#10` reproduced (fail/fail): `g0#10|NameError|name 'model' is not defined` first line: `['from accelerate import load_checkpoint_and_dispatch']`
- **agent-client-protocol** `g0#1` reproduced (fail/fail): `g0#1|fail|python: can't open file '<path>': [Errno N] No such file or directory` first line: `['python examples/echo_agent.py']`
- **agent-client-protocol** `g0#3` reproduced (fail/fail): `g0#3|ConnectionError|Connection closed` first line: `['import asyncio']`
- **agent-client-protocol** `g0#4` reproduced (fail/fail): `g0#4|UnsupportedOperation|fileno` first line: `['import asyncio']`
- **aiofiles** `g0#0` reproduced (fail/fail): `g0#0|SyntaxError|'async with' outside async function (<guide>, line N)` first line: `["async with aiofiles.open('filename', mode='r') as f:"]`
- **aiofiles** `g0#1` reproduced (fail/fail): `g0#1|SyntaxError|'async with' outside async function (<guide>, line N)` first line: `["async with aiofiles.open('filename') as f:"]`
- **aiofiles** `g0#2` reproduced (fail/fail): `g0#2|SyntaxError|'async with' outside async function (<guide>, line N)` first line: `["async with aiofiles.tempfile.TemporaryFile('wb') as f:"]`
- **aiofiles** `g0#3` reproduced (fail/fail): `g0#3|SyntaxError|'await' outside function (<guide>, line N)` first line: `['from aiofiles.pathlib import Path']`
- **aiofiles** `g0#5` reproduced (fail/fail): `g0#5|SyntaxError|'async with' outside async function (<guide>, line N)` first line: `["async with aiofiles.tempfile.NamedTemporaryFile('wb+') as f:"]`
- **aiofiles** `g0#6` reproduced (fail/fail): `g0#6|SyntaxError|'await' outside function (<guide>, line N)` first line: `['from aiofiles.pathlib import Path']`
- **aiofiles** `g0#7` reproduced (fail/fail): `g0#7|NameError|name 'aiofiles' is not defined` first line: `['aiofiles.threadpool.wrap.register(mock.MagicMock)(']`
- **black** `g0#0` reproduced (fail/fail): `g0#0|SyntaxError|invalid syntax (<guide>, line N)` first line: `['black --code "x =   {  \'a\':1,\'b\':2 }"']`
- **black** `g0#1` reproduced (fail/fail): `g0#1|SyntaxError|invalid syntax (<guide>, line N)` first line: `['black {source_file_or_directory}...']`
- **black** `g0#2` reproduced (fail/fail): `g0#2|fail|Error: Invalid value for 'SRC ...': Path '{source_file_or_directory}...' does not exist.` first line: `['python -m black {source_file_or_directory}...']`
- **datasets** `g0#5` reproduced (fail/fail): `g0#5|ModuleNotFoundError|No module named 'transformers'` first line: `['from transformers import AutoModelForAudioClassification, AutoFeatureExtractor']`
- **datasets** `g0#6` reproduced (fail/fail): `g0#6|NameError|name 'AutoModelForAudioClassification' is not defined` first line: `['model = AutoModelForAudioClassification.from_pretrained("facebook/wav2vec2-base")']`
- **datasets** `g0#7` reproduced (fail/fail): `g0#7|NameError|name 'AutoFeatureExtractor' is not defined` first line: `['feature_extractor = AutoFeatureExtractor.from_pretrained("facebook/wav2vec2-base")']`
- **datasets** `g0#9` reproduced (fail/fail): `g0#9|RuntimeError|Could not load libtorchcodec. Likely causes:` first line: `['dataset[0]["audio"]']`
- **datasets** `g0#11` reproduced (fail/fail): `g0#11|RuntimeError|Could not load libtorchcodec. Likely causes:` first line: `['dataset = dataset.map(preprocess_function, batched=True)']`
- **datasets** `g0#14` reproduced (fail/fail): `g0#14|ValueError|Columns ['input_values'] not in the dataset. Current columns in the dataset: ['path', 'audio', 'transcription', 'english_tr` first line: `['dataset.set_format(type="torch", columns=["input_values", "labels"])']`
- **datasets** `g0#16` reproduced (fail/fail): `g0#16|ModuleNotFoundError|No module named 'tensorflow'` first line: `['import tensorflow as tf']`
- **datasets** `g0#17` reproduced (fail/fail): `g0#17|NameError|name 'model' is not defined` first line: `['tf_dataset = model.prepare_tf_dataset(']`
- **datasets** `g0#21` reproduced (fail/fail): `g0#21|ModuleNotFoundError|No module named 'torchvision'` first line: `['from torchvision.transforms import Compose, ColorJitter, ToTensor']`
- **datasets** `g0#22` reproduced (fail/fail): `g0#22|NameError|name 'Compose' is not defined` first line: `['jitter = Compose(']`
- **datasets** `g0#34` reproduced (fail/fail): `g0#34|NameError|name 'model' is not defined` first line: `['tf_dataset = model.prepare_tf_dataset(']`
- **datasets** `g0#37` reproduced (fail/fail): `g0#37|ModuleNotFoundError|No module named 'transformers'` first line: `['from transformers import AutoModelForSequenceClassification, AutoTokenizer']`
- **datasets** `g0#38` reproduced (fail/fail): `g0#38|NameError|name 'AutoModelForSequenceClassification' is not defined` first line: `['model = AutoModelForSequenceClassification.from_pretrained("bert-base-uncased")']`
- **datasets** `g0#39` reproduced (fail/fail): `g0#39|NameError|name 'AutoTokenizer' is not defined` first line: `['tokenizer = AutoTokenizer.from_pretrained("bert-base-uncased")']`
- **datasets** `g0#41` reproduced (fail/fail): `g0#41|NameError|name 'tokenizer' is not defined` first line: `['dataset = dataset.map(encode, batched=True)']`
- **datasets** `g0#42` output_mismatch (output_mismatch/output_mismatch): `` first line: `['dataset[0]']`
- **datasets** `g0#45` reproduced (fail/fail): `g0#45|ValueError|Column name ['input_ids', 'attention_mask', 'token_type_ids'] not in the dataset. Current columns in the dataset: ['sentenc` first line: `['dataset = dataset.select_columns(["input_ids", "token_type_ids", "attention_mask", "labels"])']`
- **datasets** `g0#48` reproduced (fail/fail): `g0#48|ModuleNotFoundError|No module named 'tensorflow'` first line: `['import tensorflow as tf']`
- **datasets** `g0#49` reproduced (fail/fail): `g0#49|NameError|name 'model' is not defined` first line: `['tf_dataset = model.prepare_tf_dataset(']`
- **duckdb** `g0#2` reproduced (fail/fail): `g0#2|IOException|IO Error: No files found that match the pattern "example.csv"` first line: `['import duckdb']`
- **duckdb** `g0#3` reproduced (fail/fail): `g0#3|ModuleNotFoundError|No module named 'pandas'` first line: `['import duckdb']`
- **duckdb** `g0#4` reproduced (fail/fail): `g0#4|ModuleNotFoundError|No module named 'polars'` first line: `['import duckdb']`
- **duckdb** `g0#5` reproduced (fail/fail): `g0#5|ModuleNotFoundError|No module named 'pyarrow'` first line: `['import duckdb']`
- **duckdb** `g0#6` reproduced (fail/fail): `g0#6|ModuleNotFoundError|No module named 'numpy'` first line: `['import duckdb']`
- **fastmcp** `g0#6` reproduced (fail/fail): `g0#6|RuntimeError|Client failed to connect: All connection attempts failed` first line: `['import asyncio']`
- **gunicorn** `g0#5` reproduced (fail/fail): `g0#5|fail|[N-N-N N:N:N +N] [N] [ERROR] Reason: Worker failed to boot.` first line: `['gunicorn myproject.wsgi']`
- **markdown** `g0#1` reproduced (fail/fail): `g0#1|NameError|name 'your_text_string' is not defined` first line: `['import markdown']`
- **numba** `g0#2` reproduced (fail/fail): `g0#2|ModuleNotFoundError|No module named 'pandas'` first line: `['from numba import jit']`
- **numba** `g0#4` reproduced (fail/fail): `g0#4|SyntaxError|invalid decimal literal (<guide>, line N)` first line: `['Elapsed (with compilation) = 0.33030009269714355s']`
- **plotly** `g0#3` reproduced (timeout/timeout): `g0#3|timeout|` first line: `['jupyter lab']`
- **plotly** `g0#4` reproduced (fail/fail): `g0#4|NotImplementedError|Pandas installation is required if no dataframe is provided.` first line: `['import plotly.express as px']`
- **plotly** `g0#5` reproduced (fail/fail): `g0#5|NotImplementedError|Pandas installation is required if no dataframe is provided.` first line: `['import plotly.express as px']`
- **plotly** `g0#7` reproduced (timeout/timeout): `g0#7|timeout|` first line: `['jupyter notebook']`
- **plotly** `g0#8` reproduced (fail/fail): `g0#8|NotImplementedError|Pandas installation is required if no dataframe is provided.` first line: `['import plotly.express as px']`
- **plotly** `g0#9` reproduced (fail/fail): `g0#9|NotImplementedError|Pandas installation is required if no dataframe is provided.` first line: `['import plotly.express as px']`
- **plotly** `g0#11` reproduced (fail/fail): `g0#11|ModuleNotFoundError|No module named 'dash'` first line: `['import plotly.graph_objects as go # or plotly.express as px']`
- **python-pptx** `g0#3` reproduced (fail/fail): `g0#3|FileNotFoundError|[Errno N] No such file or directory: 'monty-truth.png'` first line: `['from pptx import Presentation']`
- **python-pptx** `g0#6` reproduced (fail/fail): `g0#6|NameError|name 'path_to_presentation' is not defined` first line: `['from pptx import Presentation']`
- **safetensors** `g0#1` reproduced (fail/fail): `g0#1|FileNotFoundError|No such file or directory: model.safetensors` first line: `['from safetensors import safe_open']`
- **safetensors** `g0#2` reproduced (fail/fail): `g0#2|FileNotFoundError|No such file or directory: model.safetensors` first line: `['from safetensors import safe_open']`
- **safetensors** `g0#3` reproduced (fail/fail): `g0#3|ModuleNotFoundError|No module named 'torch'` first line: `['import torch']`
- **shapely** `g0#9` output_mismatch (output_mismatch/output_mismatch): `` first line: `['pip install shapely']`
- **sqlglot** `g0#2` reproduced (fail/fail): `g0#2|fail|make: *** No rule to make target 'install'.  Stop.` first line: `['make install']`
- **sqlglot** `g0#3` reproduced (fail/fail): `g0#3|fail|make: *** No rule to make target 'install-dev'.  Stop.` first line: `['make install-dev']`
- **sqlglot** `g0#9` reproduced (fail/fail): `g0#9|ParseError|Expecting ). Line N, Col: N.` first line: `['import sqlglot']`
- **sqlglot** `g0#10` reproduced (fail/fail): `g0#10|SyntaxError|unmatched ')' (<guide>, line N)` first line: `['sqlglot.errors.ParseError: Expecting ). Line 1, Col: 34.']`
- **sqlglot** `g0#14` reproduced (fail/fail): `g0#14|UnsupportedError|Argument 'accuracy' is not supported for expression 'ApproxDistinct' when targeting Hive.` first line: `['import sqlglot']`
- **sqlglot** `g0#15` reproduced (fail/fail): `g0#15|SyntaxError|invalid syntax (<guide>, line N)` first line: `["sqlglot.errors.UnsupportedError: Argument 'accuracy' is not supported for expression 'ApproxDistinct' when targeting Hive."]`
- **sqlglot** `g0#22` reproduced (fail/fail): `g0#22|NameError|name 'Select' is not defined` first line: `['Select(']`
- **sqlglot** `g0#24` reproduced (fail/fail): `g0#24|NameError|name 'Remove' is not defined` first line: `['[']`
- **sqlglot** `g0#26` reproduced (fail/fail): `g0#26|SyntaxError|invalid syntax (<guide>, line N)` first line: `["<class '__main__.Custom'>"]`
- **sqlglot** `g0#28` reproduced (fail/fail): `g0#28|SyntaxError|invalid syntax (<guide>, line N)` first line: `['user_id price']`
- **sqlglot** `g0#29` reproduced (fail/fail): `g0#29|fail|make: *** No rule to make target 'docs-serve'.  Stop.` first line: `['make docs-serve']`
- **sqlglot** `g0#30` reproduced (fail/fail): `g0#30|SyntaxError|invalid syntax (<guide>, line N)` first line: `['make style   # Format, lint, and type-check']`
- **sqlglot** `g0#31` reproduced (fail/fail): `g0#31|SyntaxError|invalid syntax (<guide>, line N)` first line: `['make bench            # Run parsing, transpilation, and optimization benchmarks']`
- **sqlglot** `g0#32` reproduced (fail/fail): `g0#32|ModuleNotFoundError|No module named 'setuptools'` first line: `['from setuptools import setup']`
- **sqlglot** `g0#33` reproduced (fail/fail): `g0#33|ValueError|Unknown dialect 'mydb'.` first line: `['from sqlglot import transpile']`
- **sqlparse** `g0#8` output_mismatch (output_mismatch/output_mismatch): `` first line: `['parsed']`
- **sqlparse** `g0#10` output_mismatch (output_mismatch/output_mismatch): `` first line: `['stmt.tokens']`
- **sqlparse** `g0#14` reproduced (fail/fail): `g0#14|fail|make: *** No rule to make target 'test'.  Stop.` first line: `['make test']`
- **sqlparse** `g0#15` reproduced (fail/fail): `g0#15|fail|make: *** No rule to make target 'lint'.  Stop.` first line: `['make lint']`
- **structlog** `g0#3` output_mismatch (output_mismatch/output_mismatch): `` first line: `['log.info("hello, %s!", "world", key="value!", more_than_strings=[1, 2, 3])']`
- **structlog** `g0#9` output_mismatch (output_mismatch/output_mismatch): `` first line: `['structlog.get_logger().info("something")']`
- **structlog** `g0#13` output_mismatch (output_mismatch/output_mismatch): `` first line: `['structlog.get_logger().info("hi")']`
- **structlog** `g0#19` output_mismatch (output_mismatch/output_mismatch): `` first line: `['logger.info("Loop isn\'t running yet, but we can log!")']`
- **structlog** `g0#20` output_mismatch (output_mismatch/output_mismatch): `` first line: `['asyncio.run(f())']`
- **xlrd** `g0#1` reproduced (fail/fail): `g0#1|FileNotFoundError|[Errno N] No such file or directory: 'myfile.xls'` first line: `['import xlrd']`
- **xlrd** `g0#2` reproduced (fail/fail): `g0#2|fail|python: can't open file '<path>': [Errno N] No such file or directory` first line: `['python PYDIR/scripts/runxlrd.py 3rows *blah*.xls']`
