"""Start the New PAL modding tool: python start.py"""
import sys
if sys.version_info < (3, 9):
    sys.exit('需要 Python 3.9 或更新的版本：https://www.python.org/downloads/')
from newpal_mod.server import main
main()
