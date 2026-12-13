import re
from pathlib import Path

LOG = Path.home() / "Desktop" / "练习日志_2026-12-09.log"
lines = LOG.read_text(encoding="utf-8").splitlines()
PAT = re.compile(
    r"(?P<date>\d{4}-\d{2}-\d{2}) "
    r"(?P<time>\d{2}:\d{2}:\d{2}) "
    r"(?P<level>[A-Z]+)\s+"
    r"(?P<msg>.+)"
)

# 只抓住合规行，异常行直接跳过
records = [m.groupdict() for line in lines if (m := PAT.search(line))]

print(len(records), "条记录")            # 应该是 55
print(records[0])                        # 看第一条长什么样