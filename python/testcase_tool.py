import logging # 导入日志模块，用日志替代print，能存文件/分级/开关
from pathlib import Path # 导入path类--提供exists()/mkdir()等路径方法

from openpyxl import load_workbook,Workbook # 导入openpyxl的2个入口:load_workbook读,Workbook写
from openpyxl.styles import Font,PatternFill # 导入样式类（字体与填充色）
from openpyxl.styles.builtins import total
from openpyxl.utils import get_column_letter  # 导入列号转字母工具

logging.basicConfig( # 配置日志总开关(只能调用一次)
        level=logging.INFO,  # 设置对低级别:INFO及以上自动显示,DEBUG自动隐蔽
        format='%(asctime)s - %(levelname)s - %(message)s',)
        # 日志格式：时间+级别+信息
        # 配置结束,因为没写handlers，所以日志默认输出到终端
logger = logging.getLogger(__name__)  # 获取本模块的日志记录器

class TestCaseTool:  # 定义工具类
        """测试用例Excel工具:读-统计-导出"""  # 类文档字符串——说明这个类是干什么的
        def __init__(self,path):
                self.path = Path(path)  # 把传入路径转成Path对象并保存到对象上
                self.cases = []

        def read(self):
                """读 xlsx-字典列表：文件不存在/出错返回【】""" # 类文档字符串
                if not self.path.exists():  # 先检查文件是否存在
                        logger.error("文件不存在：%s",self.path) # 文件不存在时记错误日志
                        return [] # 返回空列表
                try:
                        wb = load_workbook(self.path) # 打开xlsx工作簿——读取openpyxl的读取入口
                        ws = wb.active # 取活动工作表——默认第一个表
                        self.cases = [] # 重置列表——防止同一对象二次读取时旧数据叠加
                        # 逐行遍历——从第二行跳过表头并只取值
                        for row in ws.iter_rows(min_row = 2,values_only = True):
                                if row[0] is None: # 判断第一是否为空行
                                        continue  # 空行则跳过
                                self.cases.append({
                                        "id": row[0],  # 用例编号
                                        "module": row[1],  # 模块
                                        "title": row[2],  # 用例标题
                                        "priority": row[3], # 优先级
                                        "steps": row[7],  # 操作步骤
                                        "expect": row[8], # 预期结果
                                        "status": row[10] # 测试状态
                                })
                        logger.info("读取 %s:%d 条用例",self.path,len(self.cases))
                        return self.cases
                except Exception as e:
                        logger.error("读取失败： %s",e)
                        return []

        def stats(self):
                """按模块统计,并拆分优先级：{模块：{优先级：数量}}""" # 文档字符串
                result = {} # 结果字典
                for c in self.cases: # 遍历所有用例
                        module = c["module"] # 把模块取出来当作外层键
                        priority = c["priority"] or "未知"  # 取优先级,空值统一变成未知,避免KeyError
                        result.setdefault(module,{}) # 模块第一次出现时建空字典
                        # 该模块优先级计数+1
                        result[module][priority] = result[module].get(priority,0) + 1
                return result # 返回嵌套字典

        def export_summary(self,out_path = "用例统计.xlsx"):
                """导出统计表：模块| 用例数|P0|P1|P2"""
                try:
                        wb = Workbook()  # 新建工作簿——写文件用WorkBook
                        ws = wb.active
                        ws.title = "统计" # 设置工作表名
                        header_font = Font(bold=True,color='FFFFFF')
                        header_fill = PatternFill("solid", fgColor="4F81BD")
                        header = ["模块","用例数","P0","P1","P2"]
                        # 在遍历可迭代对象时,同时拿到索引和元素值——列号从1算
                        for col ,h in enumerate(header,1):
                                # 在第一行第col列写表头
                                c = ws.cell(row = 1,column = col, value = h)
                                c.font = header_font
                                c.fill = header_fill
                        # 遍历统计结果——按模块顺序排序,数据从第二行写
                        for r,(module,counts) in enumerate(sorted(self.stats().items()),2):
                                ws.cell(row = r,column  =1 ,value = module) # 第一列写模块名
                                ws.cell(row = r,column =2 ,value = total)
                                ws.cell(row = r,column =3 ,value = counts.get("P0",0))
                                ws.cell(row = r,column =4 ,value = counts.get("P1",0))
                                ws.cell(row = r,column =5 ,value = counts.get("P2",0))
                        for i,w in enumerate([16,10,8,8,8],1):   # 设置5列列宽
                                # 列号转字母再设宽——column_dimensions[]要字母键
                                ws.column_dimensions[get_column_letter(i)].width = w
                        wb.save(out_path) # 保存文件
                        logger.info("导出 %s",out_path)
                        return out_path
                except PermissionError:
                        logger.error("文件被占用，先关闭Excel/WPS:%s",out_path)
                        return None
                except Exception as e:
                        logger.error("导出失败： %s",e)
                        return None
        def export_by_priority(self,out_dir = "分组导出"):
                """按优先级分组导出"""
                Path(out_dir).mkdir(parents=True, exist_ok=True) # 创建输出目录
                groups = {}
                for c in self.cases:
                        key = c["module"] or "未知"
                        # 键不存在，建空列表再追加
                        groups.setdefault(key,[]).append(c)
                # 按优先级排序遍历
                for priority,items in sorted(groups.items()):
                        path = Path(out_dir) / f"用例_{priority}.xlsx"
                        wb = Workbook()
                        ws = wb.active
                        ws.append("编号","模块","标题","优先级")
                        for c in items:
                                ws.append([c["id"],c["module"],c["title"],c["priority"]])
                        wb.save(path)
                        logger.info("导出 %s:%d",path,len(items))
                        return_ok = True
                return groups

if __name__ == "__main__":
        tool = TestCaseTool("测试用例.xlsx") # 路径存进对象
        tool.read() # 先读用例
        print("统计：",tool.stats()) # 在进行计算
        tool.export_summary() # 最后调用导出