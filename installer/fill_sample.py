"""For the installer screenshots: fills a fresh island through Island Setup's own savers with a sample student's
answers (as if typed into Setup), tells the running island, and with --open opens its panel.
  python\\python.exe fill_sample.py <island folder> [--open]"""
import datetime as dt
import sys

D = sys.argv[1]
sys.path.insert(0, D)
from PySide6.QtCore import QCoreApplication   # noqa: E402
app = QCoreApplication([])
import island_setup as S                     # noqa: E402

if "--open" in sys.argv:
    print("open", S.ipc([{"do": "open"}]))
    sys.exit(0)
if "--dash" in sys.argv:
    print("dash", S.ipc([{"do": "dash"}]))
    sys.exit(0)
home = S.Home(D)
every = [str(i) for i in range(7)]
exam = (dt.date.today() + dt.timedelta(days=40)).isoformat()
steps = [
    ("week", [dict(type="trip", title="Bus to uni", days=every, start="08:30", end="09:15"),
              dict(type="class", title="Physics lecture", where="Room 5", days=every, start="10:00", end="11:30", remind=True),
              dict(type="online", title="German (online)", days=every, start="14:00", end="15:00", remind=True)]),
    ("food", dict(water=dict(goal_l=3, every=60, start="09:00", end="23:00"),
                  meals=[dict(id="m1", name="Breakfast", time="08:00", text="Eggs and oats"),
                         dict(id="m2", name="Lunch", time="13:00", text="Chicken and rice"),
                         dict(id="m3", name="Dinner", time="21:00", text="")],
                  vitamins=[dict(name="Vitamin D", dose="2000 IU", time="10:00")])),
    ("gym", dict(on=True, days=every, time="18:00", length=60,
                 sessions=[dict(id="A", name="Push", exercises="Bench press 3x8-10\nShoulder press 3x10\nDips 3x12")],
                 walk=dict(on=False, days=[], text=""))),
    ("study", dict(on=True, exam_name="Finals", exam_day=exam,
                   subjects=[dict(key="M", name="Calculus", hours="1.5h", lessons="Limits\nDerivatives\nIntegrals")],
                   plan={d: [dict(key="M", time="16:00")] for d in every})),
    ("extras", dict(big=dict(title="Finals", date=exam))),
]
cmds = []
for name, payload in steps:
    r = S.save_section(home, name, payload, True)
    print(name, r["ok"], r["msg"])
    cmds += r["cmds"]
print("told the island:", S.ipc(cmds + [{"do": "reload"}]))
