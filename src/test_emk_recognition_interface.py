"""Scoped tests of the new recognition interface and old screening authority."""
from itertools import combinations
import os
from pathlib import Path
import unittest

if __package__:
    from .emk_recognition_interface import recognize,NAMES
    from .emk_signed_response_audit import audit
else:
    from emk_recognition_interface import recognize,NAMES
    from emk_signed_response_audit import audit


@unittest.skipUnless(os.environ.get("MATERIALS_RKF_ROOT"),"explicit pinned RKF checkout required")
class RecognitionTests(unittest.TestCase):
    def setUp(self):
        self.rkf=Path(os.environ["MATERIALS_RKF_ROOT"]).resolve()

    def test_exact_existing_cases(self):
        examples=(((2,0),(1,0),(-1,0),(2,0)),
                  ((2,0),(-1,0),(1,0),(2,0)),
                  ((2,0),("1/10","1/5"),(0,"1/5"),(2,0)),
                  ((1,0),(3,0),(1,0),(1,0)),
                  ((2,"1/10"),(1,"1/10"),(-1,"1/10"),(2,"1/10")))
        for example in examples:
            rows=dict(zip(NAMES,example))
            expected=audit(*example)
            for purpose,needed in (("signed-gap",{"qe","eq"}),("screening",set(NAMES))):
                for n in range(5):
                    for keys in combinations(NAMES,n):
                        supplied={k:rows[k] for k in keys}
                        result=recognize(supplied,purpose,rkf_checkout=self.rkf)
                        missing=needed-set(keys)
                        self.assertEqual(set(result["requested_observations"]),missing)
                        if missing:
                            self.assertEqual(result["status"],"REQUEST_EVIDENCE")
                            self.assertNotIn("audit",result)
                            self.assertNotIn("orientation",result)
                        else:
                            self.assertEqual(result["status"],"READOUT")
                            self.assertEqual(result["orientation"],expected["orientation"])
                            self.assertEqual(result["signed_gap_range"],expected["signed_gap_range"])
                            if purpose=="screening":
                                self.assertEqual(result["audit"],expected)
                            else:
                                self.assertNotIn("audit",result)

    def test_refusal(self):
        for readings,purpose in (({"qe":(1,-1)},"signed-gap"),({"qe":(1.0,0)},"signed-gap"),
                                 ({"unknown":(1,0)},"screening"),({},"unknown")):
            with self.assertRaises(ValueError):
                recognize(readings,purpose,rkf_checkout=self.rkf)


if __name__=="__main__":
    unittest.main()
