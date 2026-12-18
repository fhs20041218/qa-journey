import unittest
from pathlib import Path
from count_errors import count_errors
from do_rename import do_rename

class TestCountErrors(unittest.TestCase):
    def setUp(self):
        self.tmp = Path("test_tmp.log")
        self.tmp.write_text(
            "INFO 正常\nERROR 出错了\nINFO 正常\nERROR 又错了\n",
            encoding="utf-8"
        )

    def tearDown(self):
        if self.tmp.exists():
            self.tmp.unlink()

    def test_count_errors(self):
        n,rows = count_errors(self.tmp)
        self.assertEqual(n,2)

    def test_rename(self):
        n,rows = count_errors(self.tmp)
        self.assertEqual(rows[0][0],2)

    def test_missing_file(self):
        n,rows = count_errors("不存在的文件.log")
        self.assertEqual(n,0)
        self.assertEqual(rows,[])

    def test_contains_errors(self):
        n,rows = count_errors(self.tmp)
        self.assertIn("ERROR",rows[0][1])

class TestDoRename(unittest.TestCase):
    def setUp(self):
        self.folder = Path("test_tmp.log")
        self.folder.mkdir( exist_ok=True)
        (self.folder / "a_old.txt").write_text("x",encoding="utf-8")
        (self.folder / "b_new.txt").write_text("y",encoding="utf-8")
        (self.folder / "keep.txt").write_text("z",encoding="utf-8")

    def tearDown(self):
        for f in self.folder.iterdir():
            f.unlink()
        self.folder.rmdir()

    def test_rename(self):
        do_rename(self.folder,"old","new")
        names = sorted(f.name for f in self.folder.iterdir())
        self.assertEqual(names,["a_new.txt","b_new.txt","keep.txt"])

    def test_no_match(self):
        do_rename(self.folder,"不存在","x")
        names = sorted(f.name for f in self.folder.iterdir())
        self.assertEqual(names,["a_old.txt","b_new.txt","keep.txt"])

        

if __name__ == '__main__':
    unittest.main()
