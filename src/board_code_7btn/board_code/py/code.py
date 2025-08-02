###
import time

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
        keyboard.press(Keycode.ENTER)
        keyboard.release_all()

    # noinspection PyPep8Naming
    def keyboardWrite(charsToSend):
        #log(charsToSend)
        keyboard_layout.write(charsToSend)

    # noinspection PyPep8Naming
    def sendRawKeys(charsToSend):
        # log('sendRawKeys', charsToSend)
        if len(charsToSend) > 0:
            keyboardWrite(charsToSend)

    # noinspection PyPep8Naming
    def sendEncodedKeys(encodedChars):
        # log('sendEncodedKeys', encodedChars)
        if len(pinData) > 0 and pinData != pinDataEmptyFixup:
            charsToSend = decryptStr(encodedChars, pinData)
            if len(charsToSend) > 0:
                keyboardWrite(charsToSend)

    # noinspection PyPep8Naming
    def sendReadyMarker(encodedChars):
        #        ("aaAB", "abcdef", [sendEncodedKeys, lambda chars01 : keyboard_layout.write("00")]), #ready marker
        if len(pinData) > 0 and pinData != pinDataEmptyFixup:
            charsToSend = decryptStr(encodedChars, pinData)
            if len(charsToSend) > 0:
                keyboardWrite(charsToSend)
            else:
                keyboardWrite(" 000 ")
        else:
            keyboardWrite(" 00 ")

    # noinspection PyPep8Naming
    def sendHelp(encodedChars):
        keyboardWrite("""  
       _________
      |         |
   12 [A]     [E] 19
   11 [B]     [F] 20
      |         |
   07 [C]     [G] 26
      |         |     
   03 [D] ___   |
      |  |   |  |
       ~~~~~~~~~     

ccCD one 0
aaEF two 0
bbEF ... 0
aeEF .... 0
aaBA ..... 0
bbBA ..... 1
efEF fix ... dri/0/pstate

                    """)

    items = [

        ("aaAB", "abcdef", [sendReadyMarker]), #ready marker
        ("bbAB", "_", [sendRawKeys, sendEnter]),
        ("ccAB", "_", [sendRawKeys, sendEnter]),
        ("ddAB", "_", [sendRawKeys, sendEnter]),
        ("eeAB", "_", [sendRawKeys, sendEnter]),
        ("ffAB", "_", [sendRawKeys, sendEnter]),
        ("ggAB", "_", [sendRawKeys, sendEnter]),

        #("aaCD", "abcdef", [sendEncodedKeys, sendEnter]),
        #("bbCD", "abcdef", [sendEncodedKeys, sendEnter]),
        ("ccCD", "abcdef", [sendEncodedKeys, sendEnter]),
        ("ddCD", "_", [sendRawKeys, sendEnter]),
        ("eeCD", "_", [sendRawKeys, sendEnter]),
        ("ffCD", "_", [sendRawKeys, sendEnter]),
        ("ggCD", "_", [sendRawKeys, sendEnter]),

        ("aaEF", "abcdef", [sendEncodedKeys, sendEnter]),
        ("bbEF", "abcdef", [sendEncodedKeys, sendEnter]),
        ("ccEF", "_", [sendRawKeys, sendEnter]),
        ("ddEF", "_", [sendRawKeys, sendEnter]),
        ("eeEF", "_", [sendRawKeys, sendEnter]),
        ("ffEF", "_", [sendRawKeys, sendEnter]),
        ("ggEF", "_", [sendRawKeys, sendEnter]),

        ("acCD", "_", [sendRawKeys, sendEnter]),
        ("aeEF", "abcdef", [sendEncodedKeys, sendEnter]),

        ("aaBA", "abcdef", [sendEncodedKeys, sendEnter]),
        ("bbBA", "abcdef", [sendEncodedKeys, sendEnter]),

        ("abAB", "_", [sendRawKeys, sendEnter]),
        ("abBA", "_", [sendHelp]),
        ("acAB", "_", [sendRawKeys, sendEnter]),
        ("acBA", "_", [sendRawKeys, sendEnter]),
        ("adAB", "_", [sendRawKeys, sendEnter]),
        ("efEF", "echo AUTO> /sys/kernel/debug/dri/0/pstate", [sendRawKeys, sendEnter]),
        # ("aaAB", "_", [sendRawKeys, sendEnter]),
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


# noinspection PyPep8Naming
def decryptStr(inStr, keyStr):
    if len(keyStr) < 480:
        return ""
    from binascii import unhexlify
    import aesio

    # noinspection PyPep8Naming
    def _processFUll(inBytes, keyStr, processPart):
        inBytesSize = len(inBytes)
        sizeK = 64
        sizeV = 32
        fullKeyList = list(keyStr)
        for i in range(5):
            indexK = i * (sizeK + sizeV)
            indexV = indexK + sizeK
            oneK = ''.join(fullKeyList[indexK:indexK + sizeK])
            oneV = ''.join(fullKeyList[indexV:indexV + sizeV])
            outBytes = bytearray(inBytesSize)
            processPart(aesio.AES(unhexlify(oneK), aesio.MODE_CTR, bytearray(unhexlify(oneV)))
                        , inBytes
                        , outBytes)
            inBytes = outBytes
        return outBytes

    try:
        resBytes = _processFUll(bytes(unhexlify(inStr))
                                , keyStr
                                , lambda obj, inA, ouA: obj.decrypt_into(inA, ouA))
        return resBytes.decode()
    except Exception as error:  # except UnicodeError as error:
        print("Unable decryp data, error:", error)
        return ""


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

"""
       _________
      |         |
   12 [A]     [E] 19
   11 [B]     [F] 20
      |         |
   07 [C]     [G] 26
      |         |     
   03 [D] ___   |
      |  |   |  |
       ~~~~~~~~~     

"""
# noinspection SpellCheckingInspection
pins = [
    board.GP12,
    board.GP11,
    board.GP7,
    board.GP3,
    board.GP19,
    board.GP20,
    board.GP26,
]

chars = [
    "A",
    "B",
    "C",
    "D",
    "E",
    "F",
    "G",
]

pairs4digit = [
    "ab",
    "cd",
    "ef",
    "gh",
    "ba",
    "dc",
    "fe",
]

pairs4clear = [
    "BC",
    "CB",
]

pairs4fixup = [
    "FG",
    "GF",
]

pairsFingerprintChars4clear = pairsFingerprintChars(pairs4clear)
pairsFingerprintChars4fixup = pairsFingerprintChars(pairs4fixup)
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


# noinspection PyPep8Naming
def applyToPin(index, intList):
    try:
        with open('code.pin.data.txt') as f:
            firstLine = f.readline(480)
            # print(len(firstLine))
            # print(firstLine)
            if len(firstLine) == 480:
                return firstLine
    except OSError as error:
        print("Unable to load data file error:", error)
        return pinDataReadError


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
            # if keysPairStr in fingerprintChars4clear:
            if keysPairStr in pairsFingerprintChars4clear:
                log("... clear")
                keysStateHistory.clear()
                pinData = ""
                pinDataTemp = []
                processOtherKeys = False

            keysFullStr = "".join(keysStateHistory)
            keysStateStr = "".join(keysStateHistory[:keysStateHistoryMaxSize])
            log(keysPairStr, keysStateStr, keysFullStr)

            if keysPairStr in pairsFingerprintChars4fixup:
                log("... fixup")
                if len(pinData) == 0:
                    lookupInt = fullFingerprint2int(keysFullStr[4:])
                    log(lookupInt, keysFullStr)
                    if lookupInt >= 0:
                        pinDataTemp.append(lookupInt)
                    if len(pinDataTemp) <= 1:
                        pinData = pinDataEmptyFixup
                    else:
                        log("... fixup", pinDataTemp)
                        firstInt = pinDataTemp[0]
                        if firstInt > 440:
                            pinDataTemp[0] = firstInt - 440
                            firstInt = 440
                        else:
                            pinDataTemp[0] = 0
                        log("... fixup ", firstInt, pinDataTemp)
                        pinData = applyToPin(firstInt, pinDataTemp)
                    pinDataTemp = []
                    keysStateHistory.clear()
                processOtherKeys = False

            log(processOtherKeys, len(pinData), keysStateStr)
            if processOtherKeys:
                if len(pinData) == 0:
                    if keysPairStr in pairsFingerprintChars4digit:
                        lookupInt = fullFingerprint2int(keysFullStr)
                        log(lookupInt, keysFullStr)
                        if lookupInt >= 0:
                            pinDataTemp.append(lookupInt)
                        keysStateHistory.clear()
                else:
                    for fingerprint1, fingerprint2, strKeys, fnsKeys in dataItems:
                        if keysStateStr == fingerprint1 or keysStateStr == fingerprint2:
                            for fnKeys in fnsKeys:
                                fnKeys(strKeys)
                            keysStateHistory.clear()
                            break
    time.sleep(0.003)
