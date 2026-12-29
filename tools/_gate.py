"""License gate (HARD): student tools ke shuru mein. tools/license.py kabhi edit / bypass / disable mat karo."""
import os, sys
sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
import license as _lic  # noqa: E402
_lic.require()
