# M0 B0 results (mechanical; labelling is separate)

| guide | status a1/a2 | steps | install | reproduced | single | other |
|---|---|---|---|---|---|---|
| click | ok/ok | 12 | guide | 4 | 0 | 0 |
| httpx | ok/ok | 92 | install_page | 11 | 0 | 13 |
| matplotlib | ok/ok | 25 | install_page | 0 | 0 | 0 |
| numpy | ok/ok | 260 | install_page | 8 | 0 | 20 |
| onnxruntime | ok/ok | 22 | guide | 17 | 0 | 0 |
| openpyxl | ok/ok | 55 | guide | 51 | 0 | 0 |
| pandas | ok/ok | 10 | install_page | 0 | 0 | 2 |
| pillow | ok/ok | 39 | install_page | 29 | 0 | 0 |
| pyarrow | ok/ok | 19 | install_page | 0 | 0 | 0 |
| pydantic | ok/ok | 3 | install_page_text | 3 | 0 | 0 |
| pytest | ok/ok | 15 | guide | 0 | 0 | 1 |
| python-dotenv | ok/ok | 2 | guide | 0 | 0 | 0 |
| requests | ok/ok | 95 | install_page | 10 | 0 | 13 |
| scikit-learn | ok/ok | 41 | install_page | 0 | 0 | 0 |
| sqlalchemy | ok/ok | 34 | install_page | 4 | 0 | 10 |
| starlette | ok/ok | 6 | guide | 0 | 0 | 0 |
| sympy | ok/ok | 79 | install_page | 0 | 0 | 7 |
| tiktoken | ok/ok | 6 | guide | 3 | 0 | 0 |
| tokenizers | ok/ok | 27 | DEVIATION_no_install_command_found | 21 | 0 | 0 |
| uvicorn | ok/ok | 10 | guide | 2 | 0 | 0 |

## Candidate failures

- **click** `g0#3` reproduced (fail/fail): `g0#3|fail|python: can't open file '<path>': [Errno N] No such file or directory` first line: `['python hello.py']`
- **click** `g0#4` reproduced (fail/fail): `g0#4|fail|python: can't open file '<path>': [Errno N] No such file or directory` first line: `['python hello.py --help']`
- **click** `g0#7` reproduced (fail/fail): `g0#7|SystemExit|N` first line: `["if __name__ == '__main__':"]`
- **click** `g0#11` reproduced (fail/fail): `g0#11|fail|python: can't open file '<path>': [Errno N] No such file or directory` first line: `['python hello.py --help']`
- **httpx** `g0#10` output_mismatch (output_mismatch/output_mismatch): `` first line: `['r.url']`
- **httpx** `g0#15` output_mismatch (output_mismatch/output_mismatch): `` first line: `['r.text']`
- **httpx** `g0#16` output_mismatch (output_mismatch/output_mismatch): `` first line: `['r.encoding']`
- **httpx** `g0#17` output_mismatch (output_mismatch/output_mismatch): `` first line: `['r.encoding']`
- **httpx** `g0#18` output_mismatch (output_mismatch/output_mismatch): `` first line: `['r.text']`
- **httpx** `g0#19` reproduced (fail/fail): `g0#19|ValueError|Setting encoding after `text` has been accessed is not allowed.` first line: `["r.encoding = 'ISO-8859-1'"]`
- **httpx** `g0#20` output_mismatch (output_mismatch/output_mismatch): `` first line: `['r.content']`
- **httpx** `g0#21` reproduced (fail/fail): `g0#21|ModuleNotFoundError|No module named 'PIL'` first line: `['from PIL import Image']`
- **httpx** `g0#23` reproduced (fail/fail): `g0#23|NameError|name 'Image' is not defined` first line: `['i = Image.open(BytesIO(r.content))']`
- **httpx** `g0#25` output_mismatch (output_mismatch/output_mismatch): `` first line: `['r.json()']`
- **httpx** `g0#31` output_mismatch (output_mismatch/output_mismatch): `` first line: `['print(r.text)']`
- **httpx** `g0#35` reproduced (fail/fail): `g0#35|FileNotFoundError|[Errno N] No such file or directory: 'report.xls'` first line: `["with open('report.xls', 'rb') as report_file:"]`
- **httpx** `g0#36` output_mismatch (output_mismatch/output_mismatch): `` first line: `['print(r.text)']`
- **httpx** `g0#37` reproduced (fail/fail): `g0#37|FileNotFoundError|[Errno N] No such file or directory: 'report.xls'` first line: `["with open('report.xls', 'rb') as report_file:"]`
- **httpx** `g0#38` output_mismatch (output_mismatch/output_mismatch): `` first line: `['print(r.text)']`
- **httpx** `g0#40` reproduced (fail/fail): `g0#40|FileNotFoundError|[Errno N] No such file or directory: 'report.xls'` first line: `["with open('report.xls', 'rb') as report_file:"]`
- **httpx** `g0#41` output_mismatch (output_mismatch/output_mismatch): `` first line: `['print(r.text)']`
- **httpx** `g0#44` output_mismatch (output_mismatch/output_mismatch): `` first line: `['print(r.text)']`
- **httpx** `g0#52` reproduced (fail/fail): `g0#52|HTTPStatusError|Client error 'N Not Found' for url 'http<path>'` first line: `['not_found.raise_for_status()']`
- **httpx** `g0#54` reproduced (fail/fail): `g0#54|UnsupportedProtocol|Request URL is missing an 'htt<path>' or 'http<path>' protocol.` first line: `["r = httpx.get('...').raise_for_status()"]`
- **httpx** `g0#55` reproduced (fail/fail): `g0#55|UnsupportedProtocol|Request URL is missing an 'htt<path>' or 'http<path>' protocol.` first line: `["data = httpx.get('...').raise_for_status().json()"]`
- **httpx** `g0#56` output_mismatch (output_mismatch/output_mismatch): `` first line: `['r.headers']`
- **httpx** `g0#63` reproduced (fail/fail): `g0#63|KeyError|'Content-Length'` first line: `['with httpx.stream("GET", "https://www.example.com") as r:']`
- **httpx** `g0#82` reproduced (fail/fail): `g0#82|ConnectTimeout|timed out` first line: `["httpx.get('https://github.com/', timeout=0.001)"]`
- **numpy** `g0#26` output_mismatch (output_mismatch/output_mismatch): `` first line: `['np.ones((2, 3, 4), dtype=np.int16)']`
- **numpy** `g0#27` output_mismatch (output_mismatch/output_mismatch): `` first line: `['np.empty((2, 3))']`
- **numpy** `g0#39` output_mismatch (output_mismatch/output_mismatch): `` first line: `['print(c)']`
- **numpy** `g0#42` reproduced (fail/fail): `g0#42|NameError|name 'sys' is not defined` first line: `['np.set_printoptions(threshold=sys.maxsize)  # sys module should be imported']`
- **numpy** `g0#63` reproduced (fail/fail): `g0#63|UFuncTypeError|Cannot cast ufunc 'add' output from dtype('floatN') to dtype('intN') with casting rule 'same_kind'` first line: `['a += b  # b is not automatically converted to integer type']`
- **numpy** `g0#75` output_mismatch (output_mismatch/output_mismatch): `` first line: `['a.sum()']`
- **numpy** `g0#76` output_mismatch (output_mismatch/output_mismatch): `` first line: `['a.min()']`
- **numpy** `g0#77` output_mismatch (output_mismatch/output_mismatch): `` first line: `['a.max()']`
- **numpy** `g0#91` output_mismatch (output_mismatch/output_mismatch): `` first line: `['a[2]']`
- **numpy** `g0#96` output_mismatch (output_mismatch/output_mismatch): `` first line: `['for i in a:']`
- **numpy** `g0#100` output_mismatch (output_mismatch/output_mismatch): `` first line: `['b[2, 3]']`
- **numpy** `g0#147` output_mismatch (output_mismatch/output_mismatch): `` first line: `['id(a)  # id is a unique identifier of an object']`
- **numpy** `g0#148` output_mismatch (output_mismatch/output_mismatch): `` first line: `['f(a)']`
- **numpy** `g0#175` output_mismatch (output_mismatch/output_mismatch): `` first line: `['palette[image]  # the (2, 4, 3) color image']`
- **numpy** `g0#182` output_mismatch (output_mismatch/output_mismatch): `` first line: `['a[:, j]']`
- **numpy** `g0#198` output_mismatch (output_mismatch/output_mismatch): `` first line: `['np.all(data_max == data.max(axis=0))']`
- **numpy** `g0#216` reproduced (fail/fail): `g0#216|ModuleNotFoundError|No module named 'matplotlib'` first line: `['import matplotlib.pyplot as plt']`
- **numpy** `g0#218` reproduced (fail/fail): `g0#218|NameError|name 'plt' is not defined` first line: `['plt.clf()']`
- **numpy** `g0#219` reproduced (fail/fail): `g0#219|NameError|name 'plt' is not defined` first line: `['plt.imshow(mandelbrot(400, 400))']`
- **numpy** `g0#231` output_mismatch (output_mismatch/output_mismatch): `` first line: `['ax']`
- **numpy** `g0#236` output_mismatch (output_mismatch/output_mismatch): `` first line: `['result']`
- **numpy** `g0#237` output_mismatch (output_mismatch/output_mismatch): `` first line: `['result[3, 2, 4]']`
- **numpy** `g0#238` output_mismatch (output_mismatch/output_mismatch): `` first line: `['a[3] + b[2] * c[4]']`
- **numpy** `g0#240` output_mismatch (output_mismatch/output_mismatch): `` first line: `['ufunc_reduce(np.add, a, b, c)']`
- **numpy** `g0#244` output_mismatch (output_mismatch/output_mismatch): `` first line: `['b']`
- **numpy** `g0#253` reproduced (fail/fail): `g0#253|ModuleNotFoundError|No module named 'matplotlib'` first line: `['import matplotlib.pyplot as plt']`
- **numpy** `g0#256` reproduced (fail/fail): `g0#256|NameError|name 'plt' is not defined` first line: `['plt.hist(v, bins=50, density=True)       # matplotlib version (plot)']`
- **numpy** `g0#258` reproduced (fail/fail): `g0#258|NameError|name 'plt' is not defined` first line: `['plt.plot(.5 * (bins[1:] + bins[:-1]), n)']`
- **onnxruntime** `g0#3` reproduced (fail/fail): `g0#3|SyntaxError|invalid syntax (<guide>, line N)` first line: `['## ONNX is built into PyTorch']`
- **onnxruntime** `g0#4` reproduced (fail/fail): `g0#4|SyntaxError|invalid syntax (<guide>, line N)` first line: `['## tensorflow']`
- **onnxruntime** `g0#5` reproduced (fail/fail): `g0#5|SyntaxError|invalid syntax (<guide>, line N)` first line: `['## sklearn']`
- **onnxruntime** `g0#6` reproduced (fail/fail): `g0#6|NameError|name 'torch' is not defined` first line: `['torch.onnx.export(model,                                # model being run']`
- **onnxruntime** `g0#7` reproduced (fail/fail): `g0#7|ModuleNotFoundError|No module named 'onnx'` first line: `['import onnx']`
- **onnxruntime** `g0#8` reproduced (fail/fail): `g0#8|NameError|name 'test_data' is not defined` first line: `['import onnxruntime as ort']`
- **onnxruntime** `g0#9` reproduced (fail/fail): `g0#9|ModuleNotFoundError|No module named 'torch'` first line: `['import torch']`
- **onnxruntime** `g0#10` reproduced (fail/fail): `g0#10|NameError|name 'torch' is not defined` first line: `['# Export the model']`
- **onnxruntime** `g0#11` reproduced (fail/fail): `g0#11|ModuleNotFoundError|No module named 'onnx'` first line: `['import onnx']`
- **onnxruntime** `g0#12` reproduced (fail/fail): `g0#12|NoSuchFile|[ONNXRuntimeError] : N : NO_SUCHFILE : Load model from ag_news_model.onnx failed:Load model ag_news_model.onnx failed. File` first line: `['import onnxruntime as ort']`
- **onnxruntime** `g0#13` reproduced (fail/fail): `g0#13|ModuleNotFoundError|No module named 'tensorflow'` first line: `['import os']`
- **onnxruntime** `g0#14` reproduced (fail/fail): `g0#14|ModuleNotFoundError|No module named 'tfNonnx'` first line: `['import tf2onnx']`
- **onnxruntime** `g0#15` reproduced (fail/fail): `g0#15|NameError|name 'rt' is not defined` first line: `["providers = ['CPUExecutionProvider']"]`
- **onnxruntime** `g0#16` reproduced (fail/fail): `g0#16|ModuleNotFoundError|No module named 'sklearn'` first line: `['from sklearn.datasets import load_iris']`
- **onnxruntime** `g0#17` reproduced (fail/fail): `g0#17|ModuleNotFoundError|No module named 'sklNonnx'` first line: `['from skl2onnx import convert_sklearn']`
- **onnxruntime** `g0#18` reproduced (fail/fail): `g0#18|SyntaxError|invalid syntax (<guide>, line N)` first line: `['import numpy']`
- **onnxruntime** `g0#19` reproduced (fail/fail): `g0#19|NoSuchFile|[ONNXRuntimeError] : N : NO_SUCHFILE : Load model from logreg_iris.onnx failed:Load model logreg_iris.onnx failed. File doe` first line: `['import numpy']`
- **openpyxl** `g0#3` reproduced (fail/fail): `g0#3|ModuleNotFoundError|No module named 'openpyxl'` first line: `['from openpyxl import Workbook']`
- **openpyxl** `g0#4` reproduced (fail/fail): `g0#4|NameError|name 'Workbook' is not defined` first line: `['wb = Workbook()']`
- **openpyxl** `g0#5` reproduced (fail/fail): `g0#5|NameError|name 'wb' is not defined` first line: `['ws = wb.active']`
- **openpyxl** `g0#6` reproduced (fail/fail): `g0#6|NameError|name 'wb' is not defined` first line: `['ws1 = wb.create_sheet("Mysheet") # insert at the end (default)']`
- **openpyxl** `g0#7` reproduced (fail/fail): `g0#7|NameError|name 'wb' is not defined` first line: `['ws2 = wb.create_sheet("Mysheet", 0) # insert at first position']`
- **openpyxl** `g0#8` reproduced (fail/fail): `g0#8|NameError|name 'wb' is not defined` first line: `['ws3 = wb.create_sheet("Mysheet", -1) # insert at the penultimate position']`
- **openpyxl** `g0#9` reproduced (fail/fail): `g0#9|NameError|name 'ws' is not defined` first line: `['ws.title = "New Title"']`
- **openpyxl** `g0#10` reproduced (fail/fail): `g0#10|NameError|name 'wb' is not defined` first line: `['ws3 = wb["New Title"]']`
- **openpyxl** `g0#11` reproduced (fail/fail): `g0#11|NameError|name 'wb' is not defined` first line: `['print(wb.sheetnames)']`
- **openpyxl** `g0#12` reproduced (fail/fail): `g0#12|NameError|name 'wb' is not defined` first line: `['for sheet in wb:']`
- **openpyxl** `g0#13` reproduced (fail/fail): `g0#13|NameError|name 'wb' is not defined` first line: `['source = wb.active']`
- **openpyxl** `g0#14` reproduced (fail/fail): `g0#14|NameError|name 'wb' is not defined` first line: `['target = wb.copy_worksheet(source)']`
- **openpyxl** `g0#15` reproduced (fail/fail): `g0#15|NameError|name 'ws' is not defined` first line: `["c = ws['A4']"]`
- **openpyxl** `g0#16` reproduced (fail/fail): `g0#16|NameError|name 'ws' is not defined` first line: `["ws['A4'] = 4"]`
- **openpyxl** `g0#17` reproduced (fail/fail): `g0#17|NameError|name 'ws' is not defined` first line: `['d = ws.cell(row=4, column=2, value=10)']`
- **openpyxl** `g0#18` reproduced (fail/fail): `g0#18|NameError|name 'ws' is not defined` first line: `['for x in range(1,101):']`
- **openpyxl** `g0#19` reproduced (fail/fail): `g0#19|NameError|name 'ws' is not defined` first line: `["cell_range = ws['A1':'C2']"]`
- **openpyxl** `g0#20` reproduced (fail/fail): `g0#20|NameError|name 'ws' is not defined` first line: `["colC = ws['C']"]`
- **openpyxl** `g0#21` reproduced (fail/fail): `g0#21|NameError|name 'ws' is not defined` first line: `["col_range = ws['C:D']"]`
- **openpyxl** `g0#22` reproduced (fail/fail): `g0#22|NameError|name 'ws' is not defined` first line: `['row10 = ws[10]']`
- **openpyxl** `g0#23` reproduced (fail/fail): `g0#23|NameError|name 'ws' is not defined` first line: `['row_range = ws[5:10]']`
- **openpyxl** `g0#24` reproduced (fail/fail): `g0#24|NameError|name 'ws' is not defined` first line: `['for row in ws.iter_rows(min_row=1, max_col=3, max_row=2):']`
- **openpyxl** `g0#25` reproduced (fail/fail): `g0#25|NameError|name 'ws' is not defined` first line: `['for col in ws.iter_cols(min_row=1, max_col=3, max_row=2):']`
- **openpyxl** `g0#26` reproduced (fail/fail): `g0#26|NameError|name 'wb' is not defined` first line: `['ws = wb.active']`
- **openpyxl** `g0#27` reproduced (fail/fail): `g0#27|NameError|name 'ws' is not defined` first line: `["ws['C9'] = 'hello world'"]`
- **openpyxl** `g0#28` reproduced (fail/fail): `g0#28|NameError|name 'ws' is not defined` first line: `['tuple(ws.rows)']`
- **openpyxl** `g0#29` reproduced (fail/fail): `g0#29|NameError|name 'ws' is not defined` first line: `['tuple(ws.columns)']`
- **openpyxl** `g0#30` reproduced (fail/fail): `g0#30|NameError|name 'ws' is not defined` first line: `['for row in ws.values:']`
- **openpyxl** `g0#31` reproduced (fail/fail): `g0#31|NameError|name 'ws' is not defined` first line: `['for row in ws.iter_rows(min_row=1, max_col=3, max_row=2, values_only=True):']`
- **openpyxl** `g0#32` reproduced (fail/fail): `g0#32|NameError|name 'c' is not defined` first line: `["c.value = 'hello, world'"]`
- **openpyxl** `g0#33` reproduced (fail/fail): `g0#33|NameError|name 'c' is not defined` first line: `['print(c.value)']`
- **openpyxl** `g0#34` reproduced (fail/fail): `g0#34|NameError|name 'd' is not defined` first line: `['d.value = 3.14']`
- **openpyxl** `g0#35` reproduced (fail/fail): `g0#35|NameError|name 'd' is not defined` first line: `['print(d.value)']`
- **openpyxl** `g0#36` reproduced (fail/fail): `g0#36|NameError|name 'Workbook' is not defined` first line: `['wb = Workbook()']`
- **openpyxl** `g0#37` reproduced (fail/fail): `g0#37|NameError|name 'wb' is not defined` first line: `["wb.save('balances.xlsx')"]`
- **openpyxl** `g0#38` reproduced (fail/fail): `g0#38|NameError|name 'load_workbook' is not defined` first line: `["wb = load_workbook('document.xlsx')"]`
- **openpyxl** `g0#39` reproduced (fail/fail): `g0#39|NameError|name 'wb' is not defined` first line: `['wb.template = True']`
- **openpyxl** `g0#40` reproduced (fail/fail): `g0#40|NameError|name 'wb' is not defined` first line: `["wb.save('document_template.xltx')"]`
- **openpyxl** `g0#42` reproduced (fail/fail): `g0#42|ModuleNotFoundError|No module named 'openpyxl'` first line: `['from openpyxl import Workbook']`
- **openpyxl** `g0#43` reproduced (fail/fail): `g0#43|NameError|name 'Workbook' is not defined` first line: `['wb = Workbook()']`
- **openpyxl** `g0#44` reproduced (fail/fail): `g0#44|IndentationError|expected an indented block after 'with' statement on line N (<guide>, line N)` first line: `['with NamedTemporaryFile() as tmp:']`
- **openpyxl** `g0#45` reproduced (fail/fail): `g0#45|NameError|name 'load_workbook' is not defined` first line: `["wb = load_workbook('document.xlsx')"]`
- **openpyxl** `g0#46` reproduced (fail/fail): `g0#46|NameError|name 'wb' is not defined` first line: `["wb.save('new_document.xlsm')"]`
- **openpyxl** `g0#47` reproduced (fail/fail): `g0#47|NameError|name 'load_workbook' is not defined` first line: `["wb = load_workbook('document.xlsm')"]`
- **openpyxl** `g0#48` reproduced (fail/fail): `g0#48|NameError|name 'wb' is not defined` first line: `["wb.save('new_document.xlsm')"]`
- **openpyxl** `g0#49` reproduced (fail/fail): `g0#49|NameError|name 'load_workbook' is not defined` first line: `["wb = load_workbook('document.xltm', keep_vba=True)"]`
- **openpyxl** `g0#50` reproduced (fail/fail): `g0#50|NameError|name 'wb' is not defined` first line: `["wb.save('new_document.xlsm')"]`
- **openpyxl** `g0#51` reproduced (fail/fail): `g0#51|ModuleNotFoundError|No module named 'openpyxl'` first line: `['from openpyxl import load_workbook']`
- **openpyxl** `g0#52` reproduced (fail/fail): `g0#52|NameError|name 'load_workbook' is not defined` first line: `["wb = load_workbook(filename = 'empty_book.xlsx')"]`
- **openpyxl** `g0#53` reproduced (fail/fail): `g0#53|NameError|name 'wb' is not defined` first line: `["sheet_ranges = wb['range names']"]`
- **openpyxl** `g0#54` reproduced (fail/fail): `g0#54|NameError|name 'sheet_ranges' is not defined` first line: `["print(sheet_ranges['D18'].value)"]`
- **pandas** `g0#6` output_mismatch (output_mismatch/output_mismatch): `` first line: `['df["Age"].max()']`
- **pandas** `g0#7` output_mismatch (output_mismatch/output_mismatch): `` first line: `['ages.max()']`
- **pillow** `g0#1` reproduced (fail/fail): `g0#1|FileNotFoundError|[Errno N] No such file or directory: 'hopper.ppm'` first line: `['im = Image.open("hopper.ppm")']`
- **pillow** `g0#2` reproduced (fail/fail): `g0#2|NameError|name 'im' is not defined` first line: `['print(im.format, im.size, im.mode)']`
- **pillow** `g0#3` reproduced (fail/fail): `g0#3|NameError|name 'im' is not defined` first line: `['im.show()']`
- **pillow** `g0#7` reproduced (fail/fail): `g0#7|NameError|name 'im' is not defined` first line: `['box = (0, 0, 64, 64)']`
- **pillow** `g0#8` reproduced (fail/fail): `g0#8|NameError|name 'region' is not defined` first line: `['region = region.transpose(Image.Transpose.ROTATE_180)']`
- **pillow** `g0#11` reproduced (fail/fail): `g0#11|NameError|name 'im' is not defined` first line: `['r, g, b = im.split()']`
- **pillow** `g0#12` reproduced (fail/fail): `g0#12|NameError|name 'im' is not defined` first line: `['out = im.resize((128, 128))']`
- **pillow** `g0#13` reproduced (fail/fail): `g0#13|NameError|name 'im' is not defined` first line: `['out = im.transpose(Image.Transpose.FLIP_LEFT_RIGHT)']`
- **pillow** `g0#14` reproduced (fail/fail): `g0#14|NameError|name 'im' is not defined` first line: `['out = im.transpose(Image.Transpose.FLIP_TOP_BOTTOM)']`
- **pillow** `g0#15` reproduced (fail/fail): `g0#15|NameError|name 'im' is not defined` first line: `['out = im.transpose(Image.Transpose.ROTATE_90)']`
- **pillow** `g0#16` reproduced (fail/fail): `g0#16|NameError|name 'im' is not defined` first line: `['out = im.transpose(Image.Transpose.ROTATE_180)']`
- **pillow** `g0#17` reproduced (fail/fail): `g0#17|NameError|name 'im' is not defined` first line: `['out = im.transpose(Image.Transpose.ROTATE_270)']`
- **pillow** `g0#18` reproduced (fail/fail): `g0#18|FileNotFoundError|[Errno N] No such file or directory: 'hopper.webp'` first line: `['from PIL import Image, ImageOps']`
- **pillow** `g0#19` reproduced (fail/fail): `g0#19|FileNotFoundError|[Errno N] No such file or directory: 'hopper.ppm'` first line: `['from PIL import Image']`
- **pillow** `g0#20` reproduced (fail/fail): `g0#20|NameError|name 'im' is not defined` first line: `['from PIL import ImageFilter']`
- **pillow** `g0#21` reproduced (fail/fail): `g0#21|NameError|name 'im' is not defined` first line: `['# multiply each pixel by 20']`
- **pillow** `g0#22` reproduced (fail/fail): `g0#22|NameError|name 'im' is not defined` first line: `['# split the image into individual bands']`
- **pillow** `g0#23` reproduced (fail/fail): `g0#23|NameError|name 'im' is not defined` first line: `['imout = im.point(lambda i: expression and 255)']`
- **pillow** `g0#24` reproduced (fail/fail): `g0#24|NameError|name 'im' is not defined` first line: `['from PIL import ImageEnhance']`
- **pillow** `g0#25` reproduced (fail/fail): `g0#25|FileNotFoundError|[Errno N] No such file or directory: 'animation.gif'` first line: `['from PIL import Image']`
- **pillow** `g0#26` reproduced (fail/fail): `g0#26|FileNotFoundError|[Errno N] No such file or directory: 'hopper.jpg'` first line: `['from PIL import Image']`
- **pillow** `g0#27` reproduced (fail/fail): `g0#27|IndentationError|expected an indented block after 'for' statement on line N (<guide>, line N)` first line: `['from PIL import ImageSequence']`
- **pillow** `g0#28` reproduced (fail/fail): `g0#28|FileNotFoundError|[Errno N] No such file or directory: 'hopper.ppm'` first line: `['from PIL import Image, PSDraw']`
- **pillow** `g0#29` reproduced (fail/fail): `g0#29|FileNotFoundError|[Errno N] No such file or directory: 'hopper.ppm'` first line: `['from PIL import Image']`
- **pillow** `g0#30` reproduced (fail/fail): `g0#30|FileNotFoundError|[Errno N] No such file or directory: 'hopper.ppm'` first line: `['from PIL import Image']`
- **pillow** `g0#31` reproduced (fail/fail): `g0#31|NameError|name 'buffer' is not defined` first line: `['from PIL import Image']`
- **pillow** `g0#33` reproduced (fail/fail): `g0#33|FileNotFoundError|[Errno N] No such file or directory: 'hopper.tar'` first line: `['from PIL import Image, TarIO']`
- **pillow** `g0#36` reproduced (fail/fail): `g0#36|NameError|name 'file' is not defined` first line: `['from PIL import Image']`
- **pillow** `g0#37` reproduced (fail/fail): `g0#37|NameError|name 'RGB' is not defined` first line: `['original = RGB (512, 512)']`
- **pydantic** `install` reproduced (fail/fail): `install|ExitCode|N` first line: `['<p><a href="/docs/validation/latest/get-started/install/">Installing Pydantic</a> is as simple as: <code dir="auto">pip install pydantic</code></p>']`
- **pydantic** `g0#0` reproduced (fail/fail): `g0#0|ModuleNotFoundError|No module named 'pydantic'` first line: `['from datetime import datetime']`
- **pydantic** `g0#1` reproduced (fail/fail): `g0#1|ModuleNotFoundError|No module named 'pydantic'` first line: `['# continuing the above example...']`
- **pytest** `g0#6` output_mismatch (output_mismatch/output_mismatch): `` first line: `['pytest -q test_sysexit.py']`
- **requests** `g0#9` output_mismatch (output_mismatch/output_mismatch): `` first line: `['print(r.url)']`
- **requests** `g0#15` output_mismatch (output_mismatch/output_mismatch): `` first line: `['r.text']`
- **requests** `g0#18` output_mismatch (output_mismatch/output_mismatch): `` first line: `['r.content']`
- **requests** `g0#19` reproduced (fail/fail): `g0#19|ModuleNotFoundError|No module named 'PIL'` first line: `['from PIL import Image']`
- **requests** `g0#21` reproduced (fail/fail): `g0#21|NameError|name 'Image' is not defined` first line: `['i = Image.open(BytesIO(r.content))']`
- **requests** `g0#24` output_mismatch (output_mismatch/output_mismatch): `` first line: `['r.json()']`
- **requests** `g0#26` output_mismatch (output_mismatch/output_mismatch): `` first line: `['r.raw']`
- **requests** `g0#28` reproduced (fail/fail): `g0#28|NameError|name 'filename' is not defined` first line: `["with open(filename, 'wb') as fd:"]`
- **requests** `g0#34` output_mismatch (output_mismatch/output_mismatch): `` first line: `['print(r.text)']`
- **requests** `g0#49` reproduced (fail/fail): `g0#49|FileNotFoundError|[Errno N] No such file or directory: 'report.xls'` first line: `["files = {'file': open('report.xls', 'rb')}"]`
- **requests** `g0#50` reproduced (fail/fail): `g0#50|NameError|name 'files' is not defined` first line: `['r = requests.post(url, files=files)']`
- **requests** `g0#51` output_mismatch (output_mismatch/output_mismatch): `` first line: `['r.text']`
- **requests** `g0#53` reproduced (fail/fail): `g0#53|FileNotFoundError|[Errno N] No such file or directory: 'report.xls'` first line: `["files = {'file': ('report.xls', open('report.xls', 'rb'), 'application/vnd.ms-excel', {'Expires': '0'})}"]`
- **requests** `g0#54` reproduced (fail/fail): `g0#54|NameError|name 'files' is not defined` first line: `['r = requests.post(url, files=files)']`
- **requests** `g0#55` output_mismatch (output_mismatch/output_mismatch): `` first line: `['r.text']`
- **requests** `g0#59` output_mismatch (output_mismatch/output_mismatch): `` first line: `['r.text']`
- **requests** `g0#65` reproduced (fail/fail): `g0#65|HTTPError|N Client Error: Not Found for url: http<path>` first line: `['bad_r.raise_for_status()']`
- **requests** `g0#66` output_mismatch (output_mismatch/output_mismatch): `` first line: `['r.raise_for_status()']`
- **requests** `g0#67` output_mismatch (output_mismatch/output_mismatch): `` first line: `['r.headers']`
- **requests** `g0#72` reproduced (fail/fail): `g0#72|KeyError|"name='example_cookie_name', domain=None, path=None"` first line: `["r.cookies['example_cookie_name']"]`
- **requests** `g0#76` output_mismatch (output_mismatch/output_mismatch): `` first line: `['r.text']`
- **requests** `g0#82` output_mismatch (output_mismatch/output_mismatch): `` first line: `['r.text']`
- **requests** `g0#93` reproduced (fail/fail): `g0#93|ConnectTimeout|HTTPSConnectionPool(host='github.com', port=N): Max retries exceeded with url: <path>(Caused by ConnectTimeoutError(<HT` first line: `["requests.get('https://github.com/', timeout=0.001)"]`
- **sqlalchemy** `g0#13` output_mismatch (output_mismatch/output_mismatch): `` first line: `['Base.metadata.create_all(engine)']`
- **sqlalchemy** `g0#15` output_mismatch (output_mismatch/output_mismatch): `` first line: `['with Session(engine) as session:']`
- **sqlalchemy** `g0#19` output_mismatch (output_mismatch/output_mismatch): `` first line: `['for user in session.scalars(stmt):']`
- **sqlalchemy** `g0#21` reproduced (fail/fail): `g0#21|MultipleResultsFound|Multiple rows were found when exactly one was required` first line: `['sandy_address = session.scalars(stmt).one()']`
- **sqlalchemy** `g0#22` reproduced (fail/fail): `g0#22|NameError|name 'sandy_address' is not defined` first line: `['sandy_address']`
- **sqlalchemy** `g0#24` output_mismatch (output_mismatch/output_mismatch): `` first line: `['patrick = session.scalars(stmt).one()']`
- **sqlalchemy** `g0#25` output_mismatch (output_mismatch/output_mismatch): `` first line: `['patrick.addresses.append(Address(email_address="[email\xa0protected]"))']`
- **sqlalchemy** `g0#26` reproduced (fail/fail): `g0#26|NameError|name 'sandy_address' is not defined` first line: `['sandy_address.email_address = "[email\xa0protected]"']`
- **sqlalchemy** `g0#27` output_mismatch (output_mismatch/output_mismatch): `` first line: `['session.commit()']`
- **sqlalchemy** `g0#28` output_mismatch (output_mismatch/output_mismatch): `` first line: `['sandy = session.get(User, 2)']`
- **sqlalchemy** `g0#29` reproduced (fail/fail): `g0#29|NameError|name 'sandy_address' is not defined` first line: `['sandy.addresses.remove(sandy_address)']`
- **sqlalchemy** `g0#30` output_mismatch (output_mismatch/output_mismatch): `` first line: `['session.flush()']`
- **sqlalchemy** `g0#31` output_mismatch (output_mismatch/output_mismatch): `` first line: `['session.delete(patrick)']`
- **sqlalchemy** `g0#32` output_mismatch (output_mismatch/output_mismatch): `` first line: `['session.commit()']`
- **sympy** `g1#2` output_mismatch (output_mismatch/output_mismatch): `` first line: `['math.sqrt(8)']`
- **sympy** `g2#1` output_mismatch (output_mismatch/output_mismatch): `` first line: `['x + 1']`
- **sympy** `g2#17` output_mismatch (output_mismatch/output_mismatch): `` first line: `['expr']`
- **sympy** `g2#19` output_mismatch (output_mismatch/output_mismatch): `` first line: `['expr']`
- **sympy** `g2#27` output_mismatch (output_mismatch/output_mismatch): `` first line: `['Eq(x + 1, 4)']`
- **sympy** `g2#33` output_mismatch (output_mismatch/output_mismatch): `` first line: `['simplify(a - c)']`
- **sympy** `g2#39` output_mismatch (output_mismatch/output_mismatch): `` first line: `['Xor(x, y)']`
- **tiktoken** `g0#0` reproduced (fail/fail): `g0#0|ModuleNotFoundError|No module named 'tiktoken'` first line: `['import tiktoken']`
- **tiktoken** `g0#4` reproduced (fail/fail): `g0#4|SyntaxError|invalid character '├' (U+NC) (<guide>, line N)` first line: `['my_tiktoken_extension']`
- **tiktoken** `g0#5` reproduced (fail/fail): `g0#5|SyntaxError|positional argument follows keyword argument (<guide>, line N)` first line: `['from setuptools import setup, find_namespace_packages']`
- **tokenizers** `g0#0` reproduced (fail/fail): `g0#0|fail|ERROR: Redirection (N) without location.` first line: `['wget https://s3.amazonaws.com/research.metamind.io/wikitext/wikitext-103-raw-v1.zip']`
- **tokenizers** `g0#1` reproduced (fail/fail): `g0#1|fail|unzip:  cannot find or open wikitext-N-raw-vN.zip, wikitext-N-raw-vN.zip.zip or wikitext-N-raw-vN.zip.ZIP.` first line: `['unzip wikitext-103-raw-v1.zip']`
- **tokenizers** `g0#3` reproduced (fail/fail): `g0#3|ModuleNotFoundError|No module named 'tokenizers.trainers'` first line: `['from tokenizers.trainers import BpeTrainer']`
- **tokenizers** `g0#5` reproduced (fail/fail): `g0#5|AttributeError|'tokenizers.Tokenizer' object has no attribute 'train'` first line: `['files = [f"data/wikitext-103-raw/wiki.{split}.raw" for split in ["test", "train", "valid"]]']`
- **tokenizers** `g0#6` reproduced (fail/fail): `g0#6|FileNotFoundError|cannot write data<path>: No such file or directory (os error N)` first line: `['tokenizer.save("data/tokenizer-wiki.json")']`
- **tokenizers** `g0#7` reproduced (fail/fail): `g0#7|FileNotFoundError|cannot read data<path>: No such file or directory (os error N)` first line: `['tokenizer = Tokenizer.from_file("data/tokenizer-wiki.json")']`
- **tokenizers** `g0#8` reproduced (fail/fail): `g0#8|AttributeError|'tokenizers.Tokenizer' object has no attribute 'encode'` first line: `['output = tokenizer.encode("Hello, y\'all! How are you 😁 ?")']`
- **tokenizers** `g0#9` reproduced (fail/fail): `g0#9|NameError|name 'output' is not defined` first line: `['print(output.tokens)']`
- **tokenizers** `g0#10` reproduced (fail/fail): `g0#10|NameError|name 'output' is not defined` first line: `['print(output.ids)']`
- **tokenizers** `g0#11` reproduced (fail/fail): `g0#11|NameError|name 'output' is not defined` first line: `['print(output.offsets[9])']`
- **tokenizers** `g0#13` reproduced (fail/fail): `g0#13|AttributeError|'tokenizers.Tokenizer' object has no attribute 'token_to_id'` first line: `['tokenizer.token_to_id("[SEP]")']`
- **tokenizers** `g0#14` reproduced (fail/fail): `g0#14|AttributeError|'tokenizers.Tokenizer' object has no attribute 'token_to_id'` first line: `['from tokenizers.processors import TemplateProcessing']`
- **tokenizers** `g0#15` reproduced (fail/fail): `g0#15|AttributeError|'tokenizers.Tokenizer' object has no attribute 'encode'` first line: `['output = tokenizer.encode("Hello, y\'all! How are you 😁 ?")']`
- **tokenizers** `g0#16` reproduced (fail/fail): `g0#16|AttributeError|'tokenizers.Tokenizer' object has no attribute 'encode'` first line: `['output = tokenizer.encode("Hello, y\'all!", "How are you 😁 ?")']`
- **tokenizers** `g0#17` reproduced (fail/fail): `g0#17|NameError|name 'output' is not defined` first line: `['print(output.type_ids)']`
- **tokenizers** `g0#18` reproduced (fail/fail): `g0#18|AttributeError|'tokenizers.Tokenizer' object has no attribute 'encode_batch'` first line: `['output = tokenizer.encode_batch(["Hello, y\'all!", "How are you 😁 ?"])']`
- **tokenizers** `g0#19` reproduced (fail/fail): `g0#19|AttributeError|'tokenizers.Tokenizer' object has no attribute 'encode_batch'` first line: `['output = tokenizer.encode_batch(']`
- **tokenizers** `g0#20` reproduced (fail/fail): `g0#20|AttributeError|'tokenizers.Tokenizer' object has no attribute 'enable_padding'` first line: `['tokenizer.enable_padding(pad_id=3, pad_token="[PAD]")']`
- **tokenizers** `g0#21` reproduced (fail/fail): `g0#21|AttributeError|'tokenizers.Tokenizer' object has no attribute 'encode_batch'` first line: `['output = tokenizer.encode_batch(["Hello, y\'all!", "How are you 😁 ?"])']`
- **tokenizers** `g0#22` reproduced (fail/fail): `g0#22|NameError|name 'output' is not defined` first line: `['print(output[1].attention_mask)']`
- **tokenizers** `g0#24` reproduced (fail/fail): `g0#24|TypeError|Tokenizer.from_file() got an unexpected keyword argument 'lowercase'` first line: `['from tokenizers import Tokenizer']`
- **uvicorn** `g0#7` reproduced (fail/fail): `g0#7|SyntaxError|invalid syntax (<guide>, line N)` first line: `['gunicorn example:app -w 4 -k uvicorn.workers.UvicornWorker']`
- **uvicorn** `g0#9` reproduced (fail/fail): `g0#9|fail|ERROR:    Error loading ASGI app. Attribute "create_app" not found in module "main".` first line: `['uvicorn --factory main:create_app']`
