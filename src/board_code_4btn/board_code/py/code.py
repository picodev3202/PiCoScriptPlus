###
import time
import gc

from adafruit_hid.keyboard import Keyboard
from adafruit_hid.keyboard_layout_us import KeyboardLayoutUS
from adafruit_hid.keycode import Keycode

import usb_hid

import board
import digitalio
import keypad


def warn_out(*args):
    print("warning", args)
    pass


def log(*args):
    print(args)
    pass


# noinspection PyPep8Naming
def fillData():
    availableChars = {}
    for c in chars:
        availableChars[c.upper()] = None
        availableChars[c.lower()] = None

    # noinspection PyPep8Naming
    def sendEnter(charsToSend):
        # keyboard.press(Keycode.ENTER)
        # keyboard.release_all()
        pass

    # noinspection PyPep8Naming
    def keyboardWrite(charsToSend):
        # log(charsToSend)
        keyboard_layout.write(charsToSend)

    # noinspection PyPep8Naming
    def sendRawKeys(charsToSend):
        log('sendRawKeys', charsToSend)
        # if len(charsToSend) > 0:
        #     keyboardWrite(charsToSend)

    # noinspection PyPep8Naming
    def sendHelp(encodedChars):
        keyboardWrite("""  
         _________
        |  |   |  |
        |   ~~~   |
     26 [A]     [C] 7
        |         |
     22 [B]     [D] 8
        |         |
        |         |
         ~~~~~~~~~   
""")

    # pins = [
    #     board.GP26,
    #     board.GP22,
    #     board.GP7,
    #     board.GP8,
    # ]
    #
    # chars = [
    #     "A",
    #     "B",
    #     "C",
    #     "D",
    # ]

    items = [
        ("aaAB", "_", [sendRawKeys, sendEnter]),
        ("bbAB", "_", [sendRawKeys, sendEnter]),
        ("ccAB", "_", [sendRawKeys, sendEnter]),
        ("ddAB", "_", [sendRawKeys, sendEnter]),

        ("aaBA", "_", [sendRawKeys, sendEnter]),
        ("bbBA", "_", [sendRawKeys, sendEnter]),
        ("ccBA", "_", [sendRawKeys, sendEnter]),
        ("ddBA", "_", [sendRawKeys, sendEnter]),

        ("aaCD", "_", [sendRawKeys, sendEnter]),
        ("bbCD", "_", [sendRawKeys, sendEnter]),
        ("ccCD", "_", [sendRawKeys, sendEnter]),
        ("ddCD", "_", [sendRawKeys, sendEnter]),

        ("aaDC", "_", [sendRawKeys, sendEnter]),
        ("bbDC", "_", [sendRawKeys, sendEnter]),
        ("ccDC", "_", [sendRawKeys, sendEnter]),
        ("ddDC", "_", [sendRawKeys, sendEnter]),
    ]

    fingerprintCharsTaken = None
    res = []
    resTmp = {}
    for fingerprintChars, strOfKeys, fnOfKeys in items:
        prevChar = ""
        res0 = ""
        # log(fingerprintChars)
        fingerprintChars = fingerprintChars.strip()
        if fingerprintChars in resTmp:
            warn_out("fingerprint: '", fingerprintChars, "' already added, first ... will used.")
        else:
            resTmp[fingerprintChars] = fingerprintCharsTaken
            for currChar in list(fingerprintChars):
                # log(currChar)
                if currChar in availableChars:
                    if currChar.islower():
                        res0 += currChar.lower() + currChar.upper()
                    # else ... waite pair of 'keys symbols'
                    elif currChar.isupper() and prevChar.isupper():
                        res0 += prevChar.lower() + currChar.lower()
                        res1 = res0 + currChar.upper() + prevChar.upper()
                        res2 = res0 + prevChar.upper() + currChar.upper()
                        if strOfKeys == "_":
                            strOfKeys = "str__" + fingerprintChars
                        res.append((''.join(reversed(list(res1))),
                                    ''.join(reversed(list(res2))),
                                    strOfKeys, fnOfKeys))
                        # log(res1)
                        # log(res2)
                        break
                    prevChar = currChar
                else:
                    warn_out(currChar, "not available in:", fingerprintChars)

    # noinspection PyPep8Naming
    def lenOfFingerprint(item):
        fingerprint01, _, _, _ = item
        return len(fingerprint01)

    res.sort(key=lenOfFingerprint, reverse=True)
    # log(res)
    for r in res:
        log(r)
    return res


def pairsFingerprintChars(pairsList):
    def pairUpFingerprintChars(prevChar, currChar):
        res0 = prevChar.lower() + currChar.lower()
        res1 = res0 + currChar.upper() + prevChar.upper()
        res2 = res0 + prevChar.upper() + currChar.upper()
        return (
            ''.join(reversed(list(res1))),
            ''.join(reversed(list(res2))),
        )

    res = []
    for pair in pairsList:
        pairAsList = list(pair)
        fc1, fc2 = pairUpFingerprintChars(pairAsList[0], pairAsList[1])
        res.append(fc1)
        res.append(fc2)
    return res


# noinspection PyPep8Naming
def fullFingerprint2int(fullFP):
    def intByFP(listFP, fpIn):
        for index, fp in enumerate(listFP):
            if fp == fpIn:
                return index
        return -1

    fullFP0 = fullFP
    fullDigitStr = ""
    pairFP = fullFP[:4]
    if pairFP in pairsFingerprintChars4digit:
        fullFP = fullFP[4:]
        pair4digitFP = pairFP[2:]
        digitOfPair = intByFP(pairs4digit, pair4digitFP)
        fullDigitStr += str(digitOfPair)
        pass
    while len(fullFP) >= 2:
        digitFP = fullFP[:2]
        if digitFP in fingerprintChars4digit:
            digitOfFP = intByFP(fingerprintChars4digit, digitFP)
            fullDigitStr += str(digitOfFP)
        else:
            print("error", digitFP, fullFP, fullFP0)
            fullFP = ""
            fullDigitStr = "-2"
        fullFP = fullFP[2:]
    # print(fullDigitStr)
    if len(fullDigitStr) == 0:
        return -1
    return int(fullDigitStr, 8)


# noinspection SpellCheckingInspection
pins = [
    board.GP26,
    board.GP22,
    board.GP7,
    board.GP8,
]

chars = [
    "A",
    "B",
    "C",
    "D",
]

pairs4digit = [
    "ab",
    "cd",
    "ba",
    "dc",
]

pairsFingerprintChars4digit = pairsFingerprintChars(pairs4digit)

fingerprintChars4digit = []
for oneChar in chars:
    fp = oneChar.upper() + oneChar.lower()
    fingerprintChars4digit.append(fp)
    pass

led = digitalio.DigitalInOut(board.LED)
led.direction = digitalio.Direction.OUTPUT

# blink and pause to waite HID is ready
led.value = True
dataItems = fillData()
time.sleep(0.5)
led.value = False

keyboard = Keyboard(usb_hid.devices)
keyboard_layout = KeyboardLayoutUS(keyboard)

keys = keypad.Keys(pins, value_when_pressed=False, pull=True)

keysPressedInRowCount = 0
keysStateHistory = []
keysStateHistoryMaxSize = 4 * 2
keysStateFullHistoryMaxSize = 10 * 2
lastStateChangedTime = time.monotonic_ns()
diffTimeToClearHistory = 5_000_000_000  # seconds

# timePointLast = time.monotonic_ns()
# diffTimeToClearHistory = 5_000_000_000  # seconds
pinData = ""
pinDataTemp = []
pinDataEmptyFixup = "0"
pinDataReadError = "00"

while True:
    timePointCurr = time.monotonic_ns()

    keyEvent = keys.events.get()
    if keyEvent:
        log(keyEvent)
        if keyEvent.pressed:
            keysPressedInRowCount += 1
        else:
            keysPressedInRowCount = 0
        if keysPressedInRowCount >= 3:
            keysStateHistory.clear()
        else:
            currTime = time.monotonic_ns()
            diff = currTime - lastStateChangedTime
            lastStateChangedTime = currTime
            log(diff)
            if diff >= diffTimeToClearHistory:
                keysStateHistory.clear()
            char = chars[keyEvent.key_number]
            if keyEvent.pressed:
                char = char.lower()
            if len(keysStateHistory) >= keysStateFullHistoryMaxSize:
                keysStateHistory.pop()
            keysStateHistory.insert(0, char)

            processOtherKeys = True

            keysPairStr = "".join(keysStateHistory[:4])
            keysFullStr = "".join(keysStateHistory)
            keysStateStr = "".join(keysStateHistory[:keysStateHistoryMaxSize])
            mem_free = gc.mem_free()
            gc.collect()
            log(keysPairStr, keysStateStr, keysFullStr, 'processOtherKeys',
                processOtherKeys, len(pinData), keysStateStr, mem_free, gc.mem_free())
            if processOtherKeys:
                for fingerprint1, fingerprint2, strKeys, fnsKeys in dataItems:
                    if keysStateStr == fingerprint1 or keysStateStr == fingerprint2:
                        for fnKeys in fnsKeys:
                            fnKeys(strKeys)
                        keysStateHistory.clear()
                        break
    time.sleep(0.003)
