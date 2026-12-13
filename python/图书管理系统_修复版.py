class Book:
    def __init__(self, book_id: int, title: str, author: str):
        self.book_id = book_id
        self.title = title
        self.author = author
        self.borrowed = False  # 是否已借出

    def __str__(self):
        status = "已借出" if self.borrowed else "在馆"
        return f"[{self.book_id}] {self.title} - {self.author} ({status})"

    def borrow(self):
        if self.borrowed:
            raise ValueError(f"《{self.title}》已被借出")
        self.borrowed = True

    def give_back(self):
        if not self.borrowed:
            raise ValueError(f"《{self.title}》不在借出状态")
        self.borrowed = False


class Library:
    def __init__(self):
        self.books = {}

    def add_books(self, book_id, title, author):
        if book_id in self.books:
            raise ValueError(f"编号 {book_id} 已存在")
        self.books[book_id] = Book(book_id, title, author)

    def remove_book(self, book_id):
        if book_id not in self.books:
            raise ValueError(f"编号 {book_id} 不存在")
        del self.books[book_id]

    def list_books(self):
        if not self.books:
            print("书库为空")
            return
        for book in self.books.values():
            print(book)

    def borrow(self, book_id):
        if book_id not in self.books:
            raise KeyError(f"编号 {book_id} 不存在")
        self.books[book_id].borrow()

    def give_back(self, book_id):
        if book_id not in self.books:
            raise KeyError(f"编号 {book_id} 不存在")
        self.books[book_id].give_back()

    def search_book(self, keyword):
        found = [b for b in self.books.values()
                 if keyword in b.title or keyword in b.author]
        if not found:
            print(f"没有找到包含「{keyword}」的书")
        for b in found:
            print(b)


def main():
    lib = Library()
    lib.add_books(1, "Python 基础", "张三")
    lib.add_books(2, "数据分析", "李四")

    while True:
        print("\n1.查看所有图书 2.增书 3.删书 4.借书 5.还书 6.搜索 7.退出")
        choice = input("请输入选项: ")
        try:
            if choice == "1":
                lib.list_books()
            elif choice == "2":
                lib.add_books(int(input("编号: ")), input("书名: "), input("作者: "))
            elif choice == "3":
                lib.remove_book(int(input("编号: ")))
            elif choice == "4":
                lib.borrow(int(input("编号: ")))
            elif choice == "5":
                lib.give_back(int(input("编号: ")))
            elif choice == "6":
                keyword = input("请输入书名或作者关键字: ")
                lib.search_book(keyword)
            elif choice == "7":
                print("再见")
                break
            else:
                print("无效选项")
        except (ValueError, KeyError) as e:
            print(f"操作失败：{e}")


if __name__ == "__main__":
    main()
