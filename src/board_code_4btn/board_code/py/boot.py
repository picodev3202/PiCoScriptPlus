import board
import digitalio
import usb_cdc
import usb_midi

usb_midi.disable()

pins = [
    board.GP26,
    board.GP22,
    board.GP8,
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
    # import storage
    #
    # storage.disable_usb_drive()
    #
    # usb_cdc.disable()
    pass
