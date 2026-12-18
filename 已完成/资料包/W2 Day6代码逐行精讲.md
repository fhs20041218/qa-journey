# W2 Day6 代码逐行精讲：testcase_tool.py 和测试文件

> 每行代码旁边/下面写「为什么这么写」。看完对照自己写的代码，错的那行就是没理解的地方。

---

## 一、testcase_tool.py 逐行精讲

### 1. 导入部分

```python
import logging                          # 为什么：用日志替代 print——能存文件、能分级、能开关
from pathlib import Path                # 为什么：Path 对象提供 exists()/read 等方法，比字符串操作稳
from openpyxl import load_workbook, Workbook   # 为什么：读用 load_workbook，写用 Workbook——两个入口，别混
from openpyxl.styles import Font, PatternFill  # 为什么：表头要加粗（Font）、要底色（PatternFill）
from openpyxl.utils import get_column_letter   # 为什么：列宽设置需要字母（A/B/C），列号 1/2/3 要转换
```

> 为什么把导入放最上面：Python 约定；而且读代码的人第一眼就知道用了什么库。

### 2. 日志配置

```python
logging.basicConfig(
    level=logging.INFO,                 # 为什么：INFO 及以上都显示；DEBUG 这种调试信息自动隐藏
    format="%(asctime)s [%(levelname)s] %(message)s",
    # 为什么 format 这样配：时间 + 级别 + 消息三段，排查时一眼看出「什么时候、多严重、发生了什么」
)                                       # 为什么这里没写 handlers：默认输出到终端；要存文件再加 FileHandler
logger = logging.getLogger(__name__)    # 为什么：用模块名当记录器名——日志能标出「哪个文件打的」
```

### 3. 类与构造方法

```python
class TestCaseTool:                     # 为什么封类：把「路径 + 用例数据 + 方法」绑在一起，调用方不用每次传路径
    """测试用例 Excel 工具：读 → 统计 → 导出"""   # 为什么写文档字符串：别人/自己以后看代码知道类干什么

    def __init__(self, path):           # 为什么：__init__ 在创建对象时自动跑，用来初始化状态
        self.path = Path(path)          # 为什么：字符串转 Path 对象（后面要用 .exists()）；存 self 里让所有方法共享
        self.cases = []                 # 为什么：先占个空列表——read() 之后数据存这里；空列表代表「还没读」
```

### 4. read() 方法

```python
    def read(self):
        """读 xlsx → 字典列表；文件不存在/出错返回 []"""
        # 为什么是「返回 []」不是「返回 None」：调用方直接 for 循环不会因为 None 报错，行为统一

        if not self.path.exists():      # 为什么先检查：文件不存在直接 FileNotFoundError 会让程序崩，先判断更友好
            logger.error("文件不存在：%s", self.path)
            # 为什么用 %s 占位符不用 f-string：这条日志万一被级别过滤，f-string 白拼字符串；%s 只在真输出时才填
            return []                   # 为什么失败也返回空列表：调用方不用区分「空」和「失败」

        try:                            # 为什么包 try：文件损坏、格式不对、权限不足都可能抛异常
            wb = load_workbook(self.path)  # 为什么：openpyxl 读 xlsx 的入口函数
            ws = wb.active              # 为什么取 active：默认第一个工作表，不知道表名时最稳
            self.cases = []             # 为什么重新置空：同一个对象第二次 read 时，不把旧数据叠进来
            for row in ws.iter_rows(min_row=2, values_only=True):
                # 为什么 min_row=2：第 1 行是表头，数据从第 2 行开始
                # 为什么 values_only=True：直接拿单元格的值（元组），不用再 .value，省事
                if row[0] is None:      # 为什么跳过：Excel 里可能有只有格式没有内容的空行
                    continue
                self.cases.append({     # 为什么用字典：比元组好记——row[3] 不如 c["priority"] 直观
                    "id": row[0],       # 为什么按位置取：Excel 列顺序是约定的（第1列=编号）
                    "module": row[1],
                    "title": row[2],
                    "priority": row[3],
                    "steps": row[7],
                    "expect": row[8],
                    "status": row[10],
                })
            logger.info("读取 %s：%d 条用例", self.path, len(self.cases))
            # 为什么这里记 INFO：成功要留痕，数量方便核对（24 条读成 3 条就知道有问题）
            return self.cases           # 为什么同时 return：调用方可以直接用返回值，不依赖 self.cases
        except Exception as e:          # 为什么兜底 Exception：任何解析异常都别让程序崩
            logger.error("读取失败：%s", e)   # 为什么把 e 记进日志：出错原因（哪一行、什么错）是排查关键
            return []
```

### 5. stats() 方法（嵌套字典）

```python
    def stats(self):
        """按模块统计，并拆分优先级：{模块: {优先级: 数量}}"""
        result = {}                     # 为什么两层字典：外层模块、内层优先级，结构清晰
        for c in self.cases:
            module = c["module"]
            priority = c["priority"] or "未知"   # 为什么加 or "未知"：优先级可能为空，空值统一归「未知」
            result.setdefault(module, {})
            # 为什么用 setdefault：模块第一次出现时自动建空字典，避免 KeyError
            result[module][priority] = result[module].get(priority, 0) + 1
            # 为什么 get(priority, 0) + 1：取旧值加 1；这行是「计数」的标准写法
        return result
```

### 6. export_summary() 方法

```python
    def export_summary(self, out_path="用例统计.xlsx"):
        # 为什么给默认参数：不传就用默认文件名，调用方便
        try:
            wb = Workbook()             # 为什么用 Workbook()：新建表用这个；读已有文件才用 load_workbook
            ws = wb.active
            ws.title = "统计"           # 为什么设表名：多个 sheet 时好找

            header_font = Font(bold=True, color="FFFFFF")
            # 为什么白色字：配深色底才看得清
            header_fill = PatternFill("solid", fgColor="4F81BD")
            # 为什么 "solid"：实心填充；4F81BD 是 Excel 经典蓝（RGB 十六进制，不是单词 red 那种）

            headers = ["模块", "用例数", "P0", "P1", "P2"]
            for col, h in enumerate(headers, 1):
                # 为什么 enumerate 从 1 开始：Excel 列号从 1 算（不是 0）
                c = ws.cell(row=1, column=col, value=h)
                # 为什么用 cell(row, column)：定位到具体单元格再赋值/设样式
                c.font = header_font
                c.fill = header_fill

            for r, (module, counts) in enumerate(sorted(self.stats().items()), 2):
                # 为什么 sorted：模块顺序稳定（A-Z），每次输出一致
                # 为什么从 2 开始：第 1 行是表头，数据从第 2 行写
                total = sum(counts.values())    # 为什么求和：用例数 = 各优先级数量之和
                ws.cell(row=r, column=1, value=module)
                ws.cell(row=r, column=2, value=total)
                ws.cell(row=r, column=3, value=counts.get("P0", 0))
                # 为什么 get("P0", 0)：该模块没有 P0 时写 0，不写空
                ws.cell(row=r, column=4, value=counts.get("P1", 0))
                ws.cell(row=r, column=5, value=counts.get("P2", 0))

            for i, w in enumerate([16, 10, 8, 8, 8], 1):
                # 为什么列表里每个数字：每列宽度（模块列 16 宽，放得下中文）
                ws.column_dimensions[get_column_letter(i)].width = w
                # 为什么 get_column_letter(1)：列号 1 → 字母 A，设置列宽需要字母键

            wb.save(out_path)
            logger.info("导出 %s", out_path)
            return out_path             # 为什么返回路径：调用方能知道导出成功

        except PermissionError:
            # 为什么单独捕 PermissionError：Excel/WPS 打开着文件时保存会报这个，给一句「先关文件」的提示最有用
            logger.error("文件被占用，先关闭 Excel/WPS：%s", out_path)
            return None                 # 为什么返回 None：失败时调用方可以判断（不是字符串就是失败）
        except Exception as e:
            logger.error("导出失败：%s", e)
            return None
```

---

## 二、测试文件逐行精讲（test_testcase_tool.py）

```python
import unittest
from pathlib import Path
from openpyxl import Workbook          # 为什么测试里也要 Workbook：在测试里现造一个临时 xlsx 当数据
from testcase_tool import TestCaseTool # 为什么从模块导入：测试的就是这个类的行为


class TestTestCaseTool(unittest.TestCase):
    # 为什么继承 TestCase：unittest 只认这种类；不继承就发现不了测试

    def setUp(self):
        # 为什么 setUp：每个 test_ 方法执行前自动跑——每个测试都拿到干净的临时文件
        self.tmp = Path("test_tmp.xlsx")   # 为什么存 self：tearDown 里还要用它来删
        wb = Workbook()
        ws = wb.active
        ws.append(["用例编号", "模块", "用例标题", "优先级", ...])  # 为什么造表头：被测代码按列位置读
        ws.append(["L-001", "登录", "正确登录", "P0", ...])       # 为什么造 3 条：2 条登录 + 1 条购物，方便断言
        ws.append(["L-002", "登录", "密码错误", "P0", ...])
        ws.append(["C-001", "购物", "加购", "P1", ...])
        wb.save(self.tmp)                  # 为什么用 save：造完数据要落盘，被测代码才读得到

    def tearDown(self):
        # 为什么 tearDown：每个测试后自动跑——删临时文件，测完不留垃圾
        if self.tmp.exists():
            self.tmp.unlink()

    def test_read_count(self):
        # 为什么测这个：验证「读 3 条回 3 条」——最基本的正确性
        tool = TestCaseTool(self.tmp)
        self.assertEqual(len(tool.read()), 3)

    def test_read_missing_file(self):
        # 为什么测这个：异常路径——文件不存在时应该返回 []，不能崩
        tool = TestCaseTool("不存在.xlsx")
        self.assertEqual(tool.read(), [])

    def test_stats_login(self):
        # 为什么测这个：验证统计逻辑——登录模块 P0 有 2 条
        tool = TestCaseTool(self.tmp)
        tool.read()
        self.assertEqual(tool.stats()["登录"]["P0"], 2)

    def test_export_summary(self):
        # 为什么测这个：验证导出真的生成了文件
        tool = TestCaseTool(self.tmp)
        tool.read()
        out = tool.export_summary("test_out.xlsx")
        self.assertTrue(Path(out).exists())   # 为什么断言 exists：导出成功 = 文件存在
        Path(out).unlink()                    # 为什么删掉：测试产物别留在工作目录
```

---

## 三、高频「为什么」速查（面试也会问）

| 写法 | 为什么 |
|---|---|
| `logger.info("...%s", x)` | 占位符惰性填充，日志被过滤时不做无用拼接 |
| `if not path.exists()` 再打开 | 先检查能给出友好提示，避免异常直接崩 |
| 失败返回 `[]` 而不是 `None` | 调用方 for 循环/len 都不会因 None 出错 |
| `try/except Exception` 兜底 | 工具类要「稳」，出错记日志继续跑 |
| `self.cases = []` 再读一次 | 防重复读取时数据叠加 |
| `min_row=2` | 跳过表头行 |
| `values_only=True` | 直接拿值，省 .value |
| `setdefault` + `get(..., 0) + 1` | 计数标准写法，不 KeyError |
| `Font(bold=True, color="FFFFFF")` + `PatternFill("solid", fgColor="4F81BD")` | 白字配深底才清晰 |
| `get_column_letter(i)` | 列宽设置要字母 A/B/C，不是数字 |
| `setUp` 造数据 / `tearDown` 清理 | 测试隔离，环境干净 |
| 断言 `assertEqual` vs `assertIn` | 比「完整相等」用 Equal，比「包含」用 In |

---

> 学习法：看完这份讲解，关掉它，自己重写 read() 和 stats()，卡在哪一行就回来查那行的「为什么」。