from pathlib import Path


def preview_rename(folder, old, new):
    """干跑：只打印会改成什么，不动文件"""
    folder = Path(folder)
    count = 0
    for f in folder.iterdir():
        if f.is_file() and old in f.name:
            print(f"{f.name}  ->  {f.name.replace(old, new)}")
            count += 1
    print(f"（干跑）将影响 {count} 个文件")


def do_rename(folder, old, new):
    """真改：把 old 替换成 new"""
    folder = Path(folder)
    count = 0
    for f in folder.iterdir():
        if f.is_file() and old in f.name:
            target = folder / f.name.replace(old, new)
            """/用来拼接路径,文件夹路径/生成新的文件名"""
            f.rename(target)
            count += 1
    print(f"实际重命名 {count} 个文件")


if __name__ == "__main__":
    folder = Path("rename_demo")
    folder.mkdir(exist_ok=True)
    (folder / "报告_old.txt").write_text("x", encoding="utf-8")
    (folder / "数据_old.txt").write_text("x", encoding="utf-8")
    (folder / "说明_new.txt").write_text("x", encoding="utf-8")

    preview_rename(folder, "old", "new")   # 先干跑看效果
    do_rename(folder, "old", "new")      # 确认没问题，再取消这行注释
