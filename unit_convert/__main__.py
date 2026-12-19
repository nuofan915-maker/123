# -*- coding: utf-8 -*-
import sys

if sys.argv[1:]:
    from unit_convert.cli import main
else:
    from unit_convert.gui import main

main()
