import csv
import logging
from pathlib import Path

from urllib3.filepost import writer

logging.basicConfig(level=logging.INFO,
                    format="%(asctime)s %(levelname)s %(message)s",
                    handlers=[logging.FileHandler("测试用例.csv", encoding="utf-8")])
logger = logging.getLogger(__name__)




class CsvTool:
    """CSV 读写工具：读成字典列表 / 写 / 追加"""

    def __init__(self, path):
        self.path = Path(path)   # 对象自己的路径
        self.fieldnames = []

    def read_list(self):
        if not self.path.exists():
            logger.warning("文件不存在：%s", self.path)
            return []
        try:
            with open(self.path, "r", encoding="utf-8-sig", newline="") as f:
                reader = csv.DictReader(f)
                self.fieldnames = reader.fieldnames or []
                rows = list(reader)
            logger.info("读取 %s：%d 行", self.path, len(rows))
            return rows
        except Exception as e:
            logger.error("读取失败：%s", e)
            return []

    def write(self, rows):
        if not rows:
            logger.warning("没有数据可写")
            return
        fieldnames = list(rows[0].keys())
        try:
            with open(self.path, "w", encoding="utf-8-sig", newline="") as f:
                writer = csv.DictWriter(f, fieldnames=fieldnames)
                writer.writeheader()
                writer.writerows(rows)
            logger.info("写入 %s：%d 行", self.path, len(rows))
        except PermissionError:
            logger.error("文件被占用，先关闭 Excel/WPS：%s", self.path)
        except Exception as e:
            logger.error("写入失败：%s", e)

    def append_row(self, row):
        if not self.path.exists():
            self.write([row])
            return
        if not self.fieldnames:
            self.read_list()
        try:
            with open(self.path, "a", encoding="utf-8-sig", newline="") as f:
                writer = csv.DictWriter(f, fieldnames=self.fieldnames)
                writer.writerow(row)
            logger.info("追加 1 行到 %s", self.path)
        except Exception as e:
            logger.error("追加失败：%s", e)

    def report_by_priority(self,rows,out_dir = "分组导出"):
        """按优先级分别导出P0,P1"""
        Path(out_dir).mkdir(exist_ok=True)
        groups = {}
        for r in rows:
            key = r.get("priority","未知")
            groups.setdefault(key,[]).append(r)
        for priority,items in sorted(groups.items()):
            out = Path(out_dir) / f"{priority}.csv"
            with open(out, "w", encoding="utf-8-sig", newline="") as f:
                writer = csv.DictWriter(f, fieldnames=list(items[0].keys()))
                writer.writeheader()
                writer.writerows(items)
            logger.info("导出 %s ： %d 行",out,len(items))


if __name__ == "__main__":
    tool = CsvTool("测试用例.csv")
    data = [
        {"id": "LOGIN-001", "module": "登录", "title": "正确登录", "priority": "P0"},
        {"id": "CART-001", "module": "购物", "title": "添加商品", "priority": "P1"},
    ]
    print("写入2行")
    tool.write(data)
    print("读回")
    for r in tool.read_list():
        print(r)
    print("追加1行")
    tool.append_row({"id": "CART-002", "module": "购物", "title": "移除商品", "priority": "P1"})
    tool.export_by_priority(tool.read_list(),"分组导出")
    print("完成：看 分组导出 文件夹")