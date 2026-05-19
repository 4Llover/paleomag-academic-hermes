# 通用表格文件解析器模式

将 Excel/CSV/TSV 等通用表格格式接入 `ParserRegistry` 的标准模式。

## 动机

古地磁工具的 ParserRegistry 最初只支持 PMD/DIR 专用格式。用户需要导入 Excel/CSV 做数据匹配，但导入对话框的 filter 字符串由 `ParserRegistry.supported_extensions()` 动态生成。只要注册一个通用解析器，所有格式自动出现在文件选择框中。

## 实现

```python
# src/parsers/tabular.py
class TabularParser(ParserBase):
    name = "tabular"
    extensions = ["xlsx", "xls", "csv", "txt", "tsv"]

    def detect(self, filepath: str) -> bool:
        ext = filepath.rsplit(".", 1)[-1].lower()
        return ext in self.extensions

    def parse(self, filepath: str, **kwargs) -> pd.DataFrame:
        ext = filepath.rsplit(".", 1)[-1].lower()
        if ext in ("xlsx", "xls"):
            return pd.read_excel(filepath, sheet_name=kwargs.get("sheet_name", 0))
        elif ext == "csv":
            return self._read_with_encoding(filepath)
        else:  # txt / tsv
            return self._read_with_encoding(filepath, sep="\t")
```

## 多编码自动检测（中文环境必须）

中文 Windows 环境下 CSV 文件编码不确定，必须依次尝试：

```python
def _read_with_encoding(self, filepath, sep=","):
    for enc in ("utf-8", "gbk", "gb2312", "latin-1"):
        try:
            return pd.read_csv(filepath, sep=sep, encoding=enc)
        except (UnicodeDecodeError, UnicodeError):
            continue
    return pd.read_csv(filepath, sep=sep)  # 最后用默认
```

**注意**：`gbk` 是 `gb2312` 的超集，但某些文件声明为 gb23112 实际用 gbk 编码，所以两个都试。

## 注册方式

在 `parsers/__init__.py` 中一行注册：
```python
from .tabular import TabularParser
ParserRegistry.register(TabularParser())
```

注册后 `ParserRegistry.supported_extensions()` 自动返回 `['csv', 'dat', 'dir', 'pmd', 'tsv', 'txt', 'xls', 'xlsx']`，文件选择框自动生效。

## Excel 多 Sheet 处理

匹配对话框中打开 Excel 时需要处理多 Sheet：

```python
def load_excel_sheets(filepath: str) -> dict[str, pd.DataFrame]:
    xls = pd.ExcelFile(filepath)
    return {name: pd.read_excel(xls, sheet_name=name) for name in xls.sheet_names}
```

UI 层：如果只有 1 个 Sheet，隐藏 Sheet 下拉；多个则显示并默认选第一个。

## PyInstaller 注意

openpyxl 的 C 扩展检测不到，需要 hidden-import：
```bash
--hidden-import openpyxl.cell._writer
```
