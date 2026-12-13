# 导入 Counter 计数器
# 用于快速统计列表中各个元素出现的次数（这里用来统计每个模块有多少条用例）
from collections import Counter
from openpyxl import load_workbook, Workbook
from openpyxl.styles import Font, PatternFill
from openpyxl.utils import get_column_letter

# 导出的xlsx文档必须在该工具的同一文件夹下
def read_cases(path):
    """读取现有测试用例 xlsx（13 列结构），返回字典列表"""
    wb = load_workbook(path) # 加载指定路径的 Excel 文件
    ws = wb.active  # 获取该文件的当前活动工作表
    cases = []   # 创建一个空列表，准备用来存放所有的用例数据
    for row in ws.iter_rows(min_row=2, values_only=True):
        if row[0] is None:          # 跳过空行
            continue
            """
            核心逻辑。将每一行的 13 列数据映射成字典
            例如："id": row[0] 表示把第 1 列的值赋给字典的 id 键
            以此类推（module 是第 2 列，title 是第 3 列...）
            """
        cases.append({
            "id": row[0], "module": row[1], "title": row[2], "priority": row[3],
            "type": row[4], "precondition": row[5], "data": row[6],
            "steps": row[7], "expect": row[8], "actual": row[9],
            "status": row[10], "bug": row[11], "note": row[12],
        })
    return cases


def stats(cases):
    """按模块统计"""
    return Counter(c["module"] for c in cases)
    """
    提取 cases 中每一个字典的 module（模块名），扔进 Counter 里进行计数
    返回一个类似 {'登录模块': 5, '支付模块': 3} 的计数器对象。
    """


def export_summary(cases, path="用例模块统计.xlsx"):
    """导出按模块统计的汇总表"""
    wb = Workbook()
    ws = wb.active
    ws.title = "模块统计"
    for color in read_cases(path):
        if color == "P0":
            header_fill = PatternFill("solid", fgColor="red")
        if color == "P1":
            header_fill = PatternFill("solid", fgColor="yellow")
        if color == "P2":
            header_fill = PatternFill("solid", fgColor="grey")
    header_font = Font(bold=True, color="FFFFFF")
    for col, h in enumerate(["模块", "用例数","优先级"], 1):
        # enumerate 同时拿到索引（从 1 开始）和值（"模块" 或 "用例数"）
        c = ws.cell(row=1, column=col, value=h)
        # 在第 1 行、第 col 列写入表头文本
        c.font = header_font
        c.fill = header_fill
    st = stats(cases) # 获取统计结果，比如 {'模块A': 3, '模块B': 2}
    for r, (module, count,priority) in enumerate(sorted(st.items()), 2):
        """
        sorted(st.items())：按模块名称首字母进行排序
        enumerate(..., 2)：行号从第2行开始（因为第1行是表头）
        解包出模块名module和数量count
        """
        ws.cell(row=r, column=1, value=module)
        ws.cell(row=r, column=2, value=count)
        ws.cell(row=r, column=3, value=priority)
        """
        在第 r 行、第 1 列写入模块名
        在第 r 行、第 2 列写入用例数量
        """
    ws.column_dimensions[get_column_letter(1)].width = 16
    ws.column_dimensions[get_column_letter(2)].width = 10
    ws.column_dimensions[get_column_letter(3)].width = 15
    wb.save(path)
    return path


if __name__ == "__main__":
    cases = read_cases("测试用例.xlsx")       # 导入xlsx文件
    print("读取到", len(cases), "条用例")
    print("按模块：", dict(stats(cases)))
    print("汇总表：", export_summary(cases, "用例模块统计.xlsx"))