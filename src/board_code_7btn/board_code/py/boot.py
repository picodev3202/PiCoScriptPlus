import board
import digitalio
import usb_cdc
import usb_midi

usb_midi.disable()


"""    _________
      |         |
   12 [A]     [E] 19
   11 [B]     [F] 20
      |         |
   07 [C]     [G] 26
      |         |     
   03 [D] ___   |
      |  |   |  |
       ~~~~~~~~~     """

pins = [
    board.GP12,
    board.GP3,
    board.GP19,
]

# noinspection SpellCheckingInspection
btns = []

for pin in pins:
    btn = digitalio.DigitalInOut(pin)
    btn.switch_to_input(pull=digitalio.Pull.UP)
    btns.append(btn)

if not btns[0].value and not btns[1].value and not btns[2].value:
    usb_cdc.enable(console=True, data=False)
    # storage by default enabled
else:
    import storage

    storage.disable_usb_drive()

    usb_cdc.disable()
