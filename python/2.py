from jedi.inference.utils import to_list
import unittest
from pathlib import Path
from openpyxl import Workbook
from one import TestCaseTool

class TestTestCaseTool(unittest.TestCase):
    def setUp(self):
        """每次测试前造一个临时xlsx"""
        self.tmp = Path("test_tmp.xlsx")
        wb = Workbook()
        ws = wb.active
        ws.append(["用例编号", "模块", "用例标题", "优先级", "类型",  # 写表头第一行——列名
                   "前置", "数据", "步骤", "预期", "实际", "状态"])  # 表头续行——共 11 列
        ws.append(["L-001", "登录", "正确登录", "P0", "功能", "", "", "step", "exp", "", "通过"])  # 造第 1 条：登录 P0
        ws.append(["L-002", "登录", "密码错误", "P0", "功能", "", "", "step", "exp", "", "通过"])  # 造第 2 条：登录 P0
        ws.append(["C-001", "购物", "加购", "P1", "功能", "", "", "step", "exp", "", "通过"])  # 造第 3 条：购物 P1
        wb.save(self.tmp)

    def tearDown(self):
        """每个测试后删掉临时文件"""
        if self.tmp.exists():
            self.tmp.unlink()

    def test_read_count(self):
        """测试读取条数"""
        tool = TestCaseTool(self.tmp)
        cases = tool.read()
        self.assertEqual(len(cases), 3)

    def test_read_missing(self):
        """测试文件不存在时的异常路径"""
        tool = TestCaseTool("不存在.xlsx")
        self.assertEqual(tool.read(), [])

    def test_stats_login(self):
        """登录模块统计"""
        tool = TestCaseTool(self.tmp)
        cases = tool.read()
        st = tool.stats()
        self.assertEqual(st["登录"]["P0"],2)

    def test_stats_shopping(self):
        """购物模块统计"""
        tool = TestCaseTool(self.tmp)
        cases = tool.read()
        st = tool.stats()
        self.assertEqual(st["购物"],st["P1"],2)

    def test_export_summary(self):
        """测试导出功能"""
        tool = TestCaseTool(self.tmp)
        cases = tool.read()
        out = tool.export_summary("test_out.xlsx")
        self.assertTrue(Path(out).exists())
        Path(out).unlink()


if __name__ == '__main__':
    unittest.main()