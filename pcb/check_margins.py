"""Rev 6 default USB engineering screens. Assumptions, not measurements or a USB certification."""
from itertools import product

# TI TPS2553 section 8. Current in A, resistance in kohm.
imin = 25.230 / 101**1.016
imax = 22.980 / 99**0.94
idle = .030  # scenario for U2 and all pixel controllers combined
channel = .012
# C34 and C35, -20%. Ignore ceramic capacitance in the droop calculation.
bulk = 2 * 330e-6 * .8
esr = .025 / 2
# 16 key LEDs at 1 kHz, 18 edge LEDs at 4 kHz. Treat all channels in
# each group as synchronous. Sweep relative phase across the edge period.
def ripple(keys, edge, cap, resistance):
    widths = (keys / 255, edge / 255)
    worst = 0
    for phase in range(250):
        # Half-open intervals in microseconds, including the wrapped pulse.
        events = {0.:0.,1000.:0.}
        for period, duty, current, offset in [(1000,widths[0],48*channel,0),
                                                (250,widths[1],54*channel,phase)]:
            for t in range(offset-period,1000,period):
                a,b = max(t,0),min(t+period*duty,1000)
                if b>a:
                    events[a]=events.get(a,0)+current
                    events[b]=events.get(b,0)-current
        charge = 0
        for _ in range(2):
            t0,draw = 0.,idle
            for t,delta in sorted(events.items()):
                deficit = draw-imin
                charge = max(0.,charge+deficit*(t-t0)*1e-6)
                worst = max(worst,charge/cap+max(0.,deficit)*resistance)
                draw += delta
                t0 = t
            if _ == 0:
                first_end = charge
            else:
                assert abs(first_end-charge)<1e-12, "charge deficit accumulating"
    return worst

print(f"LED current limit {imin*1000:.1f} to {imax*1000:.1f} mA")
print(f"Remaining 500 mA budget at high limit: {(0.5-imax)*1000:.1f} mA")
# Worst rated positive capacitance tolerance and a 5.25 V charging target.
startup = (660+47+3.1)*1.2e-6*5.25/(imin-idle)
print(f"Current-limited charging estimate {startup*1000:.2f} ms, excluding switch delay")
assert startup<.040
for name,k,e in [("white",31,31),("keys",66,0),("edge",0,59),("mixed",45,19)]:
    assert k*48+e*54<=3187
    before = ripple(k,e,47e-6,0)
    after = ripple(k,e,bulk,esr)
    print(f"{name}: ideal 47 uF vs new bulk, predicted sag {before:.3f} / {after:.3f} V")
    assert after < .2 and after < before
# Inspect steady, repeating PWM. In a 1 ms period each channel contributes
# its average charge. Ignoring recharge, any subinterval has no more than
# one period of charge. This bound does not cover a resync or frame change.
drop = (3187/255*channel)*.001/bulk + esr*(102*channel+idle-imin)
print(f"One-period conservative ripple bound {drop:.3f} V")
print(f"Pre-pulse supply for 4.5 V minimum under that bound: {4.5+drop:.3f} V")
# Illustrative incoming tolerances, in mm. No material stiffness assumed.
compression = [1-gap/stock for gap,stock in product([1.7,2.1],[2.3,2.5])]
print(f"Foam compression span {min(compression):.1%} to {max(compression):.1%}")
assert min(compression)>0 and max(compression)<.35
for travel in [0,.5]:
    gap=8-2-travel-4.3-.2
    print(f"Bulk capacitor clearance at travel {travel} mm with 0.2 mm allowance: {gap:.2f} mm")
    assert gap>=1.
