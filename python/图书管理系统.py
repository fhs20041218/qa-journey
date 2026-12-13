import csv
import logging
import time
import functools

logging.basicConfig(
    level=logging.INFO,
    format = "%(asctime)s - %(name)s - %(levelname)s - %(message)s",
    handlers=[
        logging.FileHandler("library.log", encoding="utf-8")
    ])

logger = logging.getLogger(__name__)

DATA_FILE = "books.csv"

def timer(func):
    @functools.wraps(func)
    def wrapper(*args, **kwargs):
        start = time.perf_counter()
        result = func(*args, **kwargs)
        logging.info("%s 耗时 %.4f 秒", func.__name__, time.perf_counter() - start)
        return result
    return wrapper
class Book:
    def __init__(self,book_id:int,title:str,author:str):
        self.book_id = book_id
        self.title = title
        self.author = author
        self.borrowed = False  # 是否已借出

    def __str__(self):
        stauts = "已借出" if self.borrowed else "在馆"
        return f"[{self.book_id}]{self.title} - {self.author} ({stauts})"

class Library:
    def __init__(self):
        self.books = {}


    def load(self):
        """启动时读入csv"""
        if not self.path.exists():
            logger.info("数据文件不存在,使用空书库")
            return
        with (open(self.path,"r",encoding="utf-8-sig") as f):
            for r in csv.DictReader(f):
                self.books[int(r["id"])] = Book(
                    int(r["book_id"]),r["title"],r["author"],
                borrowed = r["borrowed"] == "1"
                )
        logger.info("加载 %d 本书",len(self.books))

    def save(self):
        rows = [b.to_row() for b in self.books.values()]
        if not rows:
            logger.warning("书库为空,跳过保存")
            return
        with open(self.path,"w",encoding="utf-8-sig") as f:
            writer = csv.DictWriter(f,fieldnames=rows[0].keys())
            writer.writeheader()
            writer.writerows(rows)
        logger.info("保存 %d 本书到 %s",len(self.books),self.path)


    def add_books(self,book_id,title,author):
        if book_id in self.books:
            raise ValueError(f"编号{book_id}已存在")
        self.books[book_id] = Book(book_id,title,author)
        logging.info("入库：编号 = %s 书名= %d",book_id,title)

    def remove_book(self,book_id):
        if book_id not in self.books:
            raise ValueError(f"编号{book_id}不存在")
        del self.books[book_id]
        logging.info("删除：编号 = %s ",book_id)

    def list_books(self):
        for book in self.books.values():
            print(book)

    @timer
    def borrow(self,book_id):
        if book_id not in self.books:
            raise KeyError(f"编号 {book_id} 不存在")
        if self.books[book_id].borrowed:
            raise ValueError(f"编号 {book_id} 的图书已被借出")
        self.books[book_id].borrowed = True
        logging.info("借出：编号 = %s",book_id)

    @timer
    def give_back(self,book_id):
        if book_id not in self.books:
            raise KeyError(f"编号 {book_id} 不存在")
        if  not self.books[book_id].borrowed:
            raise ValueError(f"编号 {book_id} 的图书当前在馆")
        self.books[book_id].borrowed = False
        print(f"成功归还《{self.books[book_id].title}》")
        logging.info("归还：编号 = %s ",book_id)

    def search_book(self,keyword):
        for book in self.books.values():
            print(book)
            
def main():
    lib = Library()
    lib.add_books(1,"python基础","张三")
    lib.add_books(2,"数据分析","李四")
    while True:
        print("\n1.查看所有图书 2.增书 3.删书 4.借书 5.还书 6.查看当前图书 7.退出")
        choice = input("请输入选项:")
        try:
            if choice == "1":
                lib.list_books()
            elif choice == "2":
                lib.add_books(int(input("编号:")),input("书名:"),input("作者:"))
            elif choice == "3":
                lib.remove_book(int(input("编号:")))
            elif choice == "4":
                lib.borrow(int(input("编号:")))
            elif choice == "5":
                lib.give_back(int(input("编号:")))
            elif choice == "6":
                keyword = input("请输入查找的书名和作者")
                lib.search_book(keyword)
            elif choice == "7":
                print("再见")
                break
            else:
                print("无效选项")
        except (ValueError,KeyError) as e:
            print(f"操作失败：{e}")
if __name__ == "__main__":
    main()
