from pathlib import Path
import logging
from openpyxl import load_workbook,Workbook
from openpyxl.styles import PatternFill,Font
from openpyxl.styles.builtins import total
from openpyxl.utils import get_column_letter

logging.basicConfig(
                    level=logging.INFO,
                    format = '%(asctime)s - %(levelname)s - %(message)s)',
                    )
logger = logging.getLogger(__name__)
class TestCaseTool:
    def __init__(self,path):
        self.path = Path(path)
        self.case = []

    def read(self):
        """读取文件不存在,则返回[]"""
        if not self.path.exists():
            logger.error("文件不存在：%s",self.path)
            return []
        try:
            wb = load_workbook(self.path)
            ws = wb.active
            self.case = []
            for row in ws.iter_rows(min_row=2,values_only=True):
                if row[0] == None:
                    continue
                self.case.append({
                    "id":row[0],
                    "module":row[1],
                    "title":row[2],
                    "priority":row[3],
                    "steps":row[7],
                    "expect":row[8],
                    "stats":row[10],
                })
            logger.info("读取：%s %d条用例",self.case,len(self.case))
            return self.case
        except Exception as e:
            logger.error("读取失败：%s",e)
            return []

    def stats(self):
        """按模块统计,拆分优先级{模块：{优先级：数量}}"""
        result = {}
        for c in self.case:
            module = c["module"]
            priority = c["priority"] or "未知"
            result.setdefault(module,{})
            result[module][priority] = result[module].get(priority,0) + 1
        return result

    def export_summary(self,out_path = "测试用例.xlsx"):
        """导出统计表：模块|用例数|P0|P1|P2"""
        try:
             wb = Workbook()
             ws = wb.active
             ws.title = "统计"
             header_font = Font(bold=True,color='FFFFFF')
             header_fill = PatternFill("solid", fgColor="4F81BD")
             header = ["模块","用例数","P0","P1","P2"]
             for col ,h in enumerate(header,1):
                 c = ws.cell(row = 1, column = col, value = h)
                 c.font = header_font
                 c.fill = header_fill
             for r,(module,counts) in enumerate(self.stats().items(),2):
                 ws.cell(row = r, column = 1, value = module)
                 ws.cell(row = r, column = 2, value = total)
                 ws.cell(row = r, column = 3, value = counts.get("P0",0))
                 ws.cell(row = r, column = 4, value = counts.get("P1",0))
                 ws.cell(row = r, column = 5, value = counts.get("P2",0))
             for i ,w in enumerate([16,10,8,8,8]):
                 ws.column_dimensions[get_column_letter(i)].width = w
             wb.save(out_path)
             logger.info("导出%s",out_path)
             return out_path
        except PermissionError:
            logger.error("文件被占用%s",out_path)
            return None
        except Exception as e:
            logger.error("导出失败: %s",e)
            return None
    def export_by_priority(self,out_dir = "分组导出"):
        """按优先级分组导出"""
        Path(out_dir).mkdir(parents=True, exist_ok=True)
        groups = {}
        for c in self.case:
            key = c["module"] or "未知"
            groups.setdefault(key,[]).append(c)
        for priority,items in sorted(groups.items()):
            path = Path(out_dir) / f"用例_{priority}.xlsx"
            wb = Workbook()
            ws = wb.active
            ws.append("编号","模块","标题","优先级")
            for c in items:
                ws.append(c["id"],c["module"],c["title"],c["priority"])
            wb.save(path)
            logger.info("导出%s：%d",path,len(items))
            return_ok = True
        return groups

if __name__ == "__main__":
    tool = TestCaseTool("测试用例.xlsx")
    tool.read()
    print("统计:",tool.stats())
    tool.export_summary()

# 暂时不习惯用logger.info等,因此经常卡在这
# export_by_priority函数完全被卡住
# 70和71行没想到

