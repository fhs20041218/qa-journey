from pathlib import Path
def count_errors(path):
    """返回 (ERROR 行数, [(行号, 行内容), ...])；文件不存在返回 (0, [])"""
    p = Path(path)
    if not p.exists(): # 如果文件不存在返回0,[]
        return 0, []
    lines = p.read_text(encoding="utf-8").splitlines()
    """读取整个文件的内容并按行分成一个列表"""
    error_lines = []
    # 只有变成列表了才能一行一行的拿出来，不然只能是单个字符串
    for i, line in enumerate(lines, 1):      # 行号从 1 开始
        if "ERROR" in line:
            error_lines.append((i, line.strip()))
    return len(error_lines), error_lines


if __name__ == "__main__":
    n, rows = count_errors("app.log")
    print(f"ERROR 行数：{n}")
    for i, line in rows:
        print(f"第 {i} 行：{line}")