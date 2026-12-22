"""Run with KiCad 10 Python. Check board pads independently of the generated schematic."""
from pathlib import Path
import json
import pcbnew as p

root = Path(__file__).resolve().parent
board = p.LoadBoard(str(root / 'Macropad-4x4.kicad_pcb'))
parts = {f.GetReference(): f for f in board.GetFootprints()}
checked = set()


def check(ref, pins):
    if isinstance(pins, str):
        pins = dict(enumerate(pins.split(), 1))
    expected = {str(k): v for k, v in pins.items()}
    found = set()
    for pad in parts[ref].Pads():
        k = pad.GetNumber()
        if not k or k == 'MP':
            continue
        net = pad.GetNetname()
        actual = 'NC' if net == f'unconnected-({ref}-Pad{k})' else net.lstrip('/')
        assert actual == expected[k], (ref, k, actual, expected[k])
        found.add(k)
    assert found == set(expected), (ref, found ^ set(expected))
    checked.add(ref)


# GPIO numbering and power pins from the Raspberry Pi minimal design.
cfg = json.loads((root.parent / 'firmware/macropad_4x3/keyboard.json').read_text())
gpio = {15:'ROW3', 0:'LIMIT1', 1:'LIMIT2', 2:'LED_EN', 4:'SDA', 5:'SCL', 26:'ADC_CC1',
        27:'ADC_CC2', 28:'OLED_RST', int(cfg['ws2812']['pin'][2:]):'RGB_GPIO'}
for key, nets in [('rows',['ROW0','ROW1','ROW2','ENC_SW']), ('cols',['COL0','COL1','COL2','COL3'])]:
    for pin, signal in zip(cfg['matrix_pins'][key], nets, strict=True):
        gpio[int(pin[2:])] = signal
for ab in 'ab':
    gpio[int(cfg['encoder']['rotary'][0]['pin_'+ab][2:])] = 'ENC_'+ab.upper()
u = {i:'+3V3' for i in (1,10,22,33,42,43,44,48,49)}
u.update({19:'GND',20:'XIN',21:'XOUT',23:'+1V1',24:'SWCLK',25:'SWDIO',26:'RUN',
          45:'+1V1',46:'DM',47:'DP',50:'+1V1',51:'IO3',52:'CLK',53:'IO0',54:'IO2',
          55:'IO1',56:'CS',57:'GND'})
for i, pin in enumerate([*range(2,10), *range(11,19), *range(27,33), *range(34,42)]):
    u[pin] = gpio.get(i,'NC')
check('U1', u)
check('U2','GND RGB_GPIO GND RGB_SHIFT +5V_LED')
check('U3','FUSED GND LED_EN NC ILIM +5V_LED')
check('U4','CS IO1 IO2 GND IO0 CLK IO3 +3V3')
check('U5','VBUS GND VBUS NC +3V3')
check('U6','USB_N GND USB_P USB_P VBUS USB_N')
check('U7','CC1 GND CC2 CC2 VBUS CC1')
check('Y1','XIN GND XTAL GND')
check('J1','OLED_RST GND +3V3 SDA SCL')
usb = {'SH':'GND'}
for s, cc in [('A','CC1'),('B','CC2')]:
    for k, net in zip([1,4,5,6,7,8,9,12],['GND','VBUS',cc,'USB_P','USB_N','NC','VBUS','GND']):
        usb[s+str(k)] = net
check('J2',usb)
check('ENC1',dict(A='ENC_A',B='ENC_B',C='GND',S1='ENC_SW',S2='GND'))
check('F1','VBUS FUSED')
for i in [1,2]:
    check(f'Q{i}',f'LIMIT{i} GND LIM{i}')
    check(f'S{i}',('BOOT' if i==1 else 'RUN')+' GND')
for i, net in enumerate(['SWCLK','SWDIO','GND'],1):
    check(f'TP{i}',net)
for i, nets in enumerate(['RGB_SHIFT RGB0','+3V3 SDA','+3V3 SCL','GND ILIM','LED_EN GND',
        'USB_N DM','USB_P DP','XOUT XTAL','BOOT CS','CS +3V3','RUN +3V3','CC1 GND',
        'CC2 GND','CC1 ADC_CC1','CC2 ADC_CC2','ILIM LIM1','ILIM LIM2','LIMIT1 GND','LIMIT2 GND'],1):
    check(f'R{i}',nets)
for i in range(1,17):
    check(f'SW{i}',f'COL{(i-1)%4} KEY{i}')
    check(f'D{i}',f'ROW{(i-1)//4} KEY{i}')
chain = [*range(1,13), *range(31,35), *range(13,31)]
previous = 'RGB0'
for i in chain:
    out = 'NC' if i==30 else f'RGB{i}'
    check(f'LED{i}',f'{previous} +5V_LED {out} GND')
    previous = out
for i in range(55,59):
    check(f'C{i}', '+5V_LED GND')
for i in range(1,55):
    rail = {33:'FUSED',39:'+1V1',44:'+1V1',46:'+1V1',48:'XIN',49:'XTAL',50:'VBUS',
            52:'VBUS',53:'VBUS',54:'RUN'}.get(i,'+5V_LED' if i<=35 else '+3V3')
    check(f'C{i}',rail+' GND')
assert set(parts)-checked == {'H1','H2','H3','H4'}
print(f'{len(checked)} electrical footprints checked')
