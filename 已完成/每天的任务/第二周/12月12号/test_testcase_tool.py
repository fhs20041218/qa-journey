from jedi.inference.utils import to_list
import unittest
from pathlib import Path
from openpyxl import Workbook
from testcase_tool import TestCaseTool  # 导入被测类——测试它的行为

class TestTestCaseTool(unittest.TestCase): # 必须承接TestCase才会被unittest发现
    def setUp(self):
        """每个测试前：造一个临时xlsx"""
        self.tmp = Path("test_tmp.xlsx")# 临时文件路径——存self供tearDown使用
        wb = Workbook()
        ws = wb.active
        ws.append(["用例编号", "模块", "用例标题", "优先级", "类型",  # 写表头第一行——列名
                   "前置", "数据", "步骤", "预期", "实际", "状态"])  # 表头续行——共 11 列
        ws.append(["L-001", "登录", "正确登录", "P0", "功能", "", "", "step", "exp", "", "通过"])  # 造第 1 条：登录 P0
        ws.append(["L-002", "登录", "密码错误", "P0", "功能", "", "", "step", "exp", "", "通过"])  # 造第 2 条：登录 P0
        ws.append(["C-001", "购物", "加购", "P1", "功能", "", "", "step", "exp", "", "通过"])  # 造第 3 条：购物 P1
        wb.save(self.tmp)  # 保存——落盘后被测代码才能读到

    def tearDown(self):
        """每个测试后：删掉临时文件"""
        if self.tmp.exists():  # 如果文件存在
            self.tmp.unlink() # 那就删除文件

    def test_read_count(self): # 测试：读取条数
        tool = TestCaseTool(self.tmp) # 创建工具对象
        cases = tool.read()  # 调用被测方法
        self.assertEqual(len(cases),3) # 断言：读出来三条

    def test_read_missing(self): # 测试：文件不存在的异常路路径
        tool = TestCaseTool("不存在.xlsx") # 指向不存在的文件
        self.assertEqual(tool.read(),[])  # 断言：返回空列表而不是直接崩溃

    def test_stats_login(self): #测试：登录模块统计
        tool = TestCaseTool(self.tmp)
        tool.read()# 读取数据
        st = tool.stats() # 调用统计方法
        self.assertEqual(st["登录"]["P0"],2) # 断言：登录模块的P0数量为2

    def teat_stats_shopping(self):
        tool = TestCaseTool(self.tmp)
        tool.read() # 读取数据
        st = tool.stats() # 调用统计方法
        self.assertEqual(st["购物"],st["P1"],1)

    def test_export_summary(self): #测试：导出功能
        tool = TestCaseTool(self.tmp)
        tool.read()
        out = tool.export_summary("test_out.xlsx") # 调用导出——拿到返回路径
        self.assertTrue(Path(out).exists()) # 断言：导出文件确实生成
        Path(out).unlink()  # 删掉测试产物

if __name__ == '__main__':
    unittest.main()



















